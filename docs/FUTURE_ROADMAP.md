# Future roadmap

Recommendations for making the tool more accurate, more specialised and more automated. Nothing on this page is built yet.

**Key**
- **Difficulty:** Easy (hours) · Medium (days) · Difficult (weeks, or new components)
- **Horizon:** Short (next 1–2 months) · Medium (3–6 months) · Long (6+ months)
- **Fits current design?** ✅ builds on the existing scripts · 🔧 needs new components or substantial rework

---

## 1. Self-improvement loop ⭐

The most promising direction: turn a one-off tool into one that **gets better with every contract it processes**, within the payments-contract domain.

```mermaid
flowchart LR
    A[Process contract] --> B[Person proofreads<br/>and fixes the Word file]
    B --> C[Compare fixed file<br/>with original output]
    C --> D[Correction log:<br/>what went wrong, where]
    D --> E[Spot recurring patterns<br/>e.g. glued labels, misread terms]
    E --> F[Propose a new clean-up rule<br/>or setting change]
    F --> G[Test the rule on the<br/>regression set]
    G -->|passes| A
```

| Step | What it involves | Why it is useful | Difficulty | Horizon | Fits current design? |
|---|---|---|---|---|---|
| **1a. Correction log** | After proofreading, a script compares the edited `.docx` with the original output and records every change (page, region type, before → after) in a local file | Turns proofreading effort into data instead of losing it | Easy–Medium | Short | ✅ |
| **1b. Pattern report** | A monthly summary of the most frequent error types (e.g. "email addresses in signature tables", "fee percentages", "clause numbers") | Shows where accuracy is weakest, with evidence | Easy | Short | ✅ |
| **1c. Rule suggestions** | From recurring patterns, propose new safe clean-up rules (like the existing table line-break fix) or a payments glossary correction (e.g. a known term misread the same way) | The table fix already shows this works; this makes it systematic | Medium | Medium | ✅ |
| **1d. Regression test set** | A folder of dummy (non-confidential) contracts with known correct text. Every rule or version change is tested against it and scored | Prevents a fix for one problem from breaking another; gives a measurable accuracy score over time | Medium | Short | ✅ |
| **1e. Run scorecard** | Each batch reports pages processed, time taken and estimated low-confidence regions | Lets you measure time saved and quality, which the README cannot yet claim | Easy | Short | ✅ |

All of this can stay **fully offline**: the log, rules and test set live on the laptop.

---

## 2. Field-specific specialisation (payments contracts)

| Improvement | What it involves | Benefit | Difficulty | Horizon | Fits current design? |
|---|---|---|---|---|---|
| **Payments glossary** | A list of domain terms (MDR, chargeback, settlement, rolling reserve, T+1, PSP, acquirer…) used to catch likely misreads | Fewer errors on the terms that matter most commercially | Easy | Short | ✅ |
| **Clause tagging** | Mark clauses in the Word output by type: fees, settlement, termination, liability, exclusivity, confidentiality, governing law | Jump straight to commercial terms; compare across partners | Medium | Medium | 🔧 (adds a local language-model step) |
| **Key-terms summary sheet** | Extract a one-page table per contract: parties, effective date, term, notice period, fees, settlement timing, governing law | Quick reference for negotiations and renewals | Medium–Difficult | Medium | 🔧 |
| **Hand-off to contract review** | Feed the Word output into an existing AI-assisted contract review workflow, or a local contract search index | Removes the copy-paste step between OCR and review | Medium | Medium | ✅ (output already in Word) |

**Payments, legal and finance teams** benefit most. The same approach could be re-targeted at procurement contracts, HR agreements or invoices by swapping the glossary and clause types.

---

## 3. Accuracy and formatting

| Improvement | What it involves | Benefit | Difficulty | Horizon | Fits current design? |
|---|---|---|---|---|---|
| **Flag handwriting for review** | Highlight regions the model is unsure of (handwriting, stamps) in yellow in the Word file | Proofreading becomes targeted instead of a full read | Medium | Short | ✅ |
| **Keep indents and spacing** | Use each paragraph's position on the page to set Word indentation, alignment and spacing | Output looks closer to the original | Medium | Short | ✅ |
| **Stronger handwriting model** | Trial a handwriting-strong model for signature pages only (check licence terms first) | Fewer misread names and emails | Medium | Medium | 🔧 |
| **Searchable-PDF output** | Keep the original scan and add an invisible text layer | Exact original look *and* searchability | Medium | Medium | 🔧 (extra tool to vet) |

---

## 4. Automation

| Improvement | What it involves | Benefit | Difficulty | Horizon | Fits current design? |
|---|---|---|---|---|---|
| **Scheduled runs** | Windows Task Scheduler runs the batch file nightly | No need to remember to run it | Easy | Short | ✅ |
| **Watched folder** | Automatically process any PDF dropped into `input` | Hands-off processing | Easy–Medium | Short | ✅ |
| **Faster hardware** | Run on a work machine with a GPU, using the faster engine MinerU already supports | Minutes per page become seconds | Easy (if hardware exists) | Medium | ✅ |
| **Team service** | A single locked-down machine on the internal network that teammates send scans to | Shared capability without per-laptop installs | Difficult | Long | 🔧 (needs security review) |

---

## 5. Personalisation

| Improvement | What it involves | Benefit | Difficulty | Horizon | Fits current design? |
|---|---|---|---|---|---|
| **Settings file** | A simple text file for quality tier, output format, label list, folders | Change behaviour without editing scripts | Easy | Short | ✅ |
| **Audience profiles** | Presets, e.g. *Legal* (full text, tracked structure) vs *Commercial* (key-terms summary only) | Output fits the reader | Medium | Medium | 🔧 |
| **Custom clean-up rules** | Users add their own field labels or glossary terms | Adapts to each team's document types | Easy | Short | ✅ |

---

## Suggested order

1. **Short term:** regression test set (1d), run scorecard (1e), correction log (1a), handwriting flags, indents, payments glossary.
2. **Medium term:** rule suggestions (1c), clause tagging, key-terms summary, stronger handwriting model.
3. **Long term:** team service, audience profiles.

The first group builds the measurement and feedback foundation. Without it, later improvements cannot be shown to help.
