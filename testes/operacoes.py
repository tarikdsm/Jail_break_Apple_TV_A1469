#!/usr/bin/env python3
"""Exercita as salvaguardas de leitura, cópia e reinício com USB simulado."""
import contextlib
import io
import json
import plistlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import reinicio
import aparelho
import arquivos


class Operacoes(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='teste-simulado-',dir=aparelho.ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.dir=Path(self.tmp.name)
        self.patches=contextlib.ExitStack()
        self.addCleanup(self.patches.close)
        self.patches.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.patches.enter_context(contextlib.redirect_stderr(io.StringIO()))
        for module,key in [(arquivos,'WORK'),(arquivos,'LOG'),(reinicio,'LOG')]:
            self.patches.enter_context(patch.object(module,key,self.dir))
        # Não executar qualquer cliente real, mesmo se uma asserção falhar.
        self.patches.enter_context(patch.object(aparelho.sp,'run',side_effect=AssertionError('subprocesso inesperado')))
        self.uid='A'*40
        self.link={'porta':'porta-de-teste'}
        self.device=dict(aparelho.EXPECTED,TrustedHostAttached=True,ProductVersion='8.4.4',BuildVersion='12H1006')
        self.connect=(self.uid,self.link,self.device)

    def test_recusa_outra_revisao(self):
        wrong=dict(self.device,ProductType='AppleTV3,1',HardwareModel='J33AP',ChipID=0x8942,BoardId=8)
        with patch.object(aparelho,'usb',return_value=self.link), patch.object(aparelho,'run',side_effect=[self.uid.encode(),plistlib.dumps(wrong)]) as call:
            with self.assertRaisesRegex(RuntimeError,'revisão A1469'):
                aparelho.identify()
            self.assertEqual(call.call_count,2)

    def test_recusa_duas_unidades(self):
        with patch.object(aparelho,'usb',return_value=self.link), patch.object(aparelho,'run',return_value=(self.uid+'\n'+self.uid).encode()):
            with self.assertRaisesRegex(RuntimeError,'único aparelho'):
                aparelho.identify()

    def test_recusa_sem_confianca(self):
        bad=plistlib.dumps(dict(self.device,TrustedHostAttached=False))
        with patch.object(aparelho,'usb',return_value=self.link), patch.object(aparelho,'run',side_effect=[self.uid.encode(),bad,b'',bad]):
            with self.assertRaisesRegex(RuntimeError,'não pareado'):
                aparelho.identify()

    def test_nao_sobrescreve_pasta_existente(self):
        available=json.dumps({'Model':'AppleTV3,2','FSFreeBytes':100000000})
        with patch.object(arquivos,'run',return_value=b''),patch.object(arquivos,'afc',side_effect=[available,'{"st_ifmt":"S_IFDIR"}']) as call:
            with self.assertRaisesRegex(RuntimeError,'já existe'):
                arquivos.verify(self.uid,copy=True)
            self.assertEqual([item.args[1] for item in call.call_args_list],['devinfo','info'])

    def test_consulta_nao_cria_pasta(self):
        available=json.dumps({'Model':'AppleTV3,2','FSFreeBytes':100000000})
        with patch.object(arquivos,'run',return_value=b''),patch.object(arquivos,'afc',side_effect=[available,None]) as call:
            with self.assertRaisesRegex(RuntimeError,'ausente'):
                arquivos.verify(self.uid)
            self.assertEqual([item.args[1] for item in call.call_args_list],['devinfo','info'])

    def test_recusa_espaco_insuficiente(self):
        available=json.dumps({'Model':'AppleTV3,2','FSFreeBytes':1})
        with patch.object(arquivos,'run',return_value=b''),patch.object(arquivos,'afc',side_effect=[available,None]) as call:
            with self.assertRaisesRegex(RuntimeError,'insuficiente'):
                arquivos.verify(self.uid,copy=True)
            self.assertEqual([item.args[1] for item in call.call_args_list],['devinfo','info'])

    def test_opcao_de_reinicio_obrigatoria(self):
        with patch.object(sys,'argv',['reinicio.py']),patch.object(reinicio,'identify') as check:
            with self.assertRaises(SystemExit) as failure:
                reinicio.main()
            self.assertEqual(failure.exception.code,2)
            check.assert_not_called()

    def test_reinicio_bloqueado_se_unidade_trocou(self):
        other=('B'*40,self.link,self.device)
        with patch.object(sys,'argv',['reinicio.py','--reiniciar-a1469']),patch.object(reinicio,'identify',side_effect=[self.connect,other]),patch.object(reinicio,'verify',return_value=Path('antes.json')),patch.object(reinicio,'run') as send:
            with self.assertRaisesRegex(RuntimeError,'mudou'):
                reinicio.main()
            send.assert_not_called()

    def test_ciclo_simulado_com_recuperacao_e_afc_tardio(self):
        replies=[Path('antes.json'),RuntimeError('AFC ainda iniciando'),Path('depois.json')]
        fake={'utc':'2026-12-30T19:16:26Z'}
        with patch.object(sys,'argv',['reinicio.py','--reiniciar-a1469']),patch.object(reinicio,'identify',return_value=self.connect),patch.object(reinicio,'verify',side_effect=replies) as verify,patch.object(reinicio,'run',return_value=b'') as send,patch.object(reinicio,'summary',return_value=fake),patch.object(reinicio.time,'sleep'),patch.object(Path,'read_text',side_effect=['05ac','12a7','05ac','1281','05ac','1281','05ac','12a7']):
            reinicio.main()
            send.assert_called_once_with('idevicediagnostics','-u',self.uid,'restart',timeout=12)
            self.assertEqual(verify.call_count,3)
            self.assertTrue(all(c.args==(self.uid,) and not c.kwargs for c in verify.call_args_list))
        log=next(self.dir.glob('reinicio-*.log')).read_text()
        self.assertEqual(log.count('Recuperação Apple detectada'),1)
        self.assertIn('Não restaure',log)
        self.assertIn('Nova tentativa apenas de leitura',log)
        self.assertIn('depois.json',log)


if __name__=='__main__':
    unittest.main(verbosity=2)
