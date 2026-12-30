// SPDX-License-Identifier: GPL-2.0-only
/* Integration test for g_cdc + dummy_hcd on an ARM guest, no physical devices. */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <limits.h>
#include <fcntl.h>
#include <linux/netlink.h>
#include <linux/rtnetlink.h>
#include <net/if.h>
#include <poll.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/utsname.h>
#include <sys/wait.h>
#include <termios.h>
#include <unistd.h>

static void fail(const char *message)
{
	fprintf(stderr, "ERRO %s (%s)\n", message, strerror(errno));
	exit(1);
}

#define REQUIRE(TEST) do { if (!(TEST)) fail(#TEST); } while (0)
static const char *gadget = "10.77.0.1", *host = "10.77.0.2";
static const size_t sizes[] = {1, 17, 63, 64, 65, 257, 511, 512, 513, 1024, 1472};

static int line_is(const char *path, const char *value)
{
	char line[128];
	FILE *f = fopen(path, "re");
	if (!f)
		return 0;
	int ok = fgets(line, sizeof(line), f) != NULL;
	fclose(f);
	if (!ok)
		return 0;
	line[strcspn(line, "\r\n")] = 0;
	return !strcmp(line, value);
}

static void virtual_only(void)
{
	struct utsname u;
	char path[PATH_MAX];
	REQUIRE(!uname(&u) && !strcmp(u.release, "7.3.11-a1469-lab"));
	REQUIRE(line_is("/run/placa", "V2P-CA9") ||
		line_is("/run/placa", "J33i laboratorio QEMU"));
	REQUIRE(line_is("/sys/class/udc/dummy_udc.0/state", "configured"));
	REQUIRE(realpath("/sys/class/net/usb1/device/driver", path) &&
		!strcmp(path, "/sys/bus/usb/drivers/cdc_ether"));
	REQUIRE(realpath("/sys/class/net/usb1", path) && strstr(path, "dummy_hcd"));
	REQUIRE(realpath("/sys/class/tty/ttyACM0", path) && strstr(path, "dummy_hcd"));
	REQUIRE(realpath("/sys/class/net/usb0", path) && strstr(path, "dummy_udc"));
}

static void pattern(unsigned char *buf, size_t size, int seed)
{
	for (size_t i = 0; i < size; i++)
		buf[i] = (unsigned char)(seed * 31 + 19 * i + i / 7);
}

static void terminal(int fd)
{
	struct termios settings;
	REQUIRE(tcgetattr(fd, &settings) == 0);
	cfmakeraw(&settings);
	settings.c_cflag |= CLOCAL | CREAD;
	REQUIRE(tcsetattr(fd, TCSANOW, &settings) == 0);
	REQUIRE(tcflush(fd, TCIOFLUSH) == 0);
}

static void xfer(int source, int target, size_t size, int seed)
{
	unsigned char src[2048], dst[2048];
	pattern(src, size, seed);
	size_t done = 0;
	while (done < size) {
		ssize_t n = write(source, src + done, size - done);
		REQUIRE(n > 0);
		done += n;
	}
	done = 0;
	while (done < size) {
		struct pollfd p = {.fd = target, .events = POLLIN};
		REQUIRE(poll(&p, 1, 3000) == 1 && (p.revents & POLLIN));
		ssize_t n = read(target, dst + done, size - done);
		REQUIRE(n > 0);
		done += n;
	}
	REQUIRE(!memcmp(src, dst, size));
}

static void serial(void)
{
	int a = open("/dev/ttyACM0", O_RDWR | O_NOCTTY);
	REQUIRE(a >= 0);
	terminal(a);
	int b = open("/dev/ttyGS0", O_RDWR | O_NOCTTY);
	REQUIRE(b >= 0);
	terminal(b);
	unsigned long count = 0;
	for (int j = 0; j < 4; j++)
		for (unsigned int i = 0; i < sizeof(sizes)/sizeof(sizes[0]); i++) {
			xfer(a, b, sizes[i], j*22 + 2*i);
			xfer(b, a, sizes[i], j*22 + 2*i + 1);
			count += sizes[i];
		}
	printf("ACM_OK bytes_por_sentido=%lu transferencias_por_sentido=44\n", count);
	close(b);
	close(a);
}

/* Move only the host end of the virtual USB link into an ephemeral netns. */
static void move_to_pid(pid_t child)
{
	int fd = socket(AF_NETLINK, SOCK_RAW | SOCK_CLOEXEC, NETLINK_ROUTE);
	REQUIRE(fd >= 0);
	struct {
		struct nlmsghdr hdr;
		struct ifinfomsg link;
		struct rtattr attr;
		uint32_t pid;
	} req = {
		.hdr = {.nlmsg_len = sizeof(req), .nlmsg_type = RTM_NEWLINK,
			.nlmsg_flags = NLM_F_REQUEST | NLM_F_ACK, .nlmsg_seq = 1},
		.link = {.ifi_family = AF_UNSPEC, .ifi_index = if_nametoindex("usb1")},
		.attr = {.rta_len = RTA_LENGTH(sizeof(uint32_t)), .rta_type = IFLA_NET_NS_PID},
		.pid = child,
	};
	REQUIRE(req.link.ifi_index > 0);
	struct sockaddr_nl kernel = {.nl_family = AF_NETLINK};
	REQUIRE(sendto(fd, &req, sizeof(req), 0, (void *)&kernel, sizeof(kernel)) == sizeof(req));
	union { struct nlmsghdr msg; char bytes[4096]; } reply;
	int len = recv(fd, &reply, sizeof(reply), 0);
	struct nlmsghdr *m = &reply.msg;
	REQUIRE(len >= (int)NLMSG_LENGTH(sizeof(struct nlmsgerr)) &&
		NLMSG_OK(m, len) && m->nlmsg_type == NLMSG_ERROR && m->nlmsg_seq == 1);
	const struct nlmsgerr *response = NLMSG_DATA(m);
	if (response->error) {
		errno = -response->error;
		fail("RTM_NEWLINK");
	}
	close(fd);
}

