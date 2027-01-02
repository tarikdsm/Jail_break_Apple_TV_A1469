#include <stdio.h>
#include <stdint.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>

static int read_full(int fd, uint8_t *buffer, size_t size) {
    size_t offset = 0;
    while (offset < size) {
        ssize_t got = read(fd, buffer + offset, size - offset);
        if (got <= 0) return -1;
        offset += (size_t)got;
    }
    return 0;
}

int main(int argc, char **argv) {
    setbuf(stdout, NULL);
    if (argc != 2) {
        printf("uso: pin registros.bin\n");
        return 2;
    }
    int fd = open(argv[1], O_RDONLY);
    if (fd < 0) {
        printf("PIN_OPEN_FALHOU\n");
        return 1;
    }
    off_t size = lseek(fd, 0, SEEK_END);
    if (size <= 0 || size % 4096) {
        printf("PIN_TAMANHO_INVALIDO %lld\n", (long long)size);
        close(fd);
        return 1;
    }
    if (lseek(fd, 0, SEEK_SET) != 0) {
        close(fd);
        return 1;
    }

    uint8_t *buffer = mmap(NULL, (size_t)size, PROT_READ | PROT_WRITE,
                           MAP_PRIVATE | MAP_ANON, -1, 0);
    if (buffer == MAP_FAILED) {
        printf("PIN_MMAP_FALHOU\n");
        close(fd);
        return 1;
    }
    int result = read_full(fd, buffer, (size_t)size);
    close(fd);
    if (result) {
        printf("PIN_READ_FALHOU\n");
        return 1;
    }
    printf("PIN_LIDO bytes=%lld registros=%lld\n",
           (long long)size, (long long)(size / 4096));
    if (mlock(buffer, (size_t)size) != 0) {
        printf("PIN_MLOCK_FALHOU\n");
        return 1;
    }
    printf("PIN_PRONTO bytes=%lld\n", (long long)size);
    for (;;) pause();
}
