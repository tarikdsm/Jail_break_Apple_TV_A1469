#include <stdio.h>
#include <stdint.h>
#include <mach/mach.h>

static int parse_u32(const char *text, uint32_t *value) {
    uint32_t result = 0;
    const char *p = text;
    if (p[0] == '0' && (p[1] == 'x' || p[1] == 'X')) p += 2;
    if (!*p) return 0;
    for (; *p; p++) {
        uint32_t digit;
        if (*p >= '0' && *p <= '9') digit = (uint32_t)(*p - '0');
        else if (*p >= 'a' && *p <= 'f') digit = (uint32_t)(*p - 'a' + 10);
        else if (*p >= 'A' && *p <= 'F') digit = (uint32_t)(*p - 'A' + 10);
        else return 0;
        if (result > 0x0fffffffU) return 0;
        result = (result << 4) + digit;
    }
    *value = result;
    return 1;
}

int main(int argc, char **argv) {
    uint32_t address;
    uint32_t requested = 64;
    if (argc < 2 || argc > 3 || !parse_u32(argv[1], &address) ||
        (argc == 3 && !parse_u32(argv[2], &requested)) || !requested || requested > 256) {
        printf("uso: %s ENDERECO_HEX [BYTES_HEX_ATÉ_0x100]\n", argv[0]);
        return 2;
    }

    task_t kernel_task = TASK_NULL;
    kern_return_t kr = task_for_pid(mach_task_self(), 0, &kernel_task);
    printf("TFP0_TASK_FOR_PID kr=%d task=%u\n", kr, kernel_task);
    if (kr != KERN_SUCCESS) return 1;

    pointer_t buffer = 0;
    mach_msg_type_number_t size = 0;
    kr = vm_read(kernel_task, address, requested, &buffer, &size);
    printf("TFP0_READ address=0x%08x requested=%u kr=%d bytes=%u\n",
           address, requested, kr, size);
    if (kr != KERN_SUCCESS || !buffer || size != requested) return 1;
    for (uint32_t i = 0; i < size; i += 16) {
        printf("0x%08x:", address + i);
        for (uint32_t j = i; j < size && j < i + 16; j++)
            printf(" %02x", ((uint8_t *)buffer)[j]);
        printf("\n");
    }
    vm_deallocate(mach_task_self(), (vm_address_t)buffer, size);
    return 0;
}
