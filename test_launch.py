"""Tests for the desktop/mobile launch configuration."""

import unittest

from launch import DEVICE_SIZES, parse_device


class LaunchTests(unittest.TestCase):
    def test_desktop_aliases(self) -> None:
        self.assertEqual(parse_device("desktop"), "desktop")
        self.assertEqual(parse_device("laptop"), "desktop")

    def test_mobile_aliases(self) -> None:
        self.assertEqual(parse_device("mobile"), "mobile")
        self.assertEqual(parse_device("phone"), "mobile")

    def test_invalid_device(self) -> None:
        with self.assertRaises(ValueError):
            parse_device("tablet")

    def test_window_sizes(self) -> None:
        self.assertEqual(DEVICE_SIZES["desktop"], "1440,900")
        self.assertEqual(DEVICE_SIZES["mobile"], "390,844")


if __name__ == "__main__":
    unittest.main()
