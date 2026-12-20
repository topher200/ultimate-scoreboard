"""Joins Wi-Fi with the board's radio."""

import wifi


class BoardNetwork:
    """Joins one Wi-Fi network with the board's radio."""

    def __init__(self, ssid: str | None, password: str | None):
        """Initialize BoardNetwork.

        :param ssid: Name of the network to join
        :param password: Password of the network
        """
        self._ssid = ssid
        self._password = password

    def connect(self) -> str:
        if not wifi.radio.connected:
            wifi.radio.connect(self._ssid, self._password)
        return str(wifi.radio.ipv4_address)

    def ip_address(self) -> str | None:
        if not wifi.radio.connected:
            return None
        return str(wifi.radio.ipv4_address)
