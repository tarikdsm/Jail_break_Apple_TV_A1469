#include <stdio.h>
#include <stdint.h>
#include <errno.h>
#include <fcntl.h>
#include <termios.h>
#include <unistd.h>
#include <sys/ioctl.h>
#include <sys/ttycom.h>

#ifndef IOSSIOSPEED
#define IOSSIOSPEED 0x80045402UL
#endif

int main(void) {
    int fd = open("/dev/cu.mcu-comm0", O_RDWR | O_NONBLOCK | O_NOCTTY);
    if (fd < 0) {
        printf("MCU_OPEN_FALHOU\n");
        return 1;
    }
    if (ioctl(fd, TIOCEXCL) != 0) {
        printf("MCU_TIOCEXCL_FALHOU errno=%d\n", errno);
        close(fd);
        return 1;
    }
    struct termios tio;
    if (tcgetattr(fd, &tio) != 0) {
        printf("MCU_TCGETATTR_FALHOU\n");
        close(fd);
        return 1;
    }
    tio.c_iflag &= ~(ICRNL | IXON | IXOFF | IXANY);
    tio.c_oflag &= ~(OPOST | ONLCR);
    tio.c_lflag &= ~(ECHOE | ECHO | ISIG | ICANON);
    tio.c_cflag &= ~(CSIZE | CSTOPB | PARENB | CRTSCTS);
    tio.c_cflag |= CS8 | CREAD | HUPCL | CLOCAL;
    tio.c_cc[VMIN] = 0;
    tio.c_cc[VTIME] = 0;
    if (tcsetattr(fd, TCSANOW, &tio) != 0) {
        printf("MCU_TCSETATTR_FALHOU errno=%d\n", errno);
        close(fd);
        return 1;
    }
    uint32_t baud = 250000;
    if (ioctl(fd, IOSSIOSPEED, &baud) != 0) {
        printf("MCU_BAUD_FALHOU\n");
        close(fd);
        return 1;
    }
    static const uint8_t frame[] = {0x53, 0x74, 0x02, 0x01, 0x00, 0x00, 0xfe, 0xbc};
    ssize_t written = write(fd, frame, sizeof(frame));
    printf("MCU_VERSION_TX bytes=%ld\n", (long)written);
    if (written != (ssize_t)sizeof(frame)) {
        close(fd);
        return 1;
    }
    uint8_t reply[64];
    size_t used = 0;
    for (int attempt = 0; attempt < 30 && used < sizeof(reply); attempt++) {
        usleep(100000);
        ssize_t got = read(fd, reply + used, sizeof(reply) - used);
        if (got > 0) used += (size_t)got;
        if (used >= 13) break;
    }
    printf("MCU_VERSION_RX bytes=%lu\n", (unsigned long)used);
    for (size_t i = 0; i < used; i++) printf("%02x%s", reply[i], i + 1 == used ? "\n" : " ");
    close(fd);
    return used ? 0 : 2;
}
