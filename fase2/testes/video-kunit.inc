// SPDX-License-Identifier: GPL-2.0-only
/* No display is attached. Cover the S5L DRM logic, not the physical link. */
#include <kunit/test.h>

static void a1469_video_default(struct kunit *test)
{
	KUNIT_ASSERT_EQ(test, max_pixclk_khz, 65000U);
	KUNIT_EXPECT_EQ(test, drm_mode_vrefresh(&s5l_rb_720p60), 60);
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&s5l_rb_720p60), MODE_OK);
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&s5l_cea_720p60), MODE_CLOCK_HIGH);
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&s5l_cea_720p30), MODE_CLOCK_HIGH);
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&s5l_cea_1080p30), MODE_CLOCK_HIGH);
}

static void a1469_video_limits(struct kunit *test)
{
	struct drm_display_mode m = s5l_rb_720p60;

	m.flags |= DRM_MODE_FLAG_INTERLACE;
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&m), MODE_NO_INTERLACE);
	m = s5l_rb_720p60;
	m.hdisplay = S5L_MAX_W + 1;
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&m), MODE_BAD);
	m = s5l_rb_720p60;
	m.vdisplay = S5L_MAX_H + 1;
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&m), MODE_BAD);
	m = s5l_rb_720p60;
	m.hsync_start = m.hdisplay + 1;
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&m), MODE_HSYNC);
	m = s5l_rb_720p60;
	m.clock = 65001;
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&m), MODE_CLOCK_HIGH);
	m.clock = 65000;
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&m), MODE_OK);
	m.clock = 10000;
	KUNIT_EXPECT_EQ(test, s5l_mode_ok(&m), MODE_CLOCK_RANGE);
}

static void a1469_video_phy_table(struct kunit *test)
{
	const struct s5l_phy_cfg *cfg;
	unsigned int i;

	for (i = 0; i < ARRAY_SIZE(s5l_phy_cfgs); ++i) {
		cfg = s5l_phy_find(s5l_phy_cfgs[i].clock);
		KUNIT_ASSERT_NOT_NULL(test, cfg);
		KUNIT_ASSERT_EQ(test, cfg->clock, s5l_phy_cfgs[i].clock);
	}
	cfg = s5l_phy_find(64109000UL);
	KUNIT_ASSERT_NOT_NULL(test, cfg);
	KUNIT_EXPECT_EQ(test, cfg->clock, 64108999U);
	KUNIT_EXPECT_PTR_EQ(test, s5l_phy_find(1), NULL);
}

static void a1469_video_order(struct kunit *test)
{
	struct drm_display_mode other = s5l_rb_720p60;

	KUNIT_EXPECT_TRUE(test, s5l_same_aspect(&s5l_cea_1080p30, &s5l_rb_720p60));
	other.hdisplay = 960;
	KUNIT_EXPECT_FALSE(test, s5l_same_aspect(&s5l_cea_1080p30, &other));
	KUNIT_EXPECT_TRUE(test, s5l_mode_better(&s5l_rb_720p60, &s5l_cea_720p30,
					       &s5l_cea_720p60));
	KUNIT_EXPECT_FALSE(test, s5l_mode_better(&s5l_cea_720p30, &s5l_rb_720p60,
						&s5l_cea_720p60));
}

static struct kunit_case a1469_video_cases[] = {
	KUNIT_CASE(a1469_video_default),
	KUNIT_CASE(a1469_video_limits),
	KUNIT_CASE(a1469_video_phy_table),
	KUNIT_CASE(a1469_video_order),
	{}
};

static struct kunit_suite a1469_video_suite = {
	.name = "s5l-video-a1469",
	.test_cases = a1469_video_cases,
};
kunit_test_suite(a1469_video_suite);
