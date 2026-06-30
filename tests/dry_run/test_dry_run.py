"""Dry-run checks for the Cyberball experiment code.

These tests avoid real NAO, Pygame display, keyboard, and Advantech USB-4750
hardware by installing lightweight stub modules before importing the project
entry point. They are intended as smoke tests for collaborators who want to
check that the repository can be imported and that helper output code works.
"""

from __future__ import annotations

import importlib
import os
import sys
import tempfile
import types
import unittest
import time as _time
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class _FakeSurface:
    def fill(self, *_args, **_kwargs):
        return None

    def blit(self, *_args, **_kwargs):
        return None


class _FakeClock:
    def tick(self, *_args, **_kwargs):
        return None


def install_hardware_stubs() -> None:
    """Install fake external modules needed for dry-run imports."""

    _time.sleep = lambda *_args, **_kwargs: None

    pygame = types.ModuleType("pygame")
    pygame.FULLSCREEN = 0
    pygame.QUIT = 256
    pygame.error = Exception
    pygame.init = lambda: None
    pygame.quit = lambda: None
    pygame.display = types.SimpleNamespace(
        set_mode=lambda *_args, **_kwargs: _FakeSurface(),
        update=lambda: None,
        quit=lambda: None,
    )
    pygame.time = types.SimpleNamespace(Clock=lambda: _FakeClock())
    pygame.image = types.SimpleNamespace(load=lambda *_args, **_kwargs: object())
    pygame.transform = types.SimpleNamespace(scale=lambda image, _size: image)
    pygame.draw = types.SimpleNamespace(rect=lambda *_args, **_kwargs: None)
    pygame.event = types.SimpleNamespace(get=lambda: [])
    sys.modules["pygame"] = pygame

    keyboard = types.ModuleType("keyboard")
    keyboard.is_pressed = lambda _key: False
    sys.modules["keyboard"] = keyboard

    naoqi = types.ModuleType("naoqi")

    class _FakeALProxy:
        def __init__(self, *_args, **_kwargs):
            pass

        def __getattr__(self, _name):
            return lambda *_args, **_kwargs: None

    naoqi.ALProxy = _FakeALProxy
    sys.modules["naoqi"] = naoqi

    automation = types.ModuleType("Automation")
    bdaq = types.ModuleType("Automation.BDaq")
    instant = types.ModuleType("Automation.BDaq.InstantDiCtrl")
    api = types.ModuleType("Automation.BDaq.BDaqApi")

    class _ErrorCode:
        Success = types.SimpleNamespace(value=0)

    class _InstantDiCtrl:
        def __init__(self, *_args, **_kwargs):
            self.loadProfile = None

        def readAny(self, *_args, **_kwargs):
            return _ErrorCode.Success, [0]

        def dispose(self):
            return None

    bdaq.ErrorCode = _ErrorCode
    instant.InstantDiCtrl = _InstantDiCtrl
    api.AdxEnumToString = lambda *_args, **_kwargs: "Success"
    api.BioFailed = lambda ret: getattr(ret, "value", ret) != 0

    sys.modules["Automation"] = automation
    sys.modules["Automation.BDaq"] = bdaq
    sys.modules["Automation.BDaq.InstantDiCtrl"] = instant
    sys.modules["Automation.BDaq.BDaqApi"] = api


class DryRunTests(unittest.TestCase):
    def test_main_modules_import_with_stubs(self) -> None:
        install_hardware_stubs()
        for module_name in [
            "LetturaPulsanti",
            "movearmsnao_cyberball",
            "files_to_txt",
            "data_csv",
            "cyball_OK",
        ]:
            with self.subTest(module=module_name):
                sys.modules.pop(module_name, None)
                importlib.import_module(module_name)

    def test_game_can_be_created_without_real_hardware(self) -> None:
        install_hardware_stubs()
        sys.modules.pop("cyball_OK", None)
        cyball = importlib.import_module("cyball_OK")

        game = cyball.Game()

        self.assertEqual(game.current_holder, "player1")
        self.assertIn("player2", game.players)
        self.assertEqual(game.response_times, {"to player1": [], "to NAO": []})

    def test_times_to_txt_writes_output_file(self) -> None:
        from files_to_txt import times_to_txt

        with tempfile.TemporaryDirectory() as tmpdir:
            with mock.patch("os.getcwd", return_value=tmpdir):
                # files_to_txt uses a relative path, so change cwd for isolation.
                old_cwd = os.getcwd()
                try:
                    os.chdir(tmpdir)
                    times_to_txt({"to player1": [0.25], "to NAO": [0.5]}, {"player1": 1})
                finally:
                    os.chdir(old_cwd)

            output_files = list((Path(tmpdir) / "output_files").glob("output_*.txt"))
            self.assertEqual(len(output_files), 1)
            contents = output_files[0].read_text(encoding="utf-8")
            self.assertIn("to player1", contents)
            self.assertIn("player1:1", contents)

    def test_data_csv_cleaning_and_conversion(self) -> None:
        import data_csv

        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as handle:
            handle.write("Trial1:['sender','receiver',1.23]; Trial2:INVALID,['x','y','naotime'];")
            path = handle.name

        try:
            cleaned = data_csv.clean_list(path)
            self.assertIn("1:['sender','receiver',1.23]", cleaned)
            converted = data_csv.dict_convert("{1:['sender','receiver',1.23]}")
            self.assertEqual(converted[1], ["sender", "receiver", 1.23])
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
