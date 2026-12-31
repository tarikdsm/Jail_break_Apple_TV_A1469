#include <stdio.h>
#include <libimobiledevice/libimobiledevice.h>
#include <libimobiledevice/lockdown.h>

int main(void) {
    idevice_t device = NULL;
    lockdownd_client_t client = NULL;
    lockdownd_service_descriptor_t service = NULL;
    if (idevice_new(&device, NULL) != IDEVICE_E_SUCCESS) {
        puts("ERRO: idevice_new");
        return 1;
    }
    if (lockdownd_client_new_with_handshake(device, &client, "fase5") != LOCKDOWN_E_SUCCESS) {
        puts("ERRO: handshake lockdownd");
        idevice_free(device);
        return 2;
    }
    lockdownd_error_t rc = lockdownd_start_service(client, "com.apple.afc2", &service);
    if (rc == LOCKDOWN_E_SUCCESS) {
        puts("AFC2_DISPONIVEL");
        if (service) lockdownd_service_descriptor_free(service);
    } else {
        printf("AFC2_INDISPONIVEL codigo=%d\n", rc);
    }
    lockdownd_client_free(client);
    idevice_free(device);
    return rc == LOCKDOWN_E_SUCCESS ? 0 : 3;
}
