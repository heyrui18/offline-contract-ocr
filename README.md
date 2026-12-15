# Offline Contract OCR

**Turn scanned, image-only contract PDFs into searchable Word documents, entirely on your own laptop, with no internet and no cloud service involved.**

Built for a payments business-development team that handles signed partner agreements (NDAs, service agreements, merchant agreements) which exist only as scans.

---

## At a glance

```mermaid
flowchart LR
    A["1. Add scans<br/>Put scanned PDFs in the<br/><b>input</b> folder"] --> B["2. Double-click<br/><b>Run_ContractOCR.bat</b>"]
    B --> C["3. Offline OCR<br/>AI model reads each page<br/>on the laptop"]
    C --> D["4. Word output<br/>Searchable .docx in the<br/><b>output</b> folder"]
    D --> E["5. Proofread<br/>Check handwritten names,<br/>emails and signatures"]
```

Steps 3 and 4 happen automatically. The person running it only adds files, double-clicks and proofreads.

---

## A. Project overview

**What is it?** A small, self-contained tool for Windows that reads scanned contracts and produces Word documents you can search, copy from and edit. It uses an open-source AI document-reading model (MinerU) that runs on the laptop itself.

**What problem does it solve?** Signed contracts usually come back as scans. A scanned PDF is just a picture of text: you cannot search it for a party name, a fee or a termination clause, and you cannot copy a clause into a negotiation document. Online OCR services exist, but uploading confidential agreements to a third-party server is not acceptable for this kind of material.

**Why was it built?** To make the team's contract archive searchable and reusable **without any contract ever leaving the laptop**.

### Before vs. after

| | Before | After |
|---|---|---|
| Finding a clause in a signed contract | Open each scan and read it page by page | Ctrl+F (or desktop/SharePoint search) on the Word file |
| Reusing contract wording | Retype it by hand from the scan | Copy and paste from the Word file |
| Making scans text-searchable | Upload to an online OCR service, or not at all | Done on the laptop; nothing is uploaded |
| Running the process | n/a | One double-click per batch; finished files are skipped next time |
| Structure of the text | n/a | Headings, clause numbering, reading order and tables are kept |

---

## B. Key features

| Feature | What it does | How it works (high level) | Why it matters |
|---|---|---|---|
| **Fully offline processing** | Reads contracts with no internet connection | The AI model is downloaded once, then locked to "local only" mode every run. Usage statistics (telemetry) are switched off. | Confidential agreements never reach a cloud service. In testing, offline mode made **zero** network connections. |
| **Structure-aware reading** | Keeps headings, clause numbers, reading order and tables | The model first works out the page layout (titles, paragraphs, tables), then reads the text in each region | The Word file reads like the contract, not like a jumble of lines |
| **Word (.docx) output** | Produces an editable, searchable Word file per contract | A converter script uses the model's own built-in Word renderer | Works with the tools the team already uses |
| **Table clean-up** | Restores line breaks in table cells such as contact and signature blocks | Where the reader runs labels together (e.g. `NgEmail:`), a line break is added before known labels such as *Name, Email, Address*. Words are never changed. | Contact and notice tables come out readable |
| **One-click batch runner** | Processes every new PDF in the input folder | A Windows `.bat` file sets the offline settings, runs the reader, converts to Word and prints a summary | No command line needed for day-to-day use |
| **Safe reruns** | Skips contracts that were already processed | Checks for existing results before doing any work | Saves time, and Word files you have edited are not overwritten |
| **Temp clean-up** | Removes temporary copies of contracts left behind by an interrupted run | Clears the model's temporary folders after each batch | Fewer stray copies of confidential files on disk |

---

## C. Development journey (summary)

1. **Problem identified:** scanned contracts were unsearchable, and cloud OCR was not acceptable for confidential agreements.
2. **Model research:** compared document-reading models on Hugging Face (MinerU, PaddleOCR-VL, GLM-OCR, Chandra OCR, dots.mocr, Granite-Docling) for accuracy and layout preservation, then re-ranked them against strict requirements: fully offline, runs on Windows, no automatic updates, licence suitable for business use.
3. **Model chosen:** **MinerU2.5-Pro**. It is near the top for layout preservation, has a documented "local only" mode, supports Windows and is Apache-2.0 licensed.
4. **Security vetting (sandbox):** scanned all 131 installed packages for known vulnerabilities (none found); read the code and found telemetry on by default in one of its commands, then switched it off; traced every network connection (0 in offline mode, versus automatic model downloads in default mode); traced every file written.
5. **Windows install:** installed on a work laptop in a private, self-contained Python environment, and downloaded the models once.
6. **Word output added:** the model's command-line tool only saves Markdown/JSON, so a converter was written to produce `.docx` using the model's own renderer.
7. **Tested on real signed agreements:** found that table cells lost their line breaks and that handwriting was misread. The table issue was traced to the reading model and fixed in the converter; handwriting became a mandatory proofreading step.
8. **Packaged:** wrapped everything into a one-click `.bat` runner with skip-if-done and temp clean-up.

