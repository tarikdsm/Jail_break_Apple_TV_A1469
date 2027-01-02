#include <stdio.h>
#include <stdint.h>
#include <mach/mach.h>
#include <mach-o/loader.h>

static int ler_header(task_t kernel_task, uintptr_t base) {
    pointer_t buffer = 0;
    mach_msg_type_number_t size = 0;
    kern_return_t kr = vm_read(kernel_task, base + 0x1000, 512, &buffer, &size);
    if (kr != KERN_SUCCESS || !buffer || size < sizeof(uint32_t)) {
        printf("TFP0_READ_FALHOU kr=%d bytes=%u\n", kr, size);
        return 1;
    }
    uint32_t magic = *(uint32_t *)buffer;
    printf("TFP0_READ_OK kernel_base=0x%08lx magic=0x%08x bytes=%u\n",
           (unsigned long)base, magic, size);
    vm_deallocate(mach_task_self(), (vm_address_t)buffer, size);
    return magic != MH_MAGIC;
}

int main(void) {
    task_t kernel_task = TASK_NULL;
    kern_return_t kr = task_for_pid(mach_task_self(), 0, &kernel_task);
    printf("TFP0_TASK_FOR_PID kr=%d task=%u\n", kr, kernel_task);
    if (kr != KERN_SUCCESS) return 1;

    vm_region_submap_info_data_64_t info;
    mach_msg_type_number_t count = VM_REGION_SUBMAP_INFO_COUNT_64;
    unsigned int depth = 0;
    uintptr_t addr = 0x81200000;
    for (;;) {
        vm_size_t size = 0;
        count = VM_REGION_SUBMAP_INFO_COUNT_64;
        kr = vm_region_recurse_64(kernel_task, (vm_address_t *)&addr, &size, &depth,
                                  (vm_region_info_t)&info, &count);
        if (kr != KERN_SUCCESS) break;
        if (size > 1024U * 1024U * 1024U) {
            if (ler_header(kernel_task, addr) == 0) return 0;
            if (ler_header(kernel_task, addr + 0x200000) == 0) return 0;
            break;
        }
        addr += size;
    }
    printf("TFP0_KERNEL_BASE_NAO_ENCONTRADA\n");
    return 2;
}
