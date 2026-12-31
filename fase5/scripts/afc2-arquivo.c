#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <libimobiledevice/libimobiledevice.h>
#include <libimobiledevice/lockdown.h>
#include <libimobiledevice/afc.h>

static int open_afc2(idevice_t *device, lockdownd_client_t *lockdown, afc_client_t *afc) {
    if (idevice_new(device, NULL) != IDEVICE_E_SUCCESS) return 1;
    if (lockdownd_client_new_with_handshake(*device, lockdown, "fase5") != LOCKDOWN_E_SUCCESS) return 2;
    lockdownd_service_descriptor_t service = NULL;
    if (lockdownd_start_service(*lockdown, "com.apple.afc2", &service) != LOCKDOWN_E_SUCCESS) return 3;
    if (afc_client_new(*device, service, afc) != AFC_E_SUCCESS) return 4;
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 3 || (strcmp(argv[1], "list") != 0 && strcmp(argv[1], "get") != 0)) {
        fprintf(stderr, "Uso: afc2-arquivo list DIRETORIO | get ARQUIVO\n");
        return 2;
    }
    idevice_t device = NULL;
    lockdownd_client_t lockdown = NULL;
    afc_client_t afc = NULL;
    int rc = open_afc2(&device, &lockdown, &afc);
    if (rc != 0) {
        fprintf(stderr, "Falha ao abrir AFC2: %d\n", rc);
        return rc;
    }
    if (strcmp(argv[1], "list") == 0) {
        char **entries = NULL;
        rc = afc_read_directory(afc, argv[2], &entries);
        if (rc == AFC_E_SUCCESS && entries) {
            for (int i = 0; entries[i]; i++) puts(entries[i]);
        } else {
            fprintf(stderr, "afc_read_directory: %d\n", rc);
        }
        if (entries) {
            for (int i = 0; entries[i]; i++) free(entries[i]);
            free(entries);
        }
    } else {
        uint64_t handle = 0;
        rc = afc_file_open(afc, argv[2], AFC_FOPEN_RDONLY, &handle);
        if (rc != AFC_E_SUCCESS) {
            fprintf(stderr, "afc_file_open: %d\n", rc);
            return rc;
        }
        uint8_t buffer[16384];
        uint32_t count = 0;
        while ((rc = afc_file_read(afc, handle, (char *)buffer, sizeof(buffer), &count)) == AFC_E_SUCCESS && count > 0) {
            fwrite(buffer, 1, count, stdout);
        }
        afc_file_close(afc, handle);
        if (rc != AFC_E_SUCCESS) fprintf(stderr, "\nafc_file_read: %d\n", rc);
    }
    afc_client_free(afc);
    lockdownd_client_free(lockdown);
    idevice_free(device);
    return rc == AFC_E_SUCCESS ? 0 : 1;
}
