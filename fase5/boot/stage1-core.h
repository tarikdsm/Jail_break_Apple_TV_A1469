#ifndef STAGE1_CORE_H
#define STAGE1_CORE_H

#include <stddef.h>
#include <stdint.h>

#define STAGE1_PAGE_SIZE 4096U
#define STAGE1_HEADER_SIZE 32U
#define STAGE1_PAYLOAD_SIZE (STAGE1_PAGE_SIZE - STAGE1_HEADER_SIZE)
#define STAGE1_MAX_RECORDS 2048U

struct stage1_config {
    uint8_t magic[8];
    uint8_t build_id[8];
    uint32_t records;
    uint32_t bundle_size;
    uint32_t bundle_crc32;
};

uint32_t stage1_crc32(const void *data, uint32_t size);
int stage1_reconstruct(const uint8_t *scan, size_t scan_size, uint8_t *dest,
                       const struct stage1_config *config);

#endif
