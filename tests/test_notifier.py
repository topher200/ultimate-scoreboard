"""Tests for Notifier."""

import json

import pytest

from fakes.fake_http import FakeHttp, FakeResponse
from src.notifier import Notifier
from src.settings_store import DEFAULT_SETTINGS, NOTIFY_WEBHOOK_URL

URL = "HTTP://10.0.0.5:81"
WEBHOOK = "https://example.com/api/webhook/abc"


@pytest.fixture
def fake_http():
    return FakeHttp()


class TestNotifier:
    def test_posts_the_page_url_to_the_saved_webhook(self, fake_http, settings_store):
        settings_store.save({**DEFAULT_SETTINGS, NOTIFY_WEBHOOK_URL: WEBHOOK})
        fake_http.responses[WEBHOOK] = FakeResponse(200)

        Notifier(fake_http, settings_store).send_settings_url(URL)

        url, _, data = fake_http.posts[0]
        assert url == WEBHOOK
        assert json.loads(data) == {"url": "http://10.0.0.5:81"}

    def test_posts_nothing_without_a_webhook(self, fake_http, settings_store):
        Notifier(fake_http, settings_store).send_settings_url(URL)

        assert fake_http.posts == []

    def test_survives_a_failed_post(self, fake_http, settings_store):
        settings_store.save({**DEFAULT_SETTINGS, NOTIFY_WEBHOOK_URL: WEBHOOK})

        Notifier(fake_http, settings_store).send_settings_url(URL)

        assert len(fake_http.posts) == 1
