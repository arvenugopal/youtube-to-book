"""CLI entrypoint for converting a YouTube URL into a Book PDF."""

import argparse
import tempfile
from pathlib import Path

from yt2book.formatter import build_book
from yt2book.media import extract_chapter_frames
from yt2book.pdf_builder import render_book_pdf
from yt2book.transcript import extract_video_id, fetch_transcript


def convert_youtube_to_book(
    url: str,
    output: str | None = None,
    title: str | None = None,
    chapter_seconds: int = 180,
) -> Path:
    """Fetch transcript, structure into chapters, and render Book PDF."""
    video_id = extract_video_id(url)
    segments = fetch_transcript(video_id)
    book = build_book(
        segments=segments,
        video_id=video_id,
        source_url=url,
        title=title,
        chapter_seconds=chapter_seconds,
    )
    out_path = output or f"{video_id}_book.pdf"
    with tempfile.TemporaryDirectory(prefix="yt2book_frames_") as tmp_dir:
        frames = extract_chapter_frames(
            url=url,
            timestamps_sec=[ch.start_seconds for ch in book.chapters],
            output_dir=tmp_dir,
        )
        for ch, frame in zip(book.chapters, frames, strict=False):
            ch.image_path = frame
        return render_book_pdf(book, out_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert a YouTube video into a Book PDF.")
    parser.add_argument("url", nargs="?", help="YouTube video URL or 11-char video ID")
    parser.add_argument("-o", "--output", help="Output PDF path (default: <video_id>_book.pdf)")
    parser.add_argument("-t", "--title", help="Custom book title")
    parser.add_argument(
        "--chapter-seconds",
        type=int,
        default=180,
        help="Target seconds per chapter (default: 180)",
    )
    args = parser.parse_args(argv)

    url = args.url or input("Paste YouTube URL: ").strip()
    out = convert_youtube_to_book(
        url=url,
        output=args.output,
        title=args.title,
        chapter_seconds=args.chapter_seconds,
    )
    print(f"Book PDF created: {out}")
    return 0
