"""Basic tests for display_manager using fake implementations."""

import pytest

import src.display_manager as display_manager_module
from src.display_manager import (
    DISPLAY_HEIGHT,
    DISPLAY_WIDTH,
    FRAME_WIDTH,
    GENDER_MATCHUP,
    GENDER_MATCHUP_COUNTER,
    LEFT_TEAM,
    LEFT_TEAM_SCORE,
    LEFT_TEAM_SCORE_BOLD,
    MMP_GENDER_MATCHUP_COLOR,
    RIGHT_TEAM,
    RIGHT_TEAM_SCORE,
    RIGHT_TEAM_SCORE_BOLD,
    TEXT_INSET,
    WMP_GENDER_MATCHUP_COLOR,
)
from src.gender_manager import GenderManager


def _root_group(fake_matrix_portal):
    return fake_matrix_portal.display.root_group


class TestDisplayManager:
    """Test DisplayManager with fake hardware."""

    def test_root_group_holds_every_element(self, display_manager, fake_matrix_portal):
        """Test that the root group holds every screen element."""
        assert len(_root_group(fake_matrix_portal)) == 13

    def test_set_team_names(self, display_manager):
        display_manager.set_team_names("Red Team", "Blue Team")
        assert display_manager._labels[LEFT_TEAM].text == "Red Team"
        assert display_manager._labels[RIGHT_TEAM].text == "Blue Team"

    def test_set_scores(self, display_manager):
        display_manager.set_scores(42, 3)
        labels = display_manager._labels
        assert labels[LEFT_TEAM_SCORE].text == labels[LEFT_TEAM_SCORE_BOLD].text == "42"
        assert (
            labels[RIGHT_TEAM_SCORE].text == labels[RIGHT_TEAM_SCORE_BOLD].text == "3"
        )

    def test_set_gender_matchup_wmp(self, display_manager):
        display_manager.set_gender_matchup(GenderManager.GENDER_WMP, 2)
        matchup = display_manager._labels[GENDER_MATCHUP]
        counter = display_manager._labels[GENDER_MATCHUP_COUNTER]
        assert (matchup.text, counter.text) == ("W", "2")
        assert matchup.color == counter.color == WMP_GENDER_MATCHUP_COLOR
        assert not display_manager._frame.hidden

    def test_set_gender_matchup_mmp(self, display_manager):
        display_manager.set_gender_matchup(GenderManager.GENDER_MMP, 1)
        matchup = display_manager._labels[GENDER_MATCHUP]
        counter = display_manager._labels[GENDER_MATCHUP_COUNTER]
        assert (matchup.text, counter.text) == ("M", "1")
        assert matchup.color == counter.color == MMP_GENDER_MATCHUP_COLOR
        assert display_manager._frame.hidden

    def test_frame_hides_when_turned_off(self, display_manager):
        display_manager.set_gender_matchup(GenderManager.GENDER_WMP, 2)
        display_manager.set_frame_options(
            show_wmp_frame=False, show_mmp_frame=False, march_frame=True
        )
        assert display_manager._frame.hidden

        display_manager.set_frame_options(
            show_wmp_frame=True, show_mmp_frame=False, march_frame=True
        )
        assert not display_manager._frame.hidden

    def test_wmp_is_pinker_than_mmp(self):
        def red_minus_green(color):
            return (color >> 16) - ((color >> 8) & 0xFF)

        assert red_minus_green(WMP_GENDER_MATCHUP_COLOR) > red_minus_green(
            MMP_GENDER_MATCHUP_COLOR
        )

    def test_frame_takes_the_color_of_the_gender(self, display_manager):
        display_manager.set_frame_options(
            show_wmp_frame=True, show_mmp_frame=True, march_frame=True
        )
        palette = display_manager._frame_palette

        display_manager.set_gender_matchup(GenderManager.GENDER_WMP, 2)
        assert palette[1] == WMP_GENDER_MATCHUP_COLOR

        display_manager.set_gender_matchup(GenderManager.GENDER_MMP, 1)
        assert palette[1] == MMP_GENDER_MATCHUP_COLOR
        assert not display_manager._frame.hidden

    def test_mmp_frame_moves_the_timing_indicator_back_inside(self, display_manager):
        display_manager.set_gender_matchup(GenderManager.GENDER_MMP, 1)
        assert display_manager._timing_indicator.y == DISPLAY_HEIGHT - 2

        display_manager.set_frame_options(
            show_wmp_frame=True, show_mmp_frame=True, march_frame=True
        )
        assert not display_manager._frame.hidden
        assert display_manager._timing_indicator.y == DISPLAY_HEIGHT - FRAME_WIDTH - 1

    def test_wmp_without_frame_moves_the_timing_indicator_down(self, display_manager):
        display_manager.set_gender_matchup(GenderManager.GENDER_WMP, 2)
        display_manager.set_frame_options(
            show_wmp_frame=False, show_mmp_frame=True, march_frame=True
        )
        assert display_manager._timing_indicator.y == DISPLAY_HEIGHT - 2

    def test_frame_stays_hidden_until_the_first_matchup(self, display_manager):
        display_manager.set_frame_options(
            show_wmp_frame=True, show_mmp_frame=False, march_frame=True
        )
        assert display_manager._frame.hidden

    def test_frame_holds_still_when_marching_is_off(self, display_manager, monkeypatch):
        display_manager.set_frame_options(
            show_wmp_frame=True, show_mmp_frame=False, march_frame=False
        )
        display_manager.march_frame()
        start = display_manager_module.time.monotonic()
        monkeypatch.setattr(
            display_manager_module.time,
            "monotonic",
            lambda: start + 3 * display_manager_module.FRAME_MARCH_STEP_SECONDS,
        )
        display_manager.animate_frame()
        assert display_manager._frame_offset == 0

    def test_frame_is_dashed_at_rest(self, display_manager):
        bitmap = display_manager._frame.bitmap
        for y in range(FRAME_WIDTH):
            top_row = [bitmap[x, y] for x in range(16)]
            assert top_row == [1, 1, 1, 1, 1, 0, 0, 0] * 2

    def test_frame_lights_only_the_screen_edge(self, display_manager):
        bitmap = display_manager._frame.bitmap
        right, bottom = DISPLAY_WIDTH - 1, DISPLAY_HEIGHT - 1
        for y in range(DISPLAY_HEIGHT):
            for x in range(DISPLAY_WIDTH):
                if min(x, y, right - x, bottom - y) >= FRAME_WIDTH:
                    assert bitmap[x, y] == 0

    def test_show_and_hide_wifi_search(self, display_manager):
        assert not display_manager.wifi_search_shown

        display_manager.show_wifi_search()
        assert display_manager.wifi_search_shown

        display_manager.hide_wifi_search()
        assert not display_manager.wifi_search_shown

    def test_update_notice_covers_the_screen_while_shown(self, display_manager):
        assert not display_manager.update_notice_shown

        display_manager.show_update_notice()
        assert display_manager.update_notice_shown
        assert display_manager._main_group[-1] is display_manager._update_notice

        display_manager.hide_update_notice()
        assert not display_manager.update_notice_shown

    def test_timing_indicator_inside_the_frame(self, display_manager):
        """Test that the timing indicator sits just inside the frame, right-aligned."""
        from src.timing_indicator import TIMING_INDICATOR_PIXEL_COUNT

        tile_grid = display_manager._timing_indicator
        assert tile_grid.y == DISPLAY_HEIGHT - FRAME_WIDTH - 1
        assert tile_grid.x == TEXT_INSET
        assert tile_grid.x + TIMING_INDICATOR_PIXEL_COUNT == DISPLAY_WIDTH - TEXT_INSET
        assert tile_grid.bitmap.width == TIMING_INDICATOR_PIXEL_COUNT

    def test_mmp_timing_indicator_sits_one_row_above_the_bottom(self, display_manager):
        """Test that an MMP point moves the timing indicator down, and a WMP point moves it back."""
        display_manager.set_gender_matchup(GenderManager.GENDER_WMP, 1)
        wmp_x = display_manager._timing_indicator.x

        display_manager.set_gender_matchup(GenderManager.GENDER_MMP, 1)
        assert display_manager._timing_indicator.y == DISPLAY_HEIGHT - 2
        assert display_manager._timing_indicator.x == wmp_x

        display_manager.set_gender_matchup(GenderManager.GENDER_WMP, 2)
        assert display_manager._timing_indicator.y == DISPLAY_HEIGHT - FRAME_WIDTH - 1

    def _lit_pixels(self, display_manager):
        bitmap = display_manager._timing_indicator_bitmap
        return [bitmap[i, 0] for i in range(bitmap.width)]

    def test_timing_indicator_starts_empty(self, display_manager):
        """Test that the timing indicator shows no pixels on startup."""
        assert sum(self._lit_pixels(display_manager)) == 0

    def test_update_timing_indicator_lights_right_most_pixels(self, display_manager):
        """Test that update_timing_indicator lights the right-most pixels."""
        from src.timing_indicator import TIMING_INDICATOR_PIXEL_COUNT

        display_manager.update_timing_indicator(3)
        expected = [0] * (TIMING_INDICATOR_PIXEL_COUNT - 3) + [1] * 3
        assert self._lit_pixels(display_manager) == expected

    def test_update_timing_indicator_hides_all(self, display_manager):
        """Test that update_timing_indicator hides all pixels when count is 0."""
        display_manager.update_timing_indicator(3)
        display_manager.update_timing_indicator(0)
        assert sum(self._lit_pixels(display_manager)) == 0

    def test_update_timing_indicator_shows_all(self, display_manager):
        """Test that update_timing_indicator lights all pixels when count is max."""
        from src.timing_indicator import TIMING_INDICATOR_PIXEL_COUNT

        display_manager.update_timing_indicator(TIMING_INDICATOR_PIXEL_COUNT)
        assert self._lit_pixels(display_manager) == [1] * TIMING_INDICATOR_PIXEL_COUNT

    def test_update_timing_indicator_clamps_to_max(self, display_manager):
        """Test that update_timing_indicator clamps count to max."""
        from src.timing_indicator import TIMING_INDICATOR_PIXEL_COUNT

        display_manager.update_timing_indicator(TIMING_INDICATOR_PIXEL_COUNT + 10)
        assert self._lit_pixels(display_manager) == [1] * TIMING_INDICATOR_PIXEL_COUNT

    def test_update_timing_indicator_clamps_to_zero(self, display_manager):
        """Test that update_timing_indicator clamps negative count to 0."""
        display_manager.update_timing_indicator(-5)
        assert sum(self._lit_pixels(display_manager)) == 0


class TestFrameDrawingAllocations:
    """CircuitPython allocates a tuple per item for enumerate() and zip().

    Frame redraws run several times a second, so that garbage causes visible
    garbage collection pauses on the board.
    """

    @pytest.fixture(autouse=True)
    def forbid_tuple_iterators(self, display_manager, monkeypatch):
        def forbidden(*args):
            raise AssertionError("frame drawing must not allocate per pixel")

        monkeypatch.setattr(
            display_manager_module, "enumerate", forbidden, raising=False
        )
        monkeypatch.setattr(display_manager_module, "zip", forbidden, raising=False)

    def test_marching_frame(self, display_manager, monkeypatch):
        display_manager.march_frame()
        start = display_manager._frame_march_start
        for step in range(1, 10):
            monkeypatch.setattr(
                display_manager_module.time,
                "monotonic",
                lambda step=step: (
                    start + step * display_manager_module.FRAME_MARCH_STEP_SECONDS
                ),
            )
            display_manager.animate_frame()

    def test_timing_indicator_update(self, display_manager):
        display_manager.update_timing_indicator(5)
        display_manager.update_timing_indicator(0)
