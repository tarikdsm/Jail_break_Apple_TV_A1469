#include "stage1-core.h"

static uint32_t read32(const uint8_t *p) {
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 |
           (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static int equal(const uint8_t *a, const uint8_t *b, size_t size) {
    for (size_t i = 0; i < size; i++)
        if (a[i] != b[i]) return 0;
    return 1;
}

uint32_t stage1_crc32(const void *data, uint32_t size) {
    const uint8_t *p = data;
    uint32_t crc = 0xFFFFFFFFU;
    for (uint32_t i = 0; i < size; i++) {
        crc ^= p[i];
        for (int bit = 0; bit < 8; bit++)
            crc = (crc >> 1) ^ (0xEDB88320U & (0U - (crc & 1U)));
    }
    return ~crc;
}

int stage1_reconstruct(const uint8_t *scan, size_t scan_size, uint8_t *dest,
                       const struct stage1_config *config) {
    uint8_t seen[STAGE1_MAX_RECORDS];
    uint32_t found = 0;

    if (!scan || !dest || !config || !config->records ||
        config->records > STAGE1_MAX_RECORDS || scan_size % STAGE1_PAGE_SIZE)
        return -1;
    for (uint32_t i = 0; i < STAGE1_MAX_RECORDS; i++) seen[i] = 0;

    for (size_t offset = 0; offset < scan_size; offset += STAGE1_PAGE_SIZE) {
        const uint8_t *record = scan + offset;
        const uint8_t *payload = record + STAGE1_HEADER_SIZE;
        if (!equal(record, config->magic, 8) ||
            !equal(record + 8, config->build_id, 8))
            continue;

        uint32_t index = read32(record + 16);
        uint32_t payload_size = read32(record + 20);
        uint32_t expected_crc = read32(record + 24);
        uint32_t records = read32(record + 28);
        if (records != config->records || index >= config->records ||
            payload_size > STAGE1_PAYLOAD_SIZE ||
            (index + 1 < config->records && payload_size != STAGE1_PAYLOAD_SIZE) ||
            (index + 1 == config->records &&
             payload_size != config->bundle_size - index * STAGE1_PAYLOAD_SIZE))
            continue;
        if (stage1_crc32(payload, payload_size) != expected_crc)
            continue;
        if (seen[index])
            continue;

        uint8_t *out = dest + index * STAGE1_PAYLOAD_SIZE;
        for (uint32_t i = 0; i < payload_size; i++) out[i] = payload[i];
        seen[index] = 1;
        found++;
    }

    if (found != config->records) return -2;
    if (stage1_crc32(dest, config->bundle_size) != config->bundle_crc32)
        return -3;
    return 0;
}
