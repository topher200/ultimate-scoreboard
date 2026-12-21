"""Sends the settings page link to a webhook, such as a Home Assistant automation."""

import json

from src.log import WARNING, log
from src.protocols import HttpLike
from src.settings_store import NOTIFY_WEBHOOK_URL, SettingsStore

NOTIFY_TIMEOUT_S = 10


class Notifier:
    """Posts the settings page URL to the webhook saved in the settings."""

    def __init__(self, http: HttpLike, store: SettingsStore):
        """Initialize Notifier.

        :param http: HTTP session that reaches the webhook
        :param store: SettingsStore that holds the webhook URL
        """
        self._http = http
        self._store = store

    def send_settings_url(self, url: str) -> None:
        """Post `url` as JSON {"url": ...} to the webhook, if one is saved."""
        webhook = self._store.load()[NOTIFY_WEBHOOK_URL]
        if not webhook:
            return
        try:
            response = self._http.post(
                webhook,
                data=json.dumps({"url": url.lower()}),
                headers={"Content-Type": "application/json"},
                timeout=NOTIFY_TIMEOUT_S,
            )
            try:
                status = response.status_code
            finally:
                response.close()
        except Exception as e:
            log(f"Notification failed: {e}", WARNING)
            return
        if status >= 300:
            log(f"Notification returned {status}", WARNING)
