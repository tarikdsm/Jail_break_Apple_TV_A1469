// SPDX-License-Identifier: GPL-2.0-only
/* Execute the production PHY init callback with aligned words in guest RAM. */
#include <kunit/device.h>
#include <kunit/test.h>

static void a1469_phy_verify(struct kunit *test, int sel, bool use_pcgcctl)
{
	struct s5l_usbphy *p;
	struct phy *phy;
	u32 *mem;
	u32 saved = 0xa5236582;
	u32 final = sel < 0 ? saved : (saved & ~3U) | (sel & 3U);

	p = kunit_kzalloc(test, sizeof(*p), GFP_KERNEL);
	KUNIT_ASSERT_NOT_NULL(test, p);
	phy = kunit_kzalloc(test, sizeof(*phy), GFP_KERNEL);
	KUNIT_ASSERT_NOT_NULL(test, phy);
	p->dev = kunit_device_register(test, "a1469-usb-lab");
	KUNIT_ASSERT_NOT_ERR_OR_NULL(test, p->dev);
	mem = kunit_kzalloc(test, 0x200, GFP_KERNEL);
	KUNIT_ASSERT_NOT_NULL(test, mem);
	p->base = (void __force __iomem *)mem;
	p->ref_clock_sel = sel;
	p->tune1 = OPHY_TUNE1_DEFAULT;
	p->tune2 = OPHY_TUNE2_DEFAULT;
	writel(saved, p->base + OPHYCLK);
	writel(0x28, p->base + ORSTCON);
	writel(0x6d, p->base + OPHY_HSICTUNE);
	writel(0x2bf, p->base + 0x100);
	if (use_pcgcctl)
		p->pcgcctl = p->base + 0x100;
	phy_set_drvdata(phy, p);
	KUNIT_ASSERT_EQ(test, s5l_usbphy_ops.init(phy), 0);
	KUNIT_EXPECT_EQ(test, readl(p->base + OPHYCLK), final);
	KUNIT_EXPECT_EQ(test, readl(p->base + OPHYPWR), 6U);
	KUNIT_EXPECT_EQ(test, readl(p->base + OPHYUNK1), 6U);
	KUNIT_EXPECT_EQ(test, readl(p->base + ORSTCON), 0x28U);
	KUNIT_EXPECT_EQ(test, readl(p->base + OPHY_UOTGTUNE1), 0x349U);
	KUNIT_EXPECT_EQ(test, readl(p->base + OPHY_UOTGTUNE2), 0x6ff3U);
	KUNIT_EXPECT_EQ(test, readl(p->base + OPHY_HSICTUNE), 0x6dU);
	KUNIT_EXPECT_EQ(test, readl(p->base + 0x100), use_pcgcctl ? 0x2bcU : 0x2bfU);
	KUNIT_EXPECT_EQ(test, s5l_usbphy_ops.exit(phy), 0);
}

static void a1469_phy_preserve(struct kunit *test)
{
	a1469_phy_verify(test, -1, true);
}

static void a1469_phy_explicit(struct kunit *test)
{
	a1469_phy_verify(test, 1, true);
}

static void a1469_phy_no_pcgcctl(struct kunit *test)
{
	a1469_phy_verify(test, -1, false);
}

static struct kunit_case a1469_phy_cases[] = {
	KUNIT_CASE(a1469_phy_preserve),
	KUNIT_CASE(a1469_phy_explicit),
	KUNIT_CASE(a1469_phy_no_pcgcctl),
	{}
};

static struct kunit_suite a1469_phy_suite = {
	.name = "s5l-usb-phy-a1469",
	.test_cases = a1469_phy_cases,
};
kunit_test_suite(a1469_phy_suite);
