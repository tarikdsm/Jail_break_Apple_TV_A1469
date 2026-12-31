// SPDX-License-Identifier: GPL-3.0-or-later
/* Carregador volátil J33iAP para macOS/IOKit, derivado do checkm8_bootkit. */
#include <fcntl.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <lilirecovery.h>
#include "config.h"
#include "protocol.h"
#include "bootkit-payload-8947.h"
#include "ibss-memcheck-payload-8947.h"
#include "ibss-direct-payload-8947.h"

_Static_assert(sizeof(ibss_direct_payload) == sizeof(bootkit_payload), "trampoline direto divergente");

#ifdef __APPLE__
#include <CommonCrypto/CommonDigest.h>
#else
#include <openssl/sha.h>
#endif

#define PROBE_ADDRESS 0x34010000U
#define TRAMPOLINE_ADDRESS 0x34012000U
#define DIRECT_TRAMPOLINE_ADDRESS 0x34012200U
#define IBSS_SCRATCH_ADDRESS 0x34016000U
#define DIRECT_PROGRESS_ADDRESS 0x34012100U
#define LOAD_ADDRESS 0x8FE00000U
#define RAM_END 0x9F000000U
#define CHUNK 0x4000U
#define BUNDLE_SIZE 4630176U
#define BUNDLE_SHA256 "027ef53e6c4f18bfd6b955b0b1579e5718eec70be5936fe949c962017f3d922a"

static void sha256_text(const uint8_t *data, size_t length, char output[65]) {
    unsigned char digest[32];
#ifdef __APPLE__
    CC_SHA256(data, (CC_LONG)length, digest);
#else
    SHA256(data, length, digest);
#endif
    for (size_t i = 0; i < sizeof(digest); i++)
        sprintf(output + i * 2, "%02x", digest[i]);
    output[64] = 0;
}

static uint8_t *read_file(const char *path, size_t *length) {
    int fd = open(path, O_RDONLY);
    if (fd < 0) {
        perror("open");
        return NULL;
    }
    off_t size = lseek(fd, 0, SEEK_END);
    if (size <= 0 || size > 16 * 1024 * 1024) {
        close(fd);
        return NULL;
    }
    uint8_t *data = malloc((size_t)size);
    if (!data) {
        close(fd);
        return NULL;
    }
    if (pread(fd, data, (size_t)size, 0) != size) {
        free(data);
        close(fd);
        return NULL;
    }
    close(fd);
    *length = (size_t)size;
    return data;
}

static int write_block(irecv_client_t client, const rom_config_t *config,
                       uint32_t address, const uint8_t *data, uint32_t length) {
    if (length == 0 || length + sizeof(usb_command_memc_t) > config->loadsize)
        return -1;
    size_t size = sizeof(usb_command_memc_t) + length;
    uint8_t *command = calloc(1, size);
    if (!command)
        return -1;
    usb_command_memc_t *header = (usb_command_memc_t *)command;
    header->magic = USB_COMMAND_MEM_MAGIC;
    header->magic2 = USB_COMMAND_MEM_MAGIC;
    header->dest_ptr = address;
    header->src_ptr = config->loadaddr + sizeof(*header);
    header->length = length;
    memcpy(command + sizeof(*header), data, length);
    int rc = send_command(client, command, size);
    free(command);
    if (rc != 0) {
        fprintf(stderr, "MEMC escrita: send_command retornou %d\n", rc);
        return -1;
    }
    rc = trigger_command(client, NULL, 0);
    if (rc < 0 && rc != IRECV_E_TIMEOUT) {
        fprintf(stderr, "MEMC escrita: trigger_command retornou %d\n", rc);
        return -1;
    }
    if (rc == IRECV_E_TIMEOUT)
        printf("MEMC escrita: timeout na resposta; a releitura decidirá se o bloco foi gravado\n");
    else
        printf("MEMC escrita: trigger_command retornou %d\n", rc);
    return 0;
}

