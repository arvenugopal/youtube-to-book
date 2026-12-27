"""Simple browser UI to paste a YouTube URL and download a Book PDF."""

import tempfile
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

from yt2book.cli import convert_youtube_to_book

app = FastAPI(title="YouTube to Book PDF")

_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>YouTube to Book PDF</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 640px; margin: 60px auto; padding: 0 16px; color: #0f172a; }
    h1 { margin-bottom: 8px; }
    p { color: #475569; }
    input[type=text] { width: 100%; padding: 12px; margin: 8px 0 16px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 15px; box-sizing: border-box; }
    button { background: #2563eb; color: #fff; border: 0; padding: 12px 20px; border-radius: 8px; font-size: 15px; cursor: pointer; }
    button:hover { background: #1d4ed8; }
  </style>
</head>
<body>
  <h1>YouTube to Book PDF</h1>
  <p>Paste a YouTube video link below to generate a formatted Book PDF with chapters and a table of contents.</p>
  <form method="post" action="/convert">
    <label for="url">YouTube URL</label>
    <input id="url" name="url" type="text" placeholder="https://www.youtube.com/watch?v=..." required />
    <label for="title">Book Title (optional)</label>
    <input id="title" name="title" type="text" placeholder="My Study Guide" />
    <button type="submit">Generate Book PDF</button>
  </form>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return _HTML


@app.post("/convert")
def convert(url: str = Form(...), title: str = Form("")) -> FileResponse:
    tmp_dir = Path(tempfile.mkdtemp(prefix="yt2book_"))
    out_file = tmp_dir / "youtube_book.pdf"
    try:
        pdf_path = convert_youtube_to_book(url=url, output=str(out_file), title=title.strip() or None)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return FileResponse(path=pdf_path, media_type="application/pdf", filename="youtube_book.pdf")
