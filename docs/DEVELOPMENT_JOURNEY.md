# Development journey

How the tool went from a problem statement to a one-click workflow. Every step below was actually carried out. Items that were recommended but not yet done are marked as such.

---

## 1. The problem

Signed partner agreements come back as scanned, image-only PDFs. They cannot be searched or copied from. The obvious fix, an online OCR service, means uploading confidential agreements to a third party. The goal was **searchable, structured text, produced entirely on the laptop**.

## 2. Researching OCR models

**First pass: quality.** Document-reading models on Hugging Face were compared on text accuracy, layout preservation (headings, numbering, tables, reading order), robustness to scan quality and searchable output. Older "image-to-text" models such as TrOCR read one line at a time and lose page structure, so the shortlist came from newer document models:

| Model | Strength | Concern for this use |
|---|---|---|
| PaddleOCR-VL-1.6 | Highest layout benchmark score | Known bug: tries to reach model hosts at start-up even when offline |
| **MinerU2.5-Pro** | Near-top layout score; structured output | Fewer downloads than the others |
| GLM-OCR | Very popular; reads stamps and seals | Its toolkit has a cloud mode that sends documents to the vendor |
| Chandra OCR 2 | Best on handwriting and forms | Licence restricts commercial use |
| dots.mocr | Good reading order | Untested on scans |
| Granite-Docling | Clearest privacy design (IBM) | Lower accuracy on difficult scans |

**Second pass: safety.** The shortlist was re-ranked against mandatory requirements: runs fully offline after install, no automatic updates or downloads, works on Windows from a batch file, suitable for confidential documents.

**Decision:** **MinerU2.5-Pro**, run through the MinerU tool. It has a documented "local only" mode that never touches the network, native Windows support, a command-line interface and an Apache-2.0 licence.

## 3. Security vetting (in a test sandbox)

Before installing on a work machine, MinerU 4.2.3 was installed in an isolated Linux sandbox and checked:

| Check | Finding | Action taken |
|---|---|---|
| Known vulnerabilities in all 131 installed packages | None found (PyPI advisory database) | Repeat on Windows recommended |
| Code review for network calls | The `mineru` command sends **usage telemetry by default** to the vendor (no document content, per its own notice). The `mineru-kit` command does not use it. | Use `mineru-kit` only; add `MINERU_TELEMETRY_DISABLED=1` |
| Code review: cloud features | Cloud upload exists but only with an explicit `--remote` flag. An optional AI clean-up feature (off by default) uses an external API. The web interface uses an online document viewer. | Never use `--remote`, the web interface or HTML output |
| Network trace during a parse | **0 connection attempts** with offline settings; 3 attempts with defaults (automatic model download, and it picked a mirror in another region on its own) | Offline settings made mandatory; models downloaded with an explicit source |
| File-write trace | Writes only the output file, its config/model folder, and a temporary copy of the PDF, deleted after success | Runner clears leftover temp folders after each batch |

*Not yet done:* the same network and file-write checks on the actual Windows work laptop, and a full independent code audit.

## 4. Installing on Windows

- Python was installed but not on the system path, so the `py` launcher was used.
- `uv` created a **private Python 3.12 environment** inside the project folder, leaving the main Python untouched.
- MinerU was installed **pinned to 4.2.3** (the vetted version).
- Models were downloaded once: the MinerU2.5-Pro vision-language model (GGUF, runs on CPU) and small ONNX layout models. Both verified.

## 5. Adding Word output

MinerU's command line can only save Markdown, JSON or ZIP. It does include an internal Word renderer, so `to_docx.py` was written to:

- read each ZIP result,
- render it to `.docx` with MinerU's own renderer (offline),
- extract safely (no path tricks), and clean up its temporary files.

Tested: headings become real Word heading styles; no network connections during conversion.

## 6. Testing on real signed agreements

Real signed agreements were processed on the laptop. Two issues surfaced:

**a) Table cells ran together.** A contact table came out as `PartyName: …Email: …Address: …` on one line.
- A diagnostic script (`show_table.py`) and controlled tests showed the Word converter preserves line breaks, so the **reading model** was dropping them.
- Fix: the converter now inserts a line break before known field labels (Name, Email, Address, Tel, Signature…), **only inside tables** and **only where a label is glued to the previous word with no space**. Words are never changed. Confirmed on the real file (6 breaks restored).

**b) Handwriting was misread.** Handwritten names and email addresses came out wrong.
- Mitigation: the higher-quality "advanced" tier is used by default, and **proofreading handwritten fields** is a required step.
- Longer term: see the roadmap.

**c) Formatting expectations.** The Word file keeps structure (headings, clauses, tables) but not the exact look (fonts, indents). This is a property of OCR, documented as a limitation, with an improvement on the roadmap.

## 7. Packaging for everyday use

`Run_ContractOCR.bat` turns the workflow into one double-click:

- sets the four offline/privacy settings on every run,
- processes only PDFs that have not been processed yet,
- removes the partial result if a file fails,
- converts all new results to Word (skipping files already converted, so edits are kept),
- clears leftover temporary contract copies,
- prints a summary of processed, skipped and failed files.

## 8. Where it stands

A working, offline, one-click tool that converts scanned contracts into searchable, structured Word files, with known limits around handwriting, visual formatting and speed. Next steps are in [FUTURE_ROADMAP.md](FUTURE_ROADMAP.md).
