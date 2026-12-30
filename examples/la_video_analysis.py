"""Run the installed leg-agility API on a video."""

import argparse
from pathlib import Path

from tappypd import LegAgility

DEFAULT_RESULTS_DIR = Path(__file__).resolve().parent / "results"
DEFAULT_METRABS_SKELETON = "coco_19"
DEFAULT_METRABS_DEFAULT_FOV_DEGREES = 55

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Leg Agility Video Analysis")
    parser.add_argument(
        "--video_path",
        type=str,
        required=True,
        help="Path to the input video file",
    )
    parser.add_argument(
        "--leg2track",
        type=str,
        choices=["Left", "Right"],
        required=True,
        help="Leg to track",
    )
    parser.add_argument(
        "--backend",
        choices=["yolo", "metrabs"],
        default="yolo",
        help="Pose-estimation backend. Default: yolo.",
    )
    parser.add_argument(
        "--save_dir",
        default=str(DEFAULT_RESULTS_DIR),
        help=f"Directory for output files. Default: {DEFAULT_RESULTS_DIR}",
    )
    parser.add_argument(
        "--metrabs_model_path",
        default=None,
        help=(
            "Local Metrabs TensorFlow SavedModel directory or TensorFlow Hub URL. "
            "If omitted, uses METRABS_MODEL_PATH, then a local "
            "metrabs_eff2l_y4_384px_800k_28ds folder, then https://bit.ly/metrabs_l."
        ),
    )
    parser.add_argument(
        "--metrabs_skeleton",
        default=DEFAULT_METRABS_SKELETON,
        help=f"Metrabs skeleton name. Default: {DEFAULT_METRABS_SKELETON}.",
    )
    parser.add_argument(
        "--metrabs_default_fov_degrees",
        type=float,
        default=DEFAULT_METRABS_DEFAULT_FOV_DEGREES,
        help=f"Metrabs default camera FOV. Default: {DEFAULT_METRABS_DEFAULT_FOV_DEGREES}.",
    )
    args = parser.parse_args()

    results = LegAgility(
        video_path=args.video_path,
        leg=args.leg2track,
        backend=args.backend,
        output_dir=args.save_dir,
        show_video=True,
        metrabs_model_path=args.metrabs_model_path,
        metrabs_skeleton=args.metrabs_skeleton,
        metrabs_default_fov_degrees=args.metrabs_default_fov_degrees,
    ).analyze()
    print(results)