static int read_block(irecv_client_t client, const rom_config_t *config,
                      uint32_t address, uint8_t *data, uint32_t length) {
    if (length == 0 || length > 0x8000 - sizeof(usb_command_done_t))
        return -1;
    usb_command_memc_t command = {0};
    command.magic = USB_COMMAND_MEM_MAGIC;
    command.magic2 = USB_COMMAND_MEM_MAGIC;
    command.dest_ptr = config->loadaddr + sizeof(usb_command_done_t);
    command.src_ptr = address;
    command.length = length;
    if (send_command(client, (unsigned char *)&command, sizeof(command)) != 0) {
        fprintf(stderr, "MEMC leitura: send_command falhou\n");
        return -1;
    }
    size_t size = sizeof(usb_command_done_t) + length;
    uint8_t *response = calloc(1, size);
    if (!response)
        return -1;
    int rc = trigger_command(client, response, size);
    if (rc != (int)size) {
        fprintf(stderr, "MEMC leitura: trigger_command retornou %d; esperado %zu\n", rc, size);
        free(response);
        return -1;
    }
    usb_command_done_t *done = (usb_command_done_t *)response;
    if (done->magic != USB_COMMAND_DONE_MAGIC || done->magic2 != USB_COMMAND_DONE_MAGIC) {
        fprintf(stderr, "MEMC leitura: marcador inválido %08x %08x\n", done->magic, done->magic2);
        free(response);
        return -1;
    }
    memcpy(data, response + sizeof(*done), length);
    free(response);
    return 0;
}

static int read_memory(irecv_client_t client, const rom_config_t *config,
                       uint32_t address, uint8_t *data, uint32_t length) {
    const uint32_t limit = 0x8000 - sizeof(usb_command_done_t);
    for (uint32_t offset = 0; offset < length; offset += limit) {
        uint32_t part = length - offset < limit ? length - offset : limit;
        if (read_block(client, config, address + offset, data + offset, part) != 0)
            return -1;
    }
    return 0;
}

static int execute_return(irecv_client_t client, uint32_t address,
                          uint32_t arg, uint32_t *result) {
    struct {
        usb_command_t header;
        uint32_t args[MAX_ARGS];
    } command = {0};
    command.header.magic = USB_COMMAND_EXEC_MAGIC;
    command.header.magic2 = USB_COMMAND_EXEC_MAGIC;
    command.header.function = address;
    command.args[0] = arg;
    if (send_command(client, (unsigned char *)&command, sizeof(command)) != 0) {
        fprintf(stderr, "EXEC envio falhou\n");
        return -1;
    }
    usb_command_done_t response = {0};
    int response_rc = trigger_command(client, (unsigned char *)&response, sizeof(response));
    if (response_rc != (int)sizeof(response)) {
        fprintf(stderr, "EXEC resposta rc=%d; esperado %zu\n", response_rc, sizeof(response));
        return -1;
    }
    if (response.magic != USB_COMMAND_DONE_MAGIC || response.magic2 != USB_COMMAND_DONE_MAGIC) {
        fprintf(stderr, "EXEC marcador inválido %08x %08x\n", response.magic, response.magic2);
        return -1;
    }
    *result = response.ret;
    return 0;
}

static int verify_client(irecv_client_t client, const rom_config_t **out) {
    if (validate_device(client) != 0)
        return -1;
    const struct irecv_device_info *info = irecv_get_device_info(client);
    if (info->cpid != 0x8947 || !info->srtg || strcmp(info->srtg, "iBoot-1458.2") != 0) {
        fprintf(stderr, "CPID/SRTG divergente\n");
        return -1;
    }
    const rom_config_t *config = get_config(info->cpid);
    if (!config || config->loadaddr != 0x34000000 || config->loadsize != 0x2C000)
        return -1;
    *out = config;
    return 0;
}

