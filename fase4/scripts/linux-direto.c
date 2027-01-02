// SPDX-License-Identifier: GPL-3.0-or-later
/* Entrega iBEC autogo e bundle Linux somente em RAM, sem acessar a NAND. */
#include <stdio.h>
#include <unistd.h>
#include <libirecovery.h>

static irecv_client_t abrir_recovery(int tentativas) {
    for (int i = 0; i < tentativas; i++) {
        irecv_client_t client = NULL;
        irecv_error_t error = irecv_open_with_ecid(&client, 0);
        if (error == IRECV_E_SUCCESS) {
            int mode = 0;
            const struct irecv_device_info *info = irecv_get_device_info(client);
            if (irecv_get_mode(client, &mode) == IRECV_E_SUCCESS &&
                mode >= IRECV_K_RECOVERY_MODE_1 && mode <= IRECV_K_RECOVERY_MODE_4 &&
                info && info->cpid == 0x8947) {
                return client;
            }
            irecv_close(client);
        }
        if (i + 1 < tentativas) sleep(1);
    }
    return NULL;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "uso: linux-direto iBEC.autogo.dfu boot-bundle.bin\n");
        return 2;
    }

    irecv_client_t client = abrir_recovery(30);
    if (!client) {
        fprintf(stderr, "iBEC: nenhuma Recovery CPID 8947 encontrada\n");
        return 1;
    }
    irecv_usb_set_configuration(client, 1);
    irecv_error_t error = irecv_send_file(client, argv[1], IRECV_SEND_OPT_DFU_NOTIFY_FINISH);
    if (error != IRECV_E_SUCCESS) {
        fprintf(stderr, "iBEC: falha de upload: %s\n", irecv_strerror(error));
        irecv_close(client);
        return 1;
    }
    sleep(1);
    error = irecv_send_command_breq(client, "go", 1);
    if (error != IRECV_E_SUCCESS)
        fprintf(stderr, "iBEC: go retornou %s; a iBEC pode já estar executando\n", irecv_strerror(error));
    irecv_usb_control_transfer(client, 0x21, 1, 0, 0, NULL, 0, 5000);
    irecv_close(client);
    printf("iBEC transferida; aguardando nova Recovery\n");

    client = abrir_recovery(30);
    if (!client) {
        fprintf(stderr, "bundle: a iBEC não abriu uma nova Recovery\n");
        return 1;
    }
    error = irecv_send_file(client, argv[2], IRECV_SEND_OPT_DFU_NOTIFY_FINISH);
    if (error != IRECV_E_SUCCESS) {
        fprintf(stderr, "bundle: falha de upload: %s\n", irecv_strerror(error));
        irecv_close(client);
        return 1;
    }
    irecv_close(client);
    printf("bundle transferido até o fim; autogo solicitado. Confirme o Linux pelo console e pela rede.\n");
    return 0;
}
