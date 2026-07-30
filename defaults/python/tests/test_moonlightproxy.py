import asyncio
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from lib import utils
from lib.moonlightproxy import MoonlightProxy, resolve_stream_app_name


class ResolveStreamAppNameTests(unittest.TestCase):
    def test_exact_name(self):
        self.assertEqual("MoonDeckStream", resolve_stream_app_name("MoonDeckStream", ["MoonDeckStream"]))

    def test_exact_name_is_case_insensitive(self):
        self.assertEqual("moondeckstream", resolve_stream_app_name("MoonDeckStream", ["moondeckstream"]))

    def test_vibepollo_zero_width_space_prefix(self):
        raw_name = "\u200b\u200bMoonDeckStream"
        self.assertEqual(raw_name, resolve_stream_app_name("MoonDeckStream", [raw_name]))

    def test_vibepollo_zero_width_non_joiner_prefix(self):
        raw_name = "\u200c\u200cMoonDeckStream"
        self.assertEqual(raw_name, resolve_stream_app_name("MoonDeckStream", [raw_name]))

    def test_mixed_vibepollo_prefix(self):
        raw_name = "\u200b\u200c\u200bMoonDeckStream"
        self.assertEqual(raw_name, resolve_stream_app_name("MoonDeckStream", [raw_name]))

    def test_interior_zero_width_character_is_not_removed(self):
        self.assertIsNone(resolve_stream_app_name("MoonDeckStream", ["Moon\u200bDeckStream"]))

    def test_exact_match_wins_over_decorated_match(self):
        self.assertEqual(
            "MoonDeckStream",
            resolve_stream_app_name("MoonDeckStream", ["\u200bMoonDeckStream", "MoonDeckStream"]),
        )

    def test_no_match(self):
        self.assertIsNone(resolve_stream_app_name("MoonDeckStream", ["Desktop"]))

    def test_ambiguous_decorated_match(self):
        self.assertIsNone(
            resolve_stream_app_name("MoonDeckStream", ["\u200bMoonDeckStream", "\u200cMoonDeckStream"])
        )


class ResolveHostAppTests(unittest.TestCase):
    def setUp(self):
        self.proxy = MoonlightProxy.__new__(MoonlightProxy)

    def test_returns_raw_advertised_name(self):
        raw_name = "\u200b\u200cMoonDeckStream"
        self.proxy.get_apps = AsyncMock(return_value=[raw_name])

        resolved = asyncio.run(self.proxy.resolve_host_app("host", "MoonDeckStream"))

        self.assertEqual(raw_name, resolved)

    def test_listing_failure_falls_back_to_requested_name(self):
        self.proxy.get_apps = AsyncMock(side_effect=RuntimeError("list failed"))

        resolved = asyncio.run(self.proxy.resolve_host_app("host", "MoonDeckStream"))

        self.assertEqual("MoonDeckStream", resolved)

    def test_ambiguous_listing_falls_back_to_requested_name(self):
        self.proxy.get_apps = AsyncMock(return_value=["\u200bMoonDeckStream", "\u200cMoonDeckStream"])

        resolved = asyncio.run(self.proxy.resolve_host_app("host", "MoonDeckStream"))

        self.assertEqual("MoonDeckStream", resolved)

    def test_start_passes_raw_advertised_name_to_moonlight(self):
        raw_name = "\u200bMoonDeckStream"
        process = SimpleNamespace(pid=123)
        fake_psutil = SimpleNamespace(Process=MagicMock())
        self.proxy.exec_path = "moonlight"
        self.proxy.process = None
        self.proxy._MoonlightProxy__proc = None
        self.proxy.resolve_host_app = AsyncMock(return_value=raw_name)

        with (
            patch.object(utils, "create_subprocess_exec", AsyncMock(return_value=process)) as create_process,
            patch.dict(sys.modules, {"psutil": fake_psutil}),
        ):
            asyncio.run(self.proxy.start("host", "MoonDeckStream"))

        create_process.assert_awaited_once_with("moonlight", "stream", "host", raw_name)


class GetAppsTests(unittest.TestCase):
    def test_failed_list_resets_process_state(self):
        proxy = MoonlightProxy.__new__(MoonlightProxy)
        proxy.exec_path = "moonlight"
        proxy.process = None
        proxy._MoonlightProxy__proc = None
        process = SimpleNamespace(pid=123, returncode=1, communicate=AsyncMock(return_value=(b"", None)))
        fake_psutil = SimpleNamespace(Process=MagicMock())

        with (
            patch.object(utils, "create_subprocess_exec", AsyncMock(return_value=process)) as create_process,
            patch.dict(sys.modules, {"psutil": fake_psutil}),
        ):
            apps = asyncio.run(proxy.get_apps("host"))

        self.assertIsNone(apps)
        self.assertIsNone(proxy.process)
        self.assertIsNone(proxy._MoonlightProxy__proc)
        create_process.assert_awaited_once_with("moonlight", "list", "host", stderr_to_devnull=True)


if __name__ == "__main__":
    unittest.main()
