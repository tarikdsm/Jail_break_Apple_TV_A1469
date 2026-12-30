// SPDX-License-Identifier: GPL-2.0-only
/* Guest driver self-test. The emulated MAC just copies TX descriptors to RX.
 * There is no host-side network backend. Only this fixture has this DT tag.
 */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <linux/if_ether.h>
#include <net/if.h>
#include <netpacket/packet.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <sys/utsname.h>
#include <unistd.h>

static unsigned int frame;
#define REQUIRE(expr) do { if (!(expr)) { \
	fprintf(stderr, "FALHA_MAC quadro=%u teste=%s erro=%s\n", \
		frame, #expr, strerror(errno)); exit(1); } } while (0)

static int equals(const char *path, const char *want)
{
	char data[100] = {0};
	FILE *f = fopen(path, "re");
	if (!f)
		return 0;
	size_t n = fread(data, 1, sizeof(data)-1, f);
	fclose(f);
	return n && !strcmp(data, want);
}

static unsigned long counter(const char *name)
{
	char path[128];
	unsigned long value = 0;
	snprintf(path, sizeof(path), "/sys/class/net/eth0/statistics/%s", name);
	FILE *f = fopen(path, "re");
	REQUIRE(f && fscanf(f, "%lu", &value) == 1);
	fclose(f);
	return value;
}

int main(int argc, char **argv)
{
	int burst = argc == 2 && !strcmp(argv[1], "--rajada");
	REQUIRE(argc == 1 || burst);
	const unsigned char mac[6] = {0x02, 0x33, 0, 0x14, 0x69, 1};
	struct utsname u;
	char *driver;
	alarm(30);
	REQUIRE(!uname(&u) && !strcmp(u.release, "7.3.11-a1469-lab"));
	REQUIRE(equals("/run/placa", "J33i laboratorio QEMU\n"));
	REQUIRE(equals("/proc/device-tree/laboratorio,rede", "loopback-interno"));
	REQUIRE(equals("/sys/class/net/eth0/carrier", "1\n"));
	driver = realpath("/sys/class/net/eth0/device/driver", NULL);
	REQUIRE(driver && !strcmp(driver, "/sys/bus/platform/drivers/s5l-fe"));
	free(driver);
	/* Local experimental EtherType. The kernel builds the Ethernet header. */
	int proto = htons(0x88b5);
	int fd = socket(AF_PACKET, SOCK_DGRAM | SOCK_CLOEXEC, proto);
	REQUIRE(fd >= 0);
	struct ifreq ifr = {.ifr_name = "eth0"};
	REQUIRE(ioctl(fd, SIOCGIFHWADDR, &ifr) == 0 && !memcmp(ifr.ifr_hwaddr.sa_data, mac, 6));
	struct sockaddr_ll peer = {
		.sll_family = AF_PACKET, .sll_protocol = proto,
		.sll_ifindex = if_nametoindex("eth0"), .sll_halen = ETH_ALEN
	};
	REQUIRE(peer.sll_ifindex > 0);
	memcpy(peer.sll_addr, mac, ETH_ALEN);
	REQUIRE(bind(fd, (void *)&peer, sizeof(peer)) == 0);
	const unsigned int lengths[] = {1, 45, 46, 47, 241, 242, 243, 244,
					256, 512, 768, 999, 1280, 1472, 1499, 1500};
	int capacity = 1024*1024;
	REQUIRE(setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &capacity, sizeof(capacity)) == 0);
	const unsigned long errors0 = counter("tx_errors");
	const unsigned long tx0 = counter("tx_packets"), rx0 = counter("rx_packets");
	const unsigned long txb = counter("tx_bytes"), rxb = counter("rx_bytes");
	unsigned long bytes = 0;
	/* Hold off reading while the 127 usable ring entries are submitted. */
	if (burst) {
		for (frame = 0; frame < 127; ++frame) {
			unsigned char first[64];
			memset(first, (unsigned char)frame, sizeof(first));
			REQUIRE(sendto(fd, first, sizeof(first), 0, (void *)&peer, sizeof(peer))
				== (ssize_t)sizeof(first));
		}
		puts("RAJADA_ARMADA quadros=127");
		fflush(stdout);
	}
	for (frame = 0; frame < 512; frame++) {
		unsigned char payload[ETH_DATA_LEN] = {0}, result[ETH_DATA_LEN];
		size_t n = lengths[frame % (sizeof(lengths)/sizeof(lengths[0]))];
		if (burst && frame < 127)
			n = 64;
		size_t padded = n < ETH_ZLEN - ETH_HLEN ? ETH_ZLEN - ETH_HLEN : n;
		for (size_t i = 0; i < n; i++)
			payload[i] = (unsigned char)(i*29 + frame*13 + (frame >> 8));
		if (burst && frame < 127)
			memset(payload, (unsigned char)frame, n);
		else
			REQUIRE(sendto(fd, payload, n, 0, (void *)&peer, sizeof(peer)) == (ssize_t)n);
		struct pollfd p = {.fd = fd, .events = POLLIN};
		REQUIRE(poll(&p, 1, burst && !frame ? 10000 : 2000) == 1 && (p.revents & POLLIN));
		struct sockaddr_ll source;
		socklen_t sl = sizeof(source);
		ssize_t r = recvfrom(fd, result, sizeof(result), MSG_TRUNC, (void *)&source, &sl);
		REQUIRE(r == (ssize_t)padded);
		REQUIRE(source.sll_ifindex == peer.sll_ifindex && source.sll_protocol == proto);
		REQUIRE(source.sll_pkttype == PACKET_HOST && !memcmp(source.sll_addr, mac, 6));
		REQUIRE(!memcmp(payload, result, padded));
		bytes += ETH_HLEN + padded;
	}
	close(fd);
	for (int i = 0; i < 20 && counter("tx_packets") - tx0 < frame; i++)
		usleep(10000);
	unsigned long tx = counter("tx_packets") - tx0, rx = counter("rx_packets") - rx0;
	unsigned long sent = counter("tx_bytes") - txb, received = counter("rx_bytes") - rxb;
	printf("FE_RESUMO tx=%lu rx=%lu bytes_tx=%lu bytes_rx=%lu previsto=%lu\n",
	       tx, rx, sent, received, bytes);
	REQUIRE(tx == frame && rx == frame && sent == bytes && received == bytes);
	printf("FE_TIMEOUTS %lu\n", counter("tx_errors") - errors0);
	REQUIRE(counter("tx_errors") - errors0 == (unsigned long)burst && !counter("rx_errors") &&
		!counter("rx_dropped") && !counter("tx_dropped"));
	printf("FE_OK quadros=%u voltas=4 tamanhos=16 bytes_sem_fcs=%lu\n", frame, bytes);
	return 0;
}
