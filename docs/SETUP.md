# One-time setup (Windows 10/11)

This is done once per laptop. After that, day-to-day use is a double-click (see the [README](../README.md#e-how-to-use-it)).

> **Before you start:** get approval from your IT or security team to install Python and open-source AI models on a machine that handles confidential documents.

## 1. Create the working folder

Make a folder **outside OneDrive** (or any other cloud-synced folder), so contracts and results are not uploaded:

```
ContractOCR\
  ├─ input\     ← scanned PDFs go here
  └─ output\    ← Word files come out here
```

Put `Run_ContractOCR.bat`, `to_docx.py` and `show_table.py` from this repository's `tool` folder into `ContractOCR`.

> Tip: in PowerShell, `[Environment]::GetFolderPath("Desktop")` shows whether your Desktop is synced. If the path contains `OneDrive`, use a folder such as `C:\ContractOCR` instead.

## 2. Install Python and MinerU (internet needed)

You need Python on the machine (any recent version; the `py` launcher is enough). In PowerShell, inside the `ContractOCR` folder:

```powershell
py -m pip install uv
py -m uv venv --python 3.12 .venv
py -3 -m uv pip install --python .venv\Scripts\python.exe "mineru==4.2.3"
```

This creates a private Python 3.12 environment in `.venv` (it does not change your main Python) and installs MinerU **pinned to the tested version**.

> If `py -3` points to the new environment, call your main Python by version instead, e.g. `py -3.14 -m uv ...`.

## 3. Download the AI models once (internet needed)

```powershell
.venv\Scripts\Activate.ps1
mineru-kit models download --tier standard --source huggingface
mineru-kit models verify --tier standard
```

`--source huggingface` stops MinerU from picking a download mirror on its own. Both models should report `ok`.

## 4. Done

From now on, double-click `Run_ContractOCR.bat`. It switches on these offline and privacy settings every time:

| Setting | Effect |
|---|---|
| `MINERU_MODEL_SOURCE=local` | Use only the downloaded models; never download |
| `HF_HUB_OFFLINE=1` | Hugging Face libraries stay offline |
| `HF_HUB_DISABLE_TELEMETRY=1` | No usage data to Hugging Face |
| `MINERU_TELEMETRY_DISABLED=1` | No usage data to MinerU |

## Recommended security checks on the real machine

These were done in a test environment during development. Repeat them on the laptop that will process live contracts, ideally with your security team:

1. **Dependency scan:** run `pip-audit` inside `.venv`.
2. **Network test:** watch a full run with Sysinternals TCPView or Resource Monitor. Expect no outbound connections.
3. **File-write check:** use Sysinternals Process Monitor to confirm writes go only to `output`, `%USERPROFILE%\.mineru` and `%TEMP%`.

## Things to avoid

- Don't use the `mineru` command (it has telemetry on by default); the runner uses `mineru-kit`.
- Don't add `--remote` to any command: that sends files to MinerU's cloud service.
- Don't use MinerU's web interface or HTML output for contracts. Both can contact outside services.
- Don't update MinerU without re-running the checks above.