static int probe(irecv_client_t client, const rom_config_t *config, const char *path,
                 uint32_t address, bool execute_code, uint32_t expected) {
    size_t length;
    uint8_t *code = read_file(path, &length);
    if (!code || length != 14) {
        fprintf(stderr, "Sonda inválida\n");
        free(code);
        return -1;
    }
    uint8_t returned[14];
    if (write_block(client, config, address, code, (uint32_t)length) != 0) {
        fprintf(stderr, "Falha de escrita da sonda em 0x%x\n", address);
        free(code);
        return -1;
    }
    printf("Sonda escrita em 0x%x; iniciando releitura\n", address);
    if (read_memory(client, config, address, returned, sizeof(returned)) != 0) {
        fprintf(stderr, "Falha de releitura da sonda em 0x%x\n", address);
        free(code);
        return -1;
    }
    if (memcmp(code, returned, sizeof(returned)) != 0) {
        fprintf(stderr, "Releitura da sonda divergente em 0x%x\n", address);
        for (size_t i = 0; i < sizeof(returned); i++)
            fprintf(stderr, "%02x", returned[i]);
        fprintf(stderr, "\n");
        free(code);
        return -1;
    }
    free(code);
    if (!execute_code) {
        printf("DRAM_SONDA_APROVADA; EXEC não solicitado\n");
        return 0;
    }
    printf("Sonda relida corretamente; solicitando EXEC\n");
    uint32_t result = 0;
    if (execute_return(client, address | 1U, 0x12345678U, &result) != 0) {
        fprintf(stderr, "Falha exec da sonda\n");
        return -1;
    }
    printf("EXEC retorno=0x%08x esperado=0x%08x\n", result, expected);
    if (result != expected) {
        fprintf(stderr, "Retorno divergente\n");
        return -1;
    }
    printf("SONDA_APROVADA\n");
    return 0;
}