Full detail: [docs/DEVELOPMENT_JOURNEY.md](docs/DEVELOPMENT_JOURNEY.md)

---

## D. Benefits and practical applications

- **Confidentiality by design:** the core benefit. Contracts are processed where they already live.
- **Less manual work:** no retyping clauses, no page-by-page reading to find a term.
- **Consistency:** every contract goes through the same settings and the same clean-up rules.
- **Reusable text:** the Word output can feed contract comparison, clause libraries or AI-assisted contract review that runs locally.
- **No licence cost:** the model is free and open source; there are no per-page fees.

*No time savings have been formally measured yet; see the roadmap for how to measure them.*

### Example use cases

1. **"What notice period did we agree with Partner X?"** Drop the signed agreement into `input`, run the tool, open the Word file and search for "terminat".
2. **Digitising an archive:** put a folder of older scanned agreements into `input` and run once. Next time, only new files are processed.
3. **Preparing for a renegotiation:** convert the current signed contract to Word, then copy the fee and liability clauses into the redline or negotiation notes instead of retyping them.

---

## E. How to use it

**Day to day (after setup):**

1. Copy scanned PDFs into the `input` folder.
2. Double-click `Run_ContractOCR.bat`.
3. Wait for **"All done"**, then press any key.
4. Open the Word files in the `output` folder.
5. Proofread handwritten parts (names, emails, signatures) against the scan.

To redo a contract, delete its `.zip` and `.docx` from `output` and run again.

**One-time setup** (Windows 10/11, done once per laptop): see [docs/SETUP.md](docs/SETUP.md).

---

## F. Technology and AI capabilities

| Component | What it contributes |
|---|---|
| **MinerU 4.2.3** (OpenDataLab) | The document-reading engine. It finds the page layout, then reads text, tables and reading order. |
| **MinerU2.5-Pro** model (1.2B parameters, GGUF format) | The AI vision-language model that does the reading, compressed to run on an ordinary laptop |
| **Small layout models** (ONNX) | Detect page regions (titles, paragraphs, tables) before reading |
| `to_docx.py` | Converts results to Word and applies the table line-break clean-up |
| `Run_ContractOCR.bat` | One-click runner: offline settings, batch processing, skip-if-done, clean-up |
| `show_table.py` | Diagnostic helper: prints a table's raw text, used to trace formatting problems |
| **Claude** (AI assistant) | Used during development for model research, security review, writing the scripts and troubleshooting. It is not part of the running tool. |

---

## G. Limitations and current scope

- **Handwriting is often misread.** Handwritten names, emails and initials must be checked by a person.
- **Structure, not appearance.** Headings, clauses and tables are kept, but fonts, exact indents and spacing are not copied from the original.
- **Speed.** Without a graphics card (GPU) it can take minutes per page, especially at the higher-quality "advanced" setting.
- **Windows only** as packaged (the `.bat` runner).
- **Not independently audited.** The security checks above were done in a test environment. Network and file-write checks on the actual work laptop by an IT security team are recommended before routine use with live contracts.
- **Manual updates.** The tool does not update itself, by design. Any update should be re-tested before use.

---

## H. Future improvements

Highest-value next steps (full roadmap with difficulty and priority: [docs/FUTURE_ROADMAP.md](docs/FUTURE_ROADMAP.md)):

| Improvement | Difficulty | When |
|---|---|---|
| Flag handwritten or low-confidence text for review, instead of relying on a full proofread | Medium | Short term |
| Keep clause indents and spacing in the Word file | Medium | Short term |
| Correction log and regression tests, so the tool learns from every fix (self-improvement loop) | Medium | Short term to medium term |
| Payments-contract specialisation: tag fees, settlement terms, termination, liability and exclusivity clauses automatically | Medium to difficult | Medium term |
| Trial a stronger handwriting model for signature pages | Medium | Medium term |

---

## Repository contents

```
offline-contract-ocr/
├── README.md                  ← you are here
├── tool/
│   ├── Run_ContractOCR.bat    ← one-click runner
│   ├── to_docx.py             ← Word converter + table clean-up
│   └── show_table.py          ← diagnostic helper
└── docs/
    ├── SETUP.md               ← one-time Windows setup
    ├── DEVELOPMENT_JOURNEY.md ← how it was built, step by step
    └── FUTURE_ROADMAP.md      ← improvements and self-improvement plan
```

No contracts, outputs, models or credentials are stored in this repository.
