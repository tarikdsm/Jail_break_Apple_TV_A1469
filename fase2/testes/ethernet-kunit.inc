// SPDX-License-Identifier: GPL-2.0-only
/* White-box driver tests built into the ARM lab kernel only. */
#include <kunit/test.h>

static void a1469_ring_wrap(struct kunit *test)
{
	unsigned int i, index = 0;

	for (i = 0; i < RING_SIZE * 8; ++i) {
		KUNIT_ASSERT_EQ(test, index, i % RING_SIZE);
		index = s5l_fe_next(index);
	}
	KUNIT_EXPECT_EQ(test, index, 0U);
}

static void a1469_frame_length(struct kunit *test)
{
	u32 size;

	for (size = 0; size <= RX_STATUS_LEN; ++size) {
		unsigned int expected = 0;

		if (size >= ETH_HLEN + ETH_FCS_LEN && size <= RX_BUF_SIZE)
			expected = size - ETH_FCS_LEN;
		KUNIT_ASSERT_EQ(test, s5l_fe_rx_length(size), expected);
		KUNIT_ASSERT_EQ(test, s5l_fe_rx_length(size | RX_STATUS_ERR), 0U);
		KUNIT_ASSERT_EQ(test, s5l_fe_rx_length(size | DESC_OWN), 0U);
	}
}

static int a1469_no_buffer(struct s5l_fe *p, unsigned int i)
{
	return -ENOMEM;
}

static int a1469_replace(struct s5l_fe *p, unsigned int i)
{
	p->rx_buf[i] = p->rx_buf[1];
	p->rx_ring[i].buf = cpu_to_le32(p->rx_buf[1].dma);
	s5l_fe_rx_rearm(&p->rx_ring[i]);
	return 0;
}

/* The stand-ins are opaque identities. No DMA is requested or simulated. */
static struct s5l_fe *a1469_test_state(struct kunit *test)
{
	struct s5l_fe *p = kunit_kzalloc(test, sizeof(*p), GFP_KERNEL);

	if (!p)
		return NULL;
	p->rx_ring = kunit_kzalloc(test, sizeof(*p->rx_ring), GFP_KERNEL);
	p->rx_buf[0].skb = kunit_kzalloc(test, sizeof(struct sk_buff), GFP_KERNEL);
	p->rx_buf[1].skb = kunit_kzalloc(test, sizeof(struct sk_buff), GFP_KERNEL);
	if (!p->rx_ring || !p->rx_buf[0].skb || !p->rx_buf[1].skb)
		return NULL;
	p->rx_buf[0].dma = 0x12000;
	p->rx_buf[1].dma = 0x23000;
	p->rx_ring[0].buf = cpu_to_le32(p->rx_buf[0].dma);
	p->rx_ring[0].ctrl = cpu_to_le32(RX_BUF_SIZE | RX_CTRL_EOR);
	return p;
}

static void a1469_refill_failure(struct kunit *test)
{
	struct s5l_fe *p = a1469_test_state(test);
	struct s5l_fe_buf old;
	struct sk_buff *saved;
	unsigned int i;

	KUNIT_ASSERT_NOT_NULL(test, p);
	saved = p->rx_buf[0].skb;
	for (i = 0; i < RING_SIZE; ++i) {
		p->rx_ring[0].status = cpu_to_le32(1518);
		KUNIT_ASSERT_FALSE(test, s5l_fe_rx_exchange(p, 0, &old, a1469_no_buffer));
		KUNIT_ASSERT_PTR_EQ(test, p->rx_buf[0].skb, saved);
		KUNIT_ASSERT_EQ(test, p->rx_buf[0].dma, 0x12000U);
		KUNIT_ASSERT_EQ(test, le32_to_cpu(p->rx_ring[0].buf), 0x12000U);
		KUNIT_ASSERT_EQ(test, le32_to_cpu(p->rx_ring[0].status), DESC_OWN);
		KUNIT_ASSERT_EQ(test, le32_to_cpu(p->rx_ring[0].ctrl),
				RX_BUF_SIZE | RX_CTRL_EOR);
	}
}

static void a1469_refill_success(struct kunit *test)
{
	struct s5l_fe *p = a1469_test_state(test);
	struct s5l_fe_buf old;
	struct sk_buff *saved;

	KUNIT_ASSERT_NOT_NULL(test, p);
	saved = p->rx_buf[0].skb;
	KUNIT_ASSERT_TRUE(test, s5l_fe_rx_exchange(p, 0, &old, a1469_replace));
	KUNIT_EXPECT_PTR_EQ(test, old.skb, saved);
	KUNIT_EXPECT_EQ(test, old.dma, 0x12000U);
	KUNIT_EXPECT_PTR_EQ(test, p->rx_buf[0].skb, p->rx_buf[1].skb);
	KUNIT_EXPECT_EQ(test, p->rx_buf[0].dma, 0x23000U);
	KUNIT_EXPECT_EQ(test, le32_to_cpu(p->rx_ring[0].buf), 0x23000U);
	KUNIT_EXPECT_EQ(test, le32_to_cpu(p->rx_ring[0].status), DESC_OWN);
}

static void a1469_mac_registers(struct kunit *test)
{
	static const u8 address[ETH_ALEN] = { 0x02, 0x45, 0xab, 0xcd, 0xef, 0x01 };
	struct s5l_fe *p = kunit_kzalloc(test, sizeof(*p), GFP_KERNEL);

	KUNIT_ASSERT_NOT_NULL(test, p);
	p->ndev = kunit_kzalloc(test, sizeof(*p->ndev), GFP_KERNEL);
	KUNIT_ASSERT_NOT_NULL(test, p->ndev);
	p->ndev->dev_addr = address;
	p->base = (void __force __iomem *)kunit_kzalloc(test, 0x200, GFP_KERNEL);
	KUNIT_ASSERT_NOT_NULL(test, p->base);
	s5l_fe_set_mac_addr(p);
	KUNIT_EXPECT_EQ(test, fe_rd(p, MAC_ADDR1_0), 0x4502U);
	KUNIT_EXPECT_EQ(test, fe_rd(p, MAC_ADDR1_2), 0xcdabU);
	KUNIT_EXPECT_EQ(test, fe_rd(p, MAC_ADDR1_4), 0x01efU);
	KUNIT_EXPECT_EQ(test, fe_rd(p, MAC_ADDR_CTRL), 1U);
}

static struct kunit_case a1469_cases[] = {
	KUNIT_CASE(a1469_ring_wrap),
	KUNIT_CASE(a1469_frame_length),
	KUNIT_CASE(a1469_refill_failure),
	KUNIT_CASE(a1469_refill_success),
	KUNIT_CASE(a1469_mac_registers),
	{}
};

static struct kunit_suite a1469_suite = {
	.name = "s5l-fe-a1469",
	.test_cases = a1469_cases,
};
kunit_test_suite(a1469_suite);
