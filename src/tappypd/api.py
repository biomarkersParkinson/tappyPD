"""Public video-analysis interfaces. Optional backends load on analysis."""

import importlib
import os
from pathlib import Path


def _side(value, name):
    if not isinstance(value, str) or value.lower() not in ("left", "right"):
        raise ValueError(f"{name} must be 'Left' or 'Right'.")
    return value.capitalize()


def _video(path):
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Video not found: {path}")
    return path


def _require(module, extra):
    try:
        importlib.import_module(module)
    except ModuleNotFoundError as exc:
        raise ImportError(
            f"Cannot load {module} (missing {exc.name}). "
            f'Install the required extra: pip install "tappyPD[{extra}]"'
        ) from exc


class FingerTapping:
    """Analyze finger tapping and return a dictionary of motor features.

    Outputs are saved to output_dir, or results/finger_tapping/<video stem>.
    Install tappyPD[ft] to use this analyzer.
    """

    def __init__(self, video_path, hand="Right", *, output_dir=None, show_video=False):
        self.video_path = Path(video_path).expanduser()
        self.hand = _side(hand, "hand")
        self.output_dir = (
            Path(output_dir).expanduser()
            if output_dir is not None
            else (Path("results") / "finger_tapping" / self.video_path.stem)
        )
        self.show_video = show_video

    def analyze(self):
        """Process the video, save CSV/overlay outputs, and return feature values."""
        video = _video(self.video_path)
        _require("mediapipe", "ft")
        from ._finger_tapping import ft_video_analysis

        return ft_video_analysis(
            {
                "video_path": str(video),
                "hand2track": self.hand,
                "save_path": str(self.output_dir.resolve()),
                "show_video": self.show_video,
            }
        ).preprocess_and_display_video()


class LegAgility:
    """Analyze leg agility with YOLO or MeTRAbs and return motor features.

    Outputs default to results/leg_agility/<backend>/<video stem>.
    Install tappyPD[yolo] or tappyPD[metrabs] for the selected backend.
    """

    def __init__(
        self,
        video_path,
        leg="Right",
        backend="yolo",
        *,
        output_dir=None,
        show_video=False,
        yolo_model_path=None,
        metrabs_model_path=None,
        metrabs_skeleton="coco_19",
        metrabs_default_fov_degrees=55,
    ):
        self.video_path = Path(video_path).expanduser()
        self.leg = _side(leg, "leg")
        if not isinstance(backend, str) or backend.lower() not in ("yolo", "metrabs"):
            raise ValueError("backend must be 'yolo' or 'metrabs'.")
        self.backend = backend.lower()
        self.output_dir = (
            Path(output_dir).expanduser()
            if output_dir is not None
            else (Path("results") / "leg_agility" / self.backend / self.video_path.stem)
        )
        self.show_video = show_video
        self.yolo_model_path = yolo_model_path
        self.metrabs_model_path = metrabs_model_path
        self.metrabs_skeleton = metrabs_skeleton
        self.metrabs_default_fov_degrees = metrabs_default_fov_degrees

    def analyze(self):
        """Process the video, save CSV/overlay outputs, and return feature values."""
        video = _video(self.video_path)
        _require(
            "ultralytics" if self.backend == "yolo" else "tensorflow_hub", self.backend
        )
        from ._leg_agility import (
            la_video_analysis,
            resolve_metrabs_model,
            resolve_yolo_model,
        )

        config = {
            "video_path": str(video),
            "leg2track": self.leg,
            "backend": self.backend,
            "save_path": str(self.output_dir.resolve()),
            "show_video": self.show_video,
            "fallback_fps": 30.0,
        }
        if self.backend == "yolo":
            config["yolo_model_path"] = str(
                self.yolo_model_path or resolve_yolo_model()
            )
        else:
            config.update(
                {
                    "metrabs_model_path": str(
                        self.metrabs_model_path
                        or os.environ.get("METRABS_MODEL_PATH")
                        or resolve_metrabs_model()
                    ),
                    "metrabs_skeleton": self.metrabs_skeleton,
                    "metrabs_default_fov_degrees": self.metrabs_default_fov_degrees,
                }
            )
        return la_video_analysis(config).preprocess_and_display_video()
