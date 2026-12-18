# 📸 PubIQ Screenshot Capture Suite

A simple automation tool for **AdOps proof screenshots**.

Every day it reads the Google Sheet, opens each ad preview URL in a real (headless) Chrome browser, finds the live ad, takes a screenshot, adds a Chrome browser frame + Windows taskbar, and uploads the final PNG to Google Drive.

---

## 🧠 How it works (easy 6 steps)

1. **Trigger** — GitHub Actions runs automatically every day at **11:30 AM IST** (`06:00 UTC`), or you can click **Run workflow** manually.
2. **Read Google Sheet** — Loads the `Campaign Details` tab and gets all preview URLs with their details.
3. **Open preview URL** — Opens each link in headless Chromium, closes popups, scrolls the page so the ad loads.
4. **Find the ad** — Looks for the target ad slot based on Creative Size (for example `300x250` → MREC, `728x90` → Leaderboard).
5. **Take screenshot** — Captures the page, then adds:
   - Light Chrome browser frame (tabs + address bar with clean URL)
   - Windows 11 taskbar
   - Final image size: **1366 × 768**
6. **Save + Upload** — Saves the PNG with the proper filename and uploads it to Google Drive. A PDF report of all proofs is also created and uploaded.

At the end, the log shows something like:

```text
✅ Done! Verified Proofs: 35 / 35
```

If no proofs are captured, the run fails so the team knows immediately.

---

## 📄 Screenshot file naming

Files are saved and uploaded as:

```text
ExpressoID_SITE_CREATIVESIZE.png
```

Example:

```text
319669_TOI_300x250.png
319467_TOI_728x90.png
```

Mapping from the Google Sheet:

| Sheet value | Comes from |
|---|---|
| Expresso ID | Column H |
| Site (TOI / ET / NBT etc.) | Column B |
| Creative Size (300x250 / 728x90 etc.) | Column E |

- If Expresso ID or Creative Size is missing, the tool falls back to `SITE_DATE_ADTYPE.png`.
- If a file with the same name already exists, `_2`, `_3`, ... is added.

---

## 📊 Google Sheet format (`Campaign Details`)

| Column | Header | Used for |
|---|---|---|
| A | Order | Campaign name / ad slot detection |
| B | Site | Filename (`TOI`, `ET`, `NBT` etc.) |
| C | Line Item ID | Reference |
| D | Creative ID | Reference |
| E | Creative Size | Filename + target ad slot (`300x250`, `728x90` etc.) |
| F | End Date | Reference |
| G | Google Preview URL | Page to open for screenshot |
| H | Expresso ID | Filename |

Only rows that have a valid `http...` URL in **Column G** are captured.

---

## 📁 Where are the outputs saved?

Locally (during the run):

```text
Enterprise_PoE_Suite/<category_folder>/<DD-MMM-YYYY>/
```

(For example: `Enterprise_PoE_Suite/Govt _ DAVP Campaigns/18-Dec-2026/`)

Inside Google Drive:

```text
AdSanity_PoE_Reports / Govt / DAVP Campaigns / <DD-MMM-YYYY> /
```

Each run uploads:

- ✅ All final PNG screenshots
- 📄 One PDF report containing all proofs

---

## ⚙️ GitHub Actions setup (already configured)

Workflow file: `.github/workflows/daily_adproof_monitor.yml`

Add these **Repository Secrets** in GitHub (`Settings → Secrets and variables → Actions`):

| Secret | Required? | What it is |
|---|---|---|
| `GOOGLE_CREDENTIALS_JSON` | ✅ Yes | Google credentials JSON (service account or OAuth client) |
| `GOOGLE_TOKEN_JSON` | Required for OAuth | OAuth token JSON (`token.json`) |
| `DRIVE_ROOT_FOLDER_ID` | ✅ Yes | Google Drive root folder ID where proofs are uploaded |

During the run, the workflow creates temporary credential files and deletes them automatically at the end.

### Run manually

Go to **Actions → AdProof Studio — Daily Monitor & Capture → Run workflow → branch: main**.

The run usually takes around **10 minutes** for ~35 URLs.

---

## 💻 Run locally (optional)

### 1. Install dependencies

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### 2. Add credentials (never commit these files)

Put these files in the project folder (already ignored by `.gitignore`):

- `credentials1.json` — Google service account or OAuth client credentials
- `token.json` — OAuth token (only needed for OAuth credentials)
- `googleads.yaml` — only needed for GAM API features

### 3. Run the same capture as GitHub Actions

```bash
python headless_runner.py
```

### 4. Run the interactive Streamlit UI

```bash
streamlit run ad_proof_enterprise.py
```

Then open `http://localhost:8501`.

---

## 🗂️ Project files

```text
PubIQ-Screenshot-Capture-Suite/
├── .github/workflows/
│   └── daily_adproof_monitor.yml   # Daily schedule + manual run (GitHub Actions)
├── ad_proof_enterprise.py          # Main engine: Sheet, capture, frame, Drive upload + Streamlit UI
├── headless_runner.py              # Driver used by GitHub Actions
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## 🔒 Security notes

- Never commit `credentials1.json`, `token.json`, `googleads.yaml`, or any API keys.
- All secrets are stored in GitHub Actions Secrets.
- The workflow deletes temporary credential files after every run, even if it fails.

---

## ✅ Quick summary

> **Google Sheet list → headless Chrome opens preview URL → finds ad → screenshot with browser frame + taskbar → saves as `ExpressoID_SITE_CREATIVESIZE.png` → uploads to Google Drive + PDF report.**
