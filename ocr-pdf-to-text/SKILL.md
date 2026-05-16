---
name: ocr-pdf-to-text
description: Convert scanned, image-like, or poorly searchable PDFs into OCR PDFs and plain-text files. Use when Codex needs to process local PDF question banks, textbooks, scanned handouts, or PDF folders with ocrmypdf/tesseract, then export TXT with pdftotext, batch multiple PDFs, preserve originals, and report OCR quality problems such as garbled Chinese, missing text, oversized output, or files that already contain text.
---

# OCR PDF To Text

## Overview

Use this skill to turn local PDFs into searchable OCR PDFs and `.txt` files, especially for Chinese materials and scanned/image-based PDFs.

Prefer the bundled script `scripts/ocr_pdf_to_text.py` for repeatable work. It handles single files or folders, keeps originals unchanged, creates an output directory, runs OCR when needed, exports `.txt`, and prints a concise quality report.

## Workflow

1. Identify the input PDF or folder and the output folder.
2. Confirm OCR tools are available:
   - `ocrmypdf`
   - `tesseract`
   - `pdftotext`
3. Run the bundled script with Chinese Simplified plus English by default:

```bash
python3 scripts/ocr_pdf_to_text.py \
  --input "/path/to/pdf-or-folder" \
  --output "/path/to/output-folder"
```

4. Read the report:
   - `OK`: text was exported and has reasonable volume.
   - `WARN`: output exists but may need manual inspection.
   - `ERROR`: conversion or text extraction failed.
5. If OCR quality is poor, inspect the generated `.txt` and original PDF page images before using the text as authoritative source material.

## Command Options

Use these options when needed:

```bash
python3 scripts/ocr_pdf_to_text.py \
  --input "/path/to/input" \
  --output "/path/to/output" \
  --lang chi_sim+eng \
  --force-ocr \
  --deskew
```

- `--input`: PDF file or directory containing PDFs.
- `--output`: directory for generated `_ocr.pdf`, `.txt`, and `ocr_report.md`.
- `--lang`: OCR language string. Default is `chi_sim+eng`.
- `--force-ocr`: rasterize and OCR even if the PDF already has text.
- `--skip-ocr`: skip OCR and only run `pdftotext`; useful for already-searchable PDFs.
- `--deskew`: deskew pages during OCR. This can improve scans but may enlarge output files.
- `--jobs`: number of parallel OCR workers passed to `ocrmypdf`.

## Defaults And Naming

- Never overwrite the source PDF.
- For `original.pdf`, generate:
  - `original_ocr.pdf`
  - `original.txt`
- For folders, process PDFs directly inside the folder, not recursively.
- Use `chi_sim+eng` for Chinese and English materials unless the source language clearly differs.

## Quality Checks

After conversion, check:

- TXT file exists and is not near-empty.
- Text is readable, not mostly mojibake or OCR noise.
- Key terms from the expected document appear.
- For question banks, answer markers and option letters may still need manual cleanup.

Treat these as warning signs:

- `lots of diacritics - possibly poor OCR`
- output PDF is many times larger than input
- important terms are repeatedly garbled
- answer letters are merged into symbols or unrelated characters

When warnings occur, tell the user the conversion is usable only as a draft extraction and should be checked against the source PDF before building durable notes or question banks.

## Copyright And Source Care

- Convert only files the user has permission to process.
- Do not publish source PDFs, OCR text, or extracted question banks unless the user has the right to share them.
- For study materials, record source year, source PDF name, and section range in any derived private notes.

