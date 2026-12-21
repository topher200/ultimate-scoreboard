"""Tests for SettingsStore."""

import pytest

from src.settings_store import (
    DEFAULT_SETTINGS,
    LEFT_TEAM_NAME,
    MARCH_WMP_FRAME,
    NOTIFY_WEBHOOK_URL,
    RIGHT_TEAM_NAME,
    SHOW_MMP_FRAME,
    SHOW_WMP_FRAME,
    SettingsStore,
)


class TestSettingsStore:
    def test_blank_memory_loads_defaults(self, settings_store):
        assert settings_store.load() == DEFAULT_SETTINGS

    def test_erased_flash_loads_defaults(self):
        store = SettingsStore(bytearray(b"\xff" * 64))

        assert store.load() == DEFAULT_SETTINGS

    def test_save_then_load(self, settings_store):
        saved = {
            LEFT_TEAM_NAME: "Phoenix",
            RIGHT_TEAM_NAME: "Tigers",
            SHOW_WMP_FRAME: False,
            SHOW_MMP_FRAME: True,
            MARCH_WMP_FRAME: False,
            NOTIFY_WEBHOOK_URL: "https://example.com/api/webhook/abc",
        }
        settings_store.save(saved)

        assert settings_store.load() == saved

    def test_missing_and_unknown_keys(self, settings_store):
        settings_store.save({LEFT_TEAM_NAME: "Phoenix", "unknown": "x"})

        assert settings_store.load() == {
            **DEFAULT_SETTINGS,
            LEFT_TEAM_NAME: "Phoenix",
        }

    def test_values_of_the_wrong_type_load_defaults(self, settings_store):
        settings_store.save({LEFT_TEAM_NAME: 5, SHOW_WMP_FRAME: "no"})

        assert settings_store.load() == DEFAULT_SETTINGS

    def test_corrupt_json_loads_defaults(self):
        nvm = bytearray(64)
        nvm[0:5] = b"\x00\x03{{{"

        assert SettingsStore(nvm).load() == DEFAULT_SETTINGS

    def test_save_too_large_raises(self):
        store = SettingsStore(bytearray(16))

        with pytest.raises(ValueError):
            store.save({LEFT_TEAM_NAME: "x" * 100})


class TestClearTeamNames:
    def test_sets_default_names_and_keeps_other_settings(self, settings_store):
        settings_store.save(
            {
                **DEFAULT_SETTINGS,
                LEFT_TEAM_NAME: "Phoenix",
                RIGHT_TEAM_NAME: "Tigers",
                SHOW_WMP_FRAME: False,
            }
        )

        settings_store.clear_team_names()

        assert settings_store.load() == {**DEFAULT_SETTINGS, SHOW_WMP_FRAME: False}

    def test_writes_nothing_when_names_are_defaults(self):
        nvm = bytearray(256)
        store = SettingsStore(nvm)

        store.clear_team_names()

        assert nvm == bytearray(256)
