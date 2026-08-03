# EspremeRB — Document-to-Markdown Converter

## What it is

Desktop app (Windows, standalone `.exe`) that converts documents — PDF, Word,
PowerPoint, Excel, HTML, images, audio, ZIP — into clean `.md` files.
Drag-and-drop GUI, no terminal required. Codename "EspremeRB" ("squeeze RB"),
retro hardware-press aesthetic (LCD-style drop zone, physical press button
with depress animation).

## What it's for

Feeding documents to LLMs (Claude Code, ChatGPT, etc.) burns way more tokens
as raw PDF/DOCX/PPTX than as plain Markdown — formatting, embedded XML, binary
noise all cost tokens with no signal. This tool pre-converts source docs into
`.md` once, so every subsequent LLM read of that document is cheap. Built as
a personal productivity tool, packaged so non-technical use (drag file → get
`.md`) needs zero Python knowledge.

## How it works

1. User drops file(s) onto the LCD zone or picks via file dialog.
2. Conversion runs on a background thread (`threading` + `queue.Queue`) so
   the GUI stays responsive — no frozen window during long PDF/OCR jobs.
3. Each file goes through Microsoft's `markitdown` library, which normalizes
   format-specific parsing (PDF text extraction, DOCX/PPTX/XLSX structure,
   HTML→text, image OCR via vision model when available, audio transcription
   via ffmpeg) into one Markdown output.
4. Progress bar + live log update per file as results stream back through
   the queue; a completion popup opens the output folder.
5. Output folder and file history persist to `%APPDATA%/EspremeRB/config.json`.

## Tech stack / skills demonstrated

- **Python** — core app logic, worker threads, queue-based producer/consumer
  pattern for thread-safe UI updates.
- **CustomTkinter** — modern themed GUI on top of Tkinter; custom dark
  palette, custom fonts, hand-built "physical button" press/release feedback.
- **tkinterdnd2** — native OS drag-and-drop file support.
- **MarkItDown** (Microsoft) — the actual document-conversion engine;
  integrated as a library dependency, not just CLI-wrapped.
- **PyInstaller** — packaged as a single-file Windows `.exe` (`--onefile
  --windowed`), including custom icon and bundling non-Python data
  dependencies (customtkinter assets, tkinterdnd2 binaries, `magika` data
  files for file-type sniffing).
- **UI/UX design** — original visual identity (not a default Tkinter/CTk
  look): retro-hardware metaphor, LED status indicator, LCD-style display,
  color palette tuned for a "device faceplate" feel.
- **Config persistence** — JSON config in the OS-standard `%APPDATA%` path,
  following Windows app conventions.
- **Threading/concurrency** — non-blocking I/O-bound batch processing with
  live progress reporting back to the main GUI thread.

## Why it matters for a portfolio

Shows ability to take a raw library (`markitdown`) and turn it into a
polished, distributable, non-technical-user-friendly product: UI design,
concurrency correctness (no GUI freezes/races), packaging/distribution
(single `.exe`, no Python install needed), and solving a real workflow
problem (LLM token cost) rather than a toy exercise.
