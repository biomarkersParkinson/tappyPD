import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tappypd import FingerTapping, LegAgility


class ApiTests(unittest.TestCase):
    def test_import_does_not_load_optional_backends(self):
        subprocess.run(
            [
                sys.executable,
                "-c",
                "import sys; from tappypd import FingerTapping, LegAgility; "
                "assert not {'mediapipe', 'tensorflow', 'ultralytics'} & sys.modules.keys()",
            ],
            check=True,
        )

    def test_invalid_options(self):
        for create in (
            lambda: FingerTapping("x", hand="both"),
            lambda: LegAgility("x", leg="both"),
            lambda: LegAgility("x", backend="unknown"),
        ):
            with self.assertRaises(ValueError):
                create()

    def test_missing_video_before_loading_backend(self):
        with patch("tappypd.api.Path.is_file", return_value=True):
            folder = str(Path.cwd())
            for cls in (FingerTapping, LegAgility):
                with (
                    patch("tappypd.api._require") as require,
                    patch("tappypd.api.Path.is_file", return_value=False),
                ):
                    with self.assertRaises(FileNotFoundError):
                        cls(Path(folder) / "missing.mp4").analyze()
                    require.assert_not_called()

    def test_finger_tapping_result_and_configuration(self):
        with patch("tappypd.api.Path.is_file", return_value=True):
            folder = str(Path.cwd())
            video = Path(folder) / "input.mp4"
            result = {"amplitude": 1.25}
            configs = []

            def factory(config):
                configs.append(config)
                return SimpleNamespace(preprocess_and_display_video=lambda: result)

            with (
                patch("tappypd.api._require"),
                patch.dict(
                    sys.modules,
                    {
                        "tappypd._finger_tapping": SimpleNamespace(
                            ft_video_analysis=factory
                        )
                    },
                ),
            ):
                actual = FingerTapping(video, hand="left", output_dir=folder).analyze()
            self.assertIs(actual, result)
            self.assertEqual(configs[0]["hand2track"], "Left")
            self.assertFalse(configs[0]["show_video"])
            self.assertEqual(configs[0]["save_path"], str(Path(folder).resolve()))

    def test_leg_backend_model_overrides(self):
        with patch("tappypd.api.Path.is_file", return_value=True):
            folder = str(Path.cwd())
            video = Path(folder) / "input.mp4"
            for backend in ("yolo", "metrabs"):
                configs = []

                def factory(config):
                    configs.append(config)
                    return SimpleNamespace(
                        preprocess_and_display_video=lambda: {"speed": 2.0}
                    )

                module = SimpleNamespace(
                    la_video_analysis=factory,
                    resolve_yolo_model=lambda: self.fail("unexpected download"),
                    resolve_metrabs_model=lambda: self.fail("unexpected download"),
                )
                with (
                    patch("tappypd.api._require"),
                    patch.dict(sys.modules, {"tappypd._leg_agility": module}),
                ):
                    result = LegAgility(
                        video,
                        backend=backend,
                        **{backend + "_model_path": "local-model"},
                    ).analyze()
                self.assertEqual(result, {"speed": 2.0})
                self.assertEqual(configs[0][backend + "_model_path"], "local-model")


if __name__ == "__main__":
    unittest.main()
