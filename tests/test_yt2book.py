"""Unit tests for youtube-to-book."""

from pathlib import Path

import pytest

from yt2book.formatter import build_book
from yt2book.pdf_builder import render_book_pdf
from yt2book.transcript import TranscriptSegment, extract_video_id


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ],
)
def test_extract_video_id(url: str, expected: str) -> None:
    assert extract_video_id(url) == expected


def test_build_book_and_render_pdf(tmp_path: Path) -> None:
    segments = [
        TranscriptSegment(text="Welcome to this talk on Kubernetes.", start=0.0, duration=4.0),
        TranscriptSegment(text="First we cover pods and deployments.", start=5.0, duration=4.0),
        TranscriptSegment(text="Next we look at autoscaling and HPA.", start=200.0, duration=5.0),
        TranscriptSegment(text="Always set resource requests and limits.", start=206.0, duration=4.0),
    ]
    book = build_book(
        segments=segments,
        video_id="dQw4w9WgXcQ",
        source_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        title="Kubernetes Talk",
        chapter_seconds=180,
    )
    assert len(book.chapters) == 2
    assert book.chapters[0].start_timestamp == "00:00"
    assert book.chapters[1].start_timestamp == "03:20"

    pdf_path = render_book_pdf(book, tmp_path / "out.pdf")
    assert pdf_path.exists()
    assert pdf_path.read_bytes().startswith(b"%PDF")
