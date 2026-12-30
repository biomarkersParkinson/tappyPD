"""Run the installed finger-tapping API on a video."""

import argparse
from pathlib import Path

from tappypd import FingerTapping

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Finger Tapping Video Analysis")
    parser.add_argument("--video_path", required=True)
    parser.add_argument("--hand2track", choices=["Left", "Right"], default="Left")
    parser.add_argument(
        "--save_dir", default=str(Path(__file__).resolve().parent / "results")
    )
    args = parser.parse_args()
    results = FingerTapping(
        video_path=args.video_path,
        hand=args.hand2track,
        output_dir=args.save_dir,
        show_video=True,
    ).analyze()
    print(results)