static struct sockaddr_in endpoint(const char *name)
{
	struct sockaddr_in addr = {.sin_family = AF_INET, .sin_port = htons(17691)};
	REQUIRE(inet_pton(AF_INET, name, &addr.sin_addr) == 1);
	return addr;
}

static unsigned long counter(const char *iface, const char *stat)
{
	char path[128];
	unsigned long val;
	snprintf(path, sizeof(path), "/sys/class/net/%s/statistics/%s_packets", iface, stat);
	FILE *f = fopen(path, "re");
	REQUIRE(f && fscanf(f, "%lu", &val) == 1);
	fclose(f);
	return val;
}

static void sync_peer(int fd)
{
	char ch = 'A';
	REQUIRE(write(fd, &ch, 1) == 1 && read(fd, &ch, 1) == 1 && ch == 'A');
}

static void ecm(void)
{
	int sync[2];
	REQUIRE(socketpair(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0, sync) == 0);
	pid_t pid = fork();
	REQUIRE(pid >= 0);
	int child = !pid;
	int ctl = sync[child];
	close(sync[!child]);
	if (child) {
		alarm(20);
		REQUIRE(unshare(CLONE_NEWNET) == 0);
	}
	sync_peer(ctl);
	if (!child)
		move_to_pid(pid);
	sync_peer(ctl);
	const char *iface = child ? "usb1" : "usb0";
	REQUIRE(!if_nametoindex(child ? "usb0" : "usb1") && if_nametoindex(iface));
	REQUIRE(system(child ?
		"ip link set lo up && ip link set usb1 up && ip addr add 10.77.0.2/24 dev usb1" :
		"ip link set usb0 up && ip addr add 10.77.0.1/24 dev usb0") == 0);
	struct sockaddr_in local = endpoint(child ? host : gadget);
	struct sockaddr_in other = endpoint(child ? gadget : host);
	int sd = socket(AF_INET, SOCK_DGRAM | SOCK_CLOEXEC, 0);
	REQUIRE(sd >= 0);
	REQUIRE(setsockopt(sd, SOL_SOCKET, SO_BINDTODEVICE, iface, strlen(iface)+1) == 0);
	REQUIRE(bind(sd, (void *)&local, sizeof(local)) == 0);
	sync_peer(ctl);
	unsigned long rx0 = 0, tx0 = 0;
	if (!child) {
		rx0 = counter(iface, "rx");
		tx0 = counter(iface, "tx");
	}
	unsigned long bytes = 0;
	for (int j = 0; j < 8; j++)
		for (unsigned int i = 0; i < sizeof(sizes)/sizeof(sizes[0]); i++) {
			size_t n = sizes[i];
			unsigned char data[1472], result[1472], expected[1472];
			pattern(data, n, j*22 + i*2 + child);
			pattern(expected, n, j*22 + i*2 + !child);
			for (int side = 0; side < 2; side++) {
				if (side == child) {
					REQUIRE(sendto(sd, data, n, 0, (void *)&other, sizeof(other)) == (ssize_t)n);
				} else {
					struct pollfd p = {.fd = sd, .events = POLLIN};
					REQUIRE(poll(&p, 1, 3000) == 1 && (p.revents & POLLIN));
					struct sockaddr_in from;
					socklen_t sl = sizeof(from);
					REQUIRE(recvfrom(sd, result, sizeof(result), MSG_TRUNC,
							 (void *)&from, &sl) == (ssize_t)n);
					REQUIRE(from.sin_addr.s_addr == other.sin_addr.s_addr &&
						from.sin_port == other.sin_port && !memcmp(result, expected, n));
				}
			}
			bytes += n;
		}
	sync_peer(ctl);
	close(ctl);
	close(sd);
	if (child)
		_exit(0);
	int status = 0;
	REQUIRE(waitpid(pid, &status, 0) == pid && WIFEXITED(status) && WEXITSTATUS(status) == 0);
	unsigned long rx = counter(iface, "rx") - rx0, tx = counter(iface, "tx") - tx0;
	REQUIRE(rx >= 88 && tx >= 88);
	printf("ECM_OK UDP_por_sentido=88 bytes_por_sentido=%lu rx=%lu tx=%lu netns=2\n", bytes, rx, tx);
}

int main(void)
{
	alarm(40);
	setvbuf(stdout, NULL, _IONBF, 0);
	virtual_only();
	puts("VIRTUAL_OK dummy_hcd dummy_udc usb0 usb1 ttyGS0 ttyACM0");
	serial();
	ecm();
	return 0;
}
