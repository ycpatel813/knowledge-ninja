# Knowledge Ninja: Scanned Invoice to Excel

A CPU-only, local inference demo with two fictional, image-only PDFs. It extracts **only the fields in this demo layout**. It does not upload invoices, require an API key, pay invoices, or approve accounting entries.

[Watch the Knowledge Ninja walkthrough in Hinglish](https://youtu.be/VKHoEwZ1FhY).

## 1. Clone the lab

Install [Git](https://git-scm.com/downloads) and **64-bit Python 3.12**. In PowerShell on Windows, or Terminal on Linux/macOS, run:

```bash
git clone https://github.com/ycpatel813/knowledge-ninja.git
cd knowledge-ninja/scanned-invoice-to-excel
```

Already cloned the repository? Run `git pull --ff-only` in its root and open `scanned-invoice-to-excel`. Start with the included fictional PDFs; no Excel license or API key is needed to run the converter.

## 2. Set up and run: Windows PowerShell

Run each line separately from the lab folder. You do not need to change PowerShell’s execution policy:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe invoice_ocr.py --setup
.\.venv\Scripts\python.exe invoice_ocr.py
```

Only installation and setup need internet. The initial model/runtime download is about 110 MiB plus Python packages. The example uses Linux for the measured CPU run; the PowerShell instructions are provided for a Python 3.12 Windows setup and were not run on a physical Windows PC. If Windows has another supported Python installation, use the corresponding interpreter and verify package availability.

## 2. Set up and run: Linux / macOS

**macOS compatibility:** The [pinned ONNX Runtime release](https://pypi.org/project/onnxruntime/1.32.0/#files) provides a Python 3.12 Mac wheel only for Apple silicon (`arm64`) on macOS 14 or later. Use native ARM64 Python, not an Intel Python under Rosetta. Intel Macs cannot install these pins natively; use a supported Linux environment instead. The recorded run was on Linux. The complete workflow has not been verified on macOS or Windows.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python invoice_ocr.py --setup
.venv/bin/python invoice_ocr.py
```

## 3. Check the output

Open **out/invoices.xlsx** in a spreadsheet app. **out/invoices.csv** is a UTF-8 interchange copy. **out/audit** stores the rendered page and its raw OCR Markdown. The two expected results are:

- KN-1048: grand total 2950.00 INR, **CHECK ORIGINAL**.
- KN-1049: intentionally degraded total, blank, **REVIEW**.

The worksheet deliberately doesn't auto-approve a plausible row. Verify amounts, tax, currency and invoice IDs against source. Entering a guessed number for a blank field defeats the purpose. This version reads single-page PDFs, uses English field labels, supports INR only, and doesn't handle multiple tax lines, totals inclusive of discounts, duplicates or alternate vendor templates. Use an empty output folder to keep separate runs. The PNG/Markdown outputs are local copies of the input content; protect or remove them when no longer needed.

Optional: make_samples.py regenerates the fictional inputs; its output varies slightly by local font. Model code and weights are downloaded from the pinned upstream revision on first setup and are not bundled here. The script imports that upstream runtime; review and pin code before using with sensitive records.

Model: https://huggingface.co/PleIAs/Pleias-OCR  
Project: https://github.com/Pleias/pleias-ocr

### Recovery test

The optional `recovery/KN-1049.pdf` is a clean rescan of the same fictional invoice. It produced INR 944.00 in the CPU test. Keep your original run intact:

```powershell
.\.venv\Scripts\python.exe invoice_ocr.py --input recovery --out out-retry
```

On macOS/Linux, replace the interpreter with `.venv/bin/python`. Open `out-retry/invoices.xlsx` and compare against `out/invoices.xlsx`.

## Troubleshooting

- **Python launcher not found:** Check `py -3.12 --version` on Windows or `python3.12 --version` in Linux/macOS. Install Python 3.12 and start a fresh terminal.
- **No matching distribution:** Check that Python is 64-bit and that the pinned packages publish wheels for your CPU and OS. These pins were used in the Linux demo; full runs on macOS and Windows are not claimed.
- **Model not found or incomplete:** Run `invoice_ocr.py --setup` again while online with the same virtual environment. The files go into `model/` by default. No invoice inputs are needed for this step.
- **Workbook write fails:** Close any open copy of `invoices.xlsx`, or pass a new folder with `--out`.
- **Blank total:** In `out/audit/`, compare the rendered PNG against the OCR Markdown. If the PNG is unreadable, rescan. If the Markdown is correct but Excel is blank, check the label patterns in `invoice_ocr.py`. Do not infer a missing amount.
- **Trying custom files:** Use `--input path/to/folder --out out-custom` (quote paths containing spaces). Use only appropriate, authorized documents and an output folder outside any synced directory. Never commit invoices, audit outputs, or Excel workbooks containing private data.
