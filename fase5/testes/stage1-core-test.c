#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "stage1-core.h"

static uint8_t *ler(const char *path, size_t *size) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *p = malloc((size_t)n);
    if (!p || fread(p, (size_t)n, 1, f) != 1) {
        fclose(f);
        free(p);
        return NULL;
    }
    fclose(f);
    *size = (size_t)n;
    return p;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    size_t records_size, bundle_size;
    uint8_t *records = ler(argv[1], &records_size);
    uint8_t *bundle = ler(argv[2], &bundle_size);
    if (!records || !bundle || records_size % STAGE1_PAGE_SIZE) return 2;

    struct stage1_config config = {0};
    memcpy(config.magic, records, 8);
    memcpy(config.build_id, records + 8, 8);
    config.records = records_size / STAGE1_PAGE_SIZE;
    config.bundle_size = bundle_size;
    config.bundle_crc32 = stage1_crc32(bundle, bundle_size);

    uint8_t *scan = malloc(records_size + STAGE1_PAGE_SIZE);
    uint8_t *dest = malloc(bundle_size);
    if (!scan || !dest) return 2;
    uint32_t *order = malloc(config.records * sizeof(*order));
    if (!order) return 2;
    for (uint32_t i = 0; i < config.records; i++) order[i] = i;
    uint32_t state = 0x8947;
    for (uint32_t i = config.records - 1; i > 0; i--) {
        state = state * 1664525U + 1013904223U;
        uint32_t j = state % (i + 1);
        uint32_t swap = order[i];
        order[i] = order[j];
        order[j] = swap;
    }
    for (uint32_t i = 0; i < config.records; i++)
        memcpy(scan + i * STAGE1_PAGE_SIZE,
               records + order[i] * STAGE1_PAGE_SIZE, STAGE1_PAGE_SIZE);
    if (stage1_reconstruct(scan, records_size, dest, &config) || memcmp(dest, bundle, bundle_size)) {
        fprintf(stderr, "FALHA: ordem aleatória\n");
        return 1;
    }
    puts("ok: registros fora de ordem");

    memcpy(scan + records_size, records, STAGE1_PAGE_SIZE);
    if (stage1_reconstruct(scan, records_size + STAGE1_PAGE_SIZE, dest, &config) ||
        memcmp(dest, bundle, bundle_size)) {
        fprintf(stderr, "FALHA: duplicata válida\n");
        return 1;
    }
    puts("ok: duplicata não é contada duas vezes");

    scan[STAGE1_HEADER_SIZE] ^= 1;
    if (!stage1_reconstruct(scan, records_size, dest, &config)) {
        fprintf(stderr, "FALHA: CRC de payload corrompido aceito\n");
        return 1;
    }
    puts("ok: CRC corrompido rejeitado");

    scan[STAGE1_HEADER_SIZE] ^= 1;
    scan[8] ^= 1;
    if (!stage1_reconstruct(scan, records_size, dest, &config)) {
        fprintf(stderr, "FALHA: build antigo aceito\n");
        return 1;
    }
    puts("ok: build divergente rejeitado");

    scan[8] ^= 1;
    if (!stage1_reconstruct(scan, records_size - STAGE1_PAGE_SIZE, dest, &config)) {
        fprintf(stderr, "FALHA: registro ausente aceito\n");
        return 1;
    }
    puts("ok: registro ausente rejeitado");
    puts("STAGE1_CORE_TEST_OK");
    free(order);
    free(scan);
    free(dest);
    free(records);
    free(bundle);
    return 0;
}
