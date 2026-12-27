"""Extract video ID and transcript from YouTube URLs."""

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi


@dataclass
class TranscriptSegment:
    """Single timed caption segment."""

    text: str
    start: float
    duration: float


def extract_video_id(url: str) -> str:
    """Extract the 11-character YouTube video ID from standard, short, or shorts URLs."""
    url = url.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url

    parsed = urlparse(url)
    host = parsed.netloc.lower().removeprefix("www.")
    if host == "youtu.be":
        vid = parsed.path.lstrip("/").split("/")[0]
        if vid:
            return vid
    if host in {"youtube.com", "m.youtube.com", "music.youtube.com"}:
        if parsed.path == "/watch":
            qs = parse_qs(parsed.query)
            if qs.get("v"):
                return qs["v"][0]
        for prefix in ("/shorts/", "/embed/", "/live/"):
            if parsed.path.startswith(prefix):
                vid = parsed.path[len(prefix) :].split("/")[0]
                if vid:
                    return vid

    raise ValueError(f"Could not extract YouTube video ID from: {url}")


def fetch_transcript(video_id: str, languages: tuple[str, ...] = ("en", "en-US", "en-GB")) -> list[TranscriptSegment]:
    """Fetch transcript segments for a YouTube video ID."""
    api = YouTubeTranscriptApi()
    fetched = api.fetch(video_id, languages=list(languages))
    return [
        TranscriptSegment(text=item.text, start=float(item.start), duration=float(item.duration))
        for item in fetched
    ]
