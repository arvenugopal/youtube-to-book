"""Structure raw YouTube transcripts into book chapters and key takeaways."""

import re
from dataclasses import dataclass
from pathlib import Path

from yt2book.rewriter import polish_chapter_prose
from yt2book.transcript import TranscriptSegment


@dataclass
class Chapter:
    """A single book chapter."""

    number: int
    title: str
    start_timestamp: str
    start_seconds: float
    paragraphs: list[str]
    takeaway: str
    image_path: Path | None = None


@dataclass
class Book:
    """Structured book representation."""

    title: str
    source_url: str
    video_id: str
    chapters: list[Chapter]


def _format_ts(seconds: float) -> str:
    total = max(0, int(seconds))
    hrs, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    if hrs:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def _clean_text(text: str) -> str:
    text = re.sub(r"\[[^\]]+\]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_book(
    segments: list[TranscriptSegment],
    video_id: str,
    source_url: str,
    title: str | None = None,
    chapter_seconds: int = 180,
) -> Book:
    """Group transcript segments into readable chapters."""
    if not segments:
        raise ValueError("Transcript is empty; cannot build a book.")

    book_title = title or f"YouTube Study Guide ({video_id})"
    buckets: list[list[TranscriptSegment]] = []
    current: list[TranscriptSegment] = []
    bucket_start = segments[0].start

    for seg in segments:
        if current and (seg.start - bucket_start) >= chapter_seconds:
            buckets.append(current)
            current = []
            bucket_start = seg.start
        current.append(seg)
    if current:
        buckets.append(current)

    chapters: list[Chapter] = []
    for idx, group in enumerate(buckets, start=1):
        cleaned = [_clean_text(s.text) for s in group]
        cleaned = [c for c in cleaned if c]
        raw_block = " ".join(cleaned)
        chapter_title, paragraphs = polish_chapter_prose(raw_block)
        takeaway = paragraphs[-1][:220] if paragraphs else ""
        chapters.append(
            Chapter(
                number=idx,
                title=chapter_title or f"Chapter {idx}",
                start_timestamp=_format_ts(group[0].start),
                start_seconds=group[0].start,
                paragraphs=paragraphs,
                takeaway=takeaway,
            )
        )

    return Book(title=book_title, source_url=source_url, video_id=video_id, chapters=chapters)
