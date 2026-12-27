# `youtube-to-book`

## Description

`youtube-to-book` is a simple utility that turns any YouTube video into a formatted **Book PDF**. Paste a YouTube link in your terminal or browser, and it fetches the video's transcript, organizes it into timestamped chapters with key takeaways, and exports a clean PDF with a cover page, table of contents, and page numbers.

## Objective

Convert long YouTube talks, tutorials, and lectures into readable, offline **Book PDFs** in seconds—with zero API keys required.

---

## What You Get in the PDF

- **Cover Page:** Book title, source YouTube URL, and chapter count
- **Table of Contents:** Numbered chapters with start timestamps (`MM:SS` or `HH:MM:SS`)
- **Chapters:** Clean, grouped paragraphs from the transcript
- **Key Takeaways:** Highlighted summary box at the end of each chapter
- **Page Numbers:** Footer numbering on every page

---

## Setup (One-Time)

```bash
cd /Users/venugopalar/.gemini/antigravity/scratch/youtube-to-book
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

---

## How to Use

### Option 1: Browser UI (Paste & Download)

1. Start the local web server:
   ```bash
   .venv/bin/uvicorn yt2book.web:app --reload --port 8080
   ```
2. Open `http://localhost:8080` in your browser.
3. Paste any YouTube URL, optionally enter a custom **Book Title**, and click **Generate Book PDF**.
4. Your browser will download `youtube_book.pdf`.

### Option 2: Terminal (CLI)

**Interactive (prompts you to paste the URL):**
```bash
.venv/bin/python -m yt2book
```

**Direct command:**
```bash
.venv/bin/python -m yt2book "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -o my_book.pdf -t "My Study Guide"
```

**CLI Flags:**
- `-o`, `--output`: Output PDF file path (default: `<video_id>_book.pdf`)
- `-t`, `--title`: Custom book title on the cover page
- `--chapter-seconds`: Target duration per chapter in seconds (default: `180`)

---

## Supported YouTube Links

- Standard watch URLs: `https://www.youtube.com/watch?v=VIDEO_ID`
- Short links: `https://youtu.be/VIDEO_ID`
- Shorts / Live / Embed URLs: `https://www.youtube.com/shorts/VIDEO_ID`
- Raw 11-character video ID: `VIDEO_ID`

---

## Troubleshooting

- **"Transcript is empty" or fetch error:** The video may not have captions/subtitles enabled, or may be private/age-restricted.

---

## Run Tests & Linter

```bash
.venv/bin/python -m pytest -v
.venv/bin/ruff check .
```

Licensed under Apache-2.0.
