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

#ifdef __APPLE__
#include <CommonCrypto/CommonDigest.h>
#else
#include <openssl/sha.h>
#endif

#define PROBE_ADDRESS 0x34010000U
#define LOAD_ADDRESS 0x8FE00000U
#define RAM_END 0x9F000000U
#define CHUNK 0x20000U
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
    if (rc != 0)
        return -1;
    return trigger_command(client, NULL, 0) < 0 ? -1 : 0;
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
    if (send_command(client, (unsigned char *)&command, sizeof(command)) != 0)
        return -1;
    size_t size = sizeof(usb_command_done_t) + length;
    uint8_t *response = calloc(1, size);
    if (!response)
        return -1;
    int rc = trigger_command(client, response, size);
    if (rc != (int)size) {
        free(response);
        return -1;
    }
    usb_command_done_t *done = (usb_command_done_t *)response;
    if (done->magic != USB_COMMAND_DONE_MAGIC || done->magic2 != USB_COMMAND_DONE_MAGIC) {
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
    if (send_command(client, (unsigned char *)&command, sizeof(command)) != 0)
        return -1;
    usb_command_done_t response = {0};
    if (trigger_command(client, (unsigned char *)&response, sizeof(response)) != (int)sizeof(response))
        return -1;
    if (response.magic != USB_COMMAND_DONE_MAGIC || response.magic2 != USB_COMMAND_DONE_MAGIC)
        return -1;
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

static int probe(irecv_client_t client, const rom_config_t *config, const char *path) {
    size_t length;
    uint8_t *code = read_file(path, &length);
    if (!code || length != 14) {
        fprintf(stderr, "Sonda inválida\n");
        free(code);
        return -1;
    }
    uint8_t returned[14];
    if (write_block(client, config, PROBE_ADDRESS, code, sizeof(code)) != 0 ||
        read_memory(client, config, PROBE_ADDRESS, returned, sizeof(returned)) != 0 ||
        memcmp(code, returned, sizeof(returned)) != 0) {
        fprintf(stderr, "Falha de escrita/releitura da sonda\n");
        free(code);
        return -1;
    }
    free(code);
    uint32_t result = 0;
    if (execute_return(client, PROBE_ADDRESS | 1U, 0x12345678U, &result) != 0) {
        fprintf(stderr, "Falha exec da sonda\n");
        return -1;
    }
    printf("EXEC retorno=0x%08x esperado=0xb372c67b\n", result);
    if (result != 0xB372C67BU) {
        fprintf(stderr, "Retorno divergente\n");
        return -1;
    }
    printf("SONDA_APROVADA\n");
    return 0;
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
        printf("DRAM escrita: 0x%zx + 0x%x\n", offset, part);
    }
    for (size_t offset = 0; offset < length; offset += CHUNK) {
        uint32_t part = length - offset < CHUNK ? (uint32_t)(length - offset) : CHUNK;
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
    if (argc != 3 || (strcmp(argv[1], "probe") != 0 && strcmp(argv[1], "boot") != 0)) {
        fprintf(stderr, "Uso: a1469-loader probe sonda.bin | boot bundle.bin\n");
        return 2;
    }
    irecv_client_t client = NULL;
    if (irecv_open_with_ecid(&client, 0) != IRECV_E_SUCCESS) {
        fprintf(stderr, "Nenhuma unidade pwned DFU disponível\n");
        return 1;
    }
    const rom_config_t *config;
    int rc = verify_client(client, &config);
    if (rc == 0)
        rc = strcmp(argv[1], "probe") == 0 ? probe(client, config, argv[2]) : boot(client, config, argv[2]);
    irecv_close(client);
    return rc == 0 ? 0 : 1;
}
