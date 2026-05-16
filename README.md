# OCR PDF to Text Skill

A small Codex skill for converting scanned or image-like PDFs into searchable OCR PDFs and plain-text `.txt` files.

It is useful for scanned handouts, textbook excerpts, local question banks, and other PDFs where direct text extraction is missing or unreliable.

## What It Does

- Converts one PDF or a folder of PDFs into searchable OCR PDFs.
- Exports layout-preserving `.txt` files with `pdftotext`.
- Keeps original PDFs unchanged.
- Creates an `ocr_report.md` quality report.
- Warns about common OCR issues such as very short text output, poor Chinese recognition, and oversized OCR PDFs.

## Requirements

Install these tools before using the skill:

```bash
brew install tesseract tesseract-lang ocrmypdf poppler
```

Check that they are available:

```bash
ocrmypdf --version
tesseract --version
pdftotext -v
```

## Install As A Codex Skill

Copy the `ocr-pdf-to-text` folder into your Codex skills folder:

```bash
mkdir -p ~/.codex/skills
cp -R ocr-pdf-to-text ~/.codex/skills/
```

Then restart Codex or reload the skills list.

## Use The Script Directly

Single PDF:

```bash
python3 ocr-pdf-to-text/scripts/ocr_pdf_to_text.py \
  --input "/path/to/input.pdf" \
  --output "/path/to/output-folder"
```

Folder of PDFs:

```bash
python3 ocr-pdf-to-text/scripts/ocr_pdf_to_text.py \
  --input "/path/to/pdf-folder" \
  --output "/path/to/output-folder"
```

Force OCR for PDFs that already contain text:

```bash
python3 ocr-pdf-to-text/scripts/ocr_pdf_to_text.py \
  --input "/path/to/input.pdf" \
  --output "/path/to/output-folder" \
  --force-ocr
```

Skip OCR and only extract text from already-searchable PDFs:

```bash
python3 ocr-pdf-to-text/scripts/ocr_pdf_to_text.py \
  --input "/path/to/input.pdf" \
  --output "/path/to/output-folder" \
  --skip-ocr
```

## Output

For `example.pdf`, the output folder will contain:

- `example_ocr.pdf`
- `example.txt`
- `ocr_report.md`

## Notes

- Default OCR language is `chi_sim+eng`, suitable for Simplified Chinese plus English.
- OCR output can still contain recognition errors. Always check the original PDF before using extracted text as authoritative material.
- Do not publish copyrighted PDFs or OCR text unless you have the right to share them.

