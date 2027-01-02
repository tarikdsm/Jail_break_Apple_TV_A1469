// SPDX-License-Identifier: GPL-3.0-or-later
/* CLI minimo para o dfu_boot() J33i do Blackb0x--; somente RAM, sem NAND. */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <libirecovery.h>
#include "bootkit.h"

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "uso: blackb0x-ibss iBSS.raw\n");
        return 2;
    }
    FILE *file = fopen(argv[1], "rb");
    if (!file) {
        perror("fopen");
        return 1;
    }
    if (fseek(file, 0, SEEK_END) != 0) {
        fclose(file);
        return 1;
    }
    long size = ftell(file);
    if (size <= 0 || size > 0x2C000 || fseek(file, 0, SEEK_SET) != 0) {
        fclose(file);
        return 1;
    }
    unsigned char *image = malloc((size_t)size);
    if (!image || fread(image, 1, (size_t)size, file) != (size_t)size) {
        fclose(file);
        free(image);
        return 1;
    }
    fclose(file);

    irecv_client_t probe = NULL;
    irecv_error_t error = irecv_open_with_ecid(&probe, 0);
    if (error != IRECV_E_SUCCESS) {
        fprintf(stderr, "preflight irecv_open_with_ecid: %s\n", irecv_strerror(error));
        free(image);
        return 1;
    }
    const struct irecv_device_info *info = irecv_get_device_info(probe);
    if (!info || info->cpid != 0x8947 || !info->srtg || !info->serial_string ||
        !strstr(info->serial_string, "PWND:[checkm8]")) {
        fprintf(stderr, "preflight: exige CPID 8947, SecureROM DFU e PWND ativo\n");
        irecv_close(probe);
        free(image);
        return 1;
    }
    irecv_close(probe);

    irecv_client_t client = NULL;
    error = irecv_open_with_ecid(&client, 0);
    if (error != IRECV_E_SUCCESS) {
        fprintf(stderr, "reabertura irecv_open_with_ecid: %s\n", irecv_strerror(error));
        free(image);
        return 1;
    }
    printf("preflight: CPID 8947 e PWND confirmados; USB reaberto\n");
    int result = dfu_boot(client, image, (size_t)size);
    irecv_close(client);
    free(image);
    printf("blackb0x dfu_boot retornou %d; confirme a identidade USB\n", result);
    return result == 0 ? 0 : 1;
}
