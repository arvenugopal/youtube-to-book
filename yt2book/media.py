"""Extract keyframe images from a YouTube video for each chapter."""

import shutil
import subprocess
from pathlib import Path


def extract_chapter_frames(
    url: str,
    timestamps_sec: list[float],
    output_dir: str | Path,
) -> list[Path | None]:
    """Download video with yt-dlp and extract one JPEG frame per chapter timestamp."""
    if not shutil.which("yt-dlp") or not shutil.which("ffmpeg"):
        return [None] * len(timestamps_sec)

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    video_path = out_dir / "source_video.mp4"

    dl = subprocess.run(
        ["yt-dlp", "-f", "mp4[height<=720]/best[height<=720]", "-o", str(video_path), url],
        capture_output=True,
        text=True,
        check=False,
    )
    if dl.returncode != 0 or not video_path.exists():
        return [None] * len(timestamps_sec)

    frames: list[Path | None] = []
    for idx, ts in enumerate(timestamps_sec, start=1):
        frame_path = out_dir / f"chapter_{idx}.jpg"
        res = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                str(max(0, int(ts) + 2)),
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-q:v",
                "3",
                str(frame_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        frames.append(frame_path if res.returncode == 0 and frame_path.exists() else None)
    return frames