static int ibss_verified(irecv_client_t client, const rom_config_t *config, const char *path,
                         bool direct_jump, bool memcheck_only) {
    size_t length;
    uint8_t *image = read_file(path, &length);
    if (!image || length == 0 || length > 0x12000 || *(uint32_t *)image != 0xEA00000EU) {
        fprintf(stderr, "iBSS raw inválida ou grande demais\n");
        free(image);
        return -1;
    }
    if (IBSS_SCRATCH_ADDRESS + length > config->loadaddr + config->loadsize ||
        TRAMPOLINE_ADDRESS < config->loadaddr + length) {
        fprintf(stderr, "Mapa da iBSS excede ou sobrepõe a janela DFU\n");
        free(image);
        return -1;
    }
    uint8_t *returned = malloc(CHUNK);
    if (!returned) {
        free(image);
        return -1;
    }
    for (size_t offset = 0; offset < length; offset += CHUNK) {
        uint32_t part = length - offset < CHUNK ? (uint32_t)(length - offset) : CHUNK;
        if (write_block(client, config, (uint32_t)(IBSS_SCRATCH_ADDRESS + offset), image + offset, part) != 0 ||
            read_memory(client, config, (uint32_t)(IBSS_SCRATCH_ADDRESS + offset), returned, part) != 0 ||
            memcmp(returned, image + offset, part) != 0) {
            fprintf(stderr, "Falha de escrita/releitura da iBSS em 0x%zx\n", offset);
            goto fail;
        }
        printf("iBSS conferida: 0x%zx + 0x%x\n", offset, part);
    }

    struct __attribute__((packed)) {
        uint32_t loadaddr;
        uint32_t imageaddr;
        uint32_t imagesize;
        uint32_t memmove;
        uint32_t platform_get_boot_trampoline;
        uint32_t platform_bootprep;
        uint32_t usb_quiesce_no_free;
        uint32_t interrupt_mask_all;
        uint32_t timer_stop_all;
        uint32_t clocks_quiesce;
        uint32_t enter_critical_section;
        uint32_t arch_cpu_quiesce;
    } offsets = {
        config->loadaddr,
        IBSS_SCRATCH_ADDRESS,
        (uint32_t)length,
        config->boot_config.memmove,
        config->boot_config.platform_get_boot_trampoline,
        config->boot_config.platform_bootprep,
        config->boot_config.usb_quiesce_no_free,
        config->boot_config.interrupt_mask_all,
        config->boot_config.timer_stop_all,
        config->boot_config.clocks_quiesce,
        config->boot_config.enter_critical_section,
        config->boot_config.arch_cpu_quiesce
    };
    uint8_t trampoline[sizeof(bootkit_payload)];
    memcpy(trampoline, bootkit_payload, sizeof(trampoline));
    size_t marker = SIZE_MAX;
    for (size_t i = 0; i + sizeof(uint32_t) <= sizeof(trampoline); i++) {
        uint32_t value;
        memcpy(&value, trampoline + i, sizeof(value));
        if (value == 0xDEAD0001U) {
            marker = i;
            break;
        }
    }
    if (marker == SIZE_MAX || marker + sizeof(offsets) > sizeof(trampoline)) {
        fprintf(stderr, "Marcadores do trampoline ausentes\n");
        goto fail;
    }
    if (direct_jump) {
        if (marker != 92 || sizeof(ibss_memcheck_payload) != 108)
            goto fail;
        memcpy(trampoline, ibss_memcheck_payload, marker);
    }
    memcpy(trampoline + marker, &offsets, sizeof(offsets));
    if (write_block(client, config, TRAMPOLINE_ADDRESS, trampoline, sizeof(trampoline)) != 0 ||
        read_memory(client, config, TRAMPOLINE_ADDRESS, returned, sizeof(trampoline)) != 0 ||
        memcmp(returned, trampoline, sizeof(trampoline)) != 0) {
        fprintf(stderr, "Falha de escrita/releitura do trampoline\n");
        goto fail;
    }
    printf("IBSS_E_TRAMPOLINE_CONFERIDOS; solicitando execução em 0x%x\n", TRAMPOLINE_ADDRESS | 1U);
    if (direct_jump) {
        uint32_t copy_result = 0;
        int copy_rc = execute_return(client, TRAMPOLINE_ADDRESS | 1U, 0, &copy_result);
        printf("MEMCHECK_EXEC rc=%d retorno=0x%08x\n", copy_rc, copy_result);
        if (copy_rc != 0 || copy_result != 0) {
            fprintf(stderr, "memmove isolado falhou; nenhum salto à iBSS foi solicitado\n");
            goto fail;
        }
        printf("MEMMOVE_VERIFICADO; comparação Thumb dos %zu bytes retornou zero na unidade\n", length);
        if (memcheck_only) {
            printf("MEMCHECK_CONCLUIDO; salto à iBSS não solicitado neste modo\n");
            free(returned);
            free(image);
            return 0;
        }

        /* Repete o memmove após o EXEC ter ocupado o buffer em LOADADDR. */
        memcpy(trampoline, ibss_direct_payload, sizeof(trampoline));
        memcpy(trampoline + marker, &offsets, sizeof(offsets));
        if (write_block(client, config, DIRECT_TRAMPOLINE_ADDRESS, trampoline, sizeof(trampoline)) != 0 ||
            read_memory(client, config, DIRECT_TRAMPOLINE_ADDRESS, returned, sizeof(trampoline)) != 0 ||
            memcmp(returned, trampoline, sizeof(trampoline)) != 0) {
            fprintf(stderr, "Falha de escrita/releitura do salto direto\n");
            goto fail;
        }
        printf("SALTO_DIRETO_CONFERIDO; reset vector ARM em 0x%x\n", config->loadaddr);
        uint32_t progress = 0;
        if (write_block(client, config, DIRECT_PROGRESS_ADDRESS, (uint8_t *)&progress, sizeof(progress)) != 0 ||
            read_memory(client, config, DIRECT_PROGRESS_ADDRESS, returned, sizeof(progress)) != 0 ||
            memcmp(returned, &progress, sizeof(progress)) != 0) {
            fprintf(stderr, "Falha ao zerar o marcador do salto direto\n");
            goto fail;
        }
    }
    free(returned);
    free(image);
    uint32_t result = 0;
    uint32_t entry = direct_jump ? DIRECT_TRAMPOLINE_ADDRESS : TRAMPOLINE_ADDRESS;
    int rc = execute_return(client, entry | 1U, 0, &result);
    printf("Retorno exec: %d; R0=0x%08x; isso não comprova iBSS. Confirme o novo SRTG.\n", rc, result);
    if (direct_jump && rc == 0) {
        uint32_t progress = UINT32_MAX;
        int progress_rc = read_memory(client, config, DIRECT_PROGRESS_ADDRESS,
                                      (uint8_t *)&progress, sizeof(progress));
        printf("DIRECT_PROGRESS rc=%d valor=0x%08x\n", progress_rc, progress);
    }
    printf("IBSS_SALTO_SOLICITADO\n");
    return 0;
fail:
    free(returned);
    free(image);
    return -1;
}

static int boot(irecv_client_t client, const rom_config_t *config, const char *path) {
    size_t length;
    uint8_t *blob = read_file(path, &length);
    if (!blob || length != BUNDLE_SIZE) {
        fprintf(stderr, "Bundle inválido\n");
        free(blob);
        return -1;
    }
    char hash[65];
    sha256_text(blob, length, hash);
    printf("Bundle: %zu bytes; SHA-256 %s\n", length, hash);
    if (strcmp(hash, BUNDLE_SHA256) != 0 || LOAD_ADDRESS + length > RAM_END) {
        fprintf(stderr, "Hash ou mapa de RAM divergente\n");
        free(blob);
        return -1;
    }
    uint8_t *returned = malloc(CHUNK);
    if (!returned) {
        free(blob);
        return -1;
    }
    for (size_t offset = 0; offset < length; offset += CHUNK) {
        uint32_t part = length - offset < CHUNK ? (uint32_t)(length - offset) : CHUNK;
        if (write_block(client, config, (uint32_t)(LOAD_ADDRESS + offset), blob + offset, part) != 0) {
            fprintf(stderr, "Falha de escrita em 0x%zx\n", offset);
            goto fail;
        }
        printf("DRAM escrita: 0x%zx + 0x%x; conferindo antes do próximo bloco\n", offset, part);
        if (read_memory(client, config, (uint32_t)(LOAD_ADDRESS + offset), returned, part) != 0 ||
            memcmp(returned, blob + offset, part) != 0) {
            fprintf(stderr, "Falha de releitura em 0x%zx\n", offset);
            goto fail;
        }
        printf("DRAM conferida: 0x%zx + 0x%x\n", offset, part);
    }
    free(returned);
    free(blob);
    printf("TRANSPORTE_VERIFICADO; solicitando salto para 0x%x\n", LOAD_ADDRESS);
    uint32_t result;
    int rc = execute_return(client, LOAD_ADDRESS, 0, &result);
    printf("Retorno exec: %d. Isso não comprova Linux; confira o console.\n", rc);
    printf("SALTO_SOLICITADO_AGUARDANDO_CONSOLE\n");
    return 0;
fail:
    free(returned);
    free(blob);
    return -1;
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    printf("Executor: Kimi K3.1 Pro; a1469-loader macOS, sem escrita NAND.\n");
    if (argc != 3 || (strcmp(argv[1], "probe") != 0 && strcmp(argv[1], "dram-probe") != 0 &&
                      strcmp(argv[1], "platform-probe") != 0 && strcmp(argv[1], "ibss-verified") != 0 &&
                      strcmp(argv[1], "ibss-memcheck") != 0 && strcmp(argv[1], "ibss-direct") != 0 &&
                      strcmp(argv[1], "boot") != 0)) {
        fprintf(stderr, "Uso: a1469-loader probe sonda.bin | dram-probe sonda.bin | platform-probe sonda.bin | ibss-verified iBSS.raw | ibss-memcheck iBSS.raw | ibss-direct iBSS.raw | boot bundle.bin\n");
        return 2;
    }
    irecv_client_t client = NULL;
    if (irecv_open_with_ecid(&client, 0) != IRECV_E_SUCCESS) {
        fprintf(stderr, "Nenhuma unidade pwned DFU disponível\n");
        return 1;
    }
    const rom_config_t *config;
    int rc = verify_client(client, &config);
    if (rc == 0) {
        if (strcmp(argv[1], "probe") == 0)
            rc = probe(client, config, argv[2], PROBE_ADDRESS, true, 0xB372C67BU);
        else if (strcmp(argv[1], "dram-probe") == 0)
            rc = probe(client, config, argv[2], LOAD_ADDRESS, false, 0);
        else if (strcmp(argv[1], "platform-probe") == 0)
            rc = probe(client, config, argv[2], PROBE_ADDRESS, true, config->loadaddr);
        else if (strcmp(argv[1], "ibss-verified") == 0)
            rc = ibss_verified(client, config, argv[2], false, false);
        else if (strcmp(argv[1], "ibss-memcheck") == 0)
            rc = ibss_verified(client, config, argv[2], true, true);
        else if (strcmp(argv[1], "ibss-direct") == 0)
            rc = ibss_verified(client, config, argv[2], true, false);
        else
            rc = boot(client, config, argv[2]);
    }
    irecv_close(client);
    return rc == 0 ? 0 : 1;
}
