# 🛡️ PubIQ Screenshot Capture Suite (Enterprise Ad Verification & PoE)

An automated Proof-of-Execution (PoE) and live ad verification suite designed for AdOps teams. It integrates **Google Ad Manager (GAM) API**, **Google Sheets**, **Playwright**, **Prefect**, and **Google Drive** to automatically generate preview URLs, capture authentic browser-framed ad screenshots, organize daily client decks, and log creative file names back to Google Sheets.

---

## 🚀 Key Features

- **Automated GAM Preview URL Generation:** Reads Line Item IDs, Creative IDs, and fresh publisher article links from Google Sheets (`Site_URLS` & `Campaign Details`) to generate live GAM preview URLs in **Column G**.
- **Headless Indian-Geo Capture Engine:** Uses Playwright Chromium with smart scroll-scanning, interstitial bypass, and iframe load verification to capture live ads (`MREC`, `Leaderboard`, `Skin`, `Cube`, `Interstitial`).
- **Authentic Browser & Taskbar Framing:** Wraps captured screenshots in a realistic Chrome Incognito window with live Windows taskbar timestamp framing.
- **Standardized Creative Naming:** Automatically saves and uploads files using the exact convention:
  ```text
  SITE_ADTYPE_EXPRESSOID_DATE.png
  # Example: TOI_300x250_123456_17-Dec-2026.png

 1 Two-Way Google Sheet Sync: Writes the verified creative file name back into Column I of the Campaign Details sheet upon successful upload.

2. Auto-Organized Google Drive Vault & PDF Deck: Archives all daily PNG proofs and a compiled landscape PDF Proof-of-Execution deck inside:

   Plaintext
AdSanity_PoE_Reports / <Category Folder> / <DD-MMM-YYYY> /

Three Dedicated Workflows (Streamlit UI + Headless Orchestration):

i. Govt / DAVP Campaigns

2. CPD Campaigns (Sponsorship)

3. Standard & Bulk Campaigns

   ⏱️ Daily Automation Pipeline (IST)Time (IST)Trigger / EngineAction Performed08:00 – 09:00 AMGoogle Apps ScriptFetches latest live article URLs into the Site_URLS sheet tab.09:30 AMPrefect (daily-0930am-ist-col-g)Calls GAM LineItemCreativeAssociationService and populates Column G (Google Preview URL) in Campaign Details.11:30 AMPrefect (daily-1130am-ist-capture) & GitHub Actions BackupCaptures verified ad screenshots, uploads PNGs + PDF deck to Google Drive, and writes creative names to Column I.

   PubIQ-Screenshot-Capture-Suite/
├── .github/workflows/
│   └── daily_adproof_monitor.yml   # Scheduled GitHub Actions workflow (06:00 UTC / 11:30 AM IST)
├── ad_proof_enterprise.py          # Core capture engine, GAM API helpers, Drive sync & Streamlit UI
├── prefect_flow.py                 # Local Prefect 3 orchestration (09:30 AM URL updater + 11:30 AM capture)
├── headless_runner.py              # CLI runner for CI/CD headless execution
├── requirements.txt                # Python dependencies
└── README.md                       # Project documentation

📊 Google Sheet Schema (Campaign Details)ColumnHeaderDescriptionManaged ByBSitePublisher short code (TOI, ET, NBT, etc.)AdOps TeamCLine Item IDGAM Line Item IDAdOps TeamDCreative IDGAM Creative IDAdOps TeamESizeAd unit / creative size (300x250, 728x90, etc.)AdOps TeamGGoogle Preview URLAuto-generated GAM preview linkAutomation (09:30 AM)HExpresso IDCampaign / Expresso tracking IDAdOps TeamICreative File NameSaved proof filename (SITE_ADTYPE_EXPRESSOID_DATE)Automation (11:30 AM)

🛠️ Local Setup & Installation
1. Clone & Install Dependencies
Bash
git clone [https://github.com/HemantPubOps/PubIQ-Screenshot-Capture-Suite.git](https://github.com/HemantPubOps/PubIQ-Screenshot-Capture-Suite.git)
cd PubIQ-Screenshot-Capture-Suite
pip install -r requirements.txt
playwright install chromium

2. Configure Credentials (Keep Private — Never Commit)
Place the following credential files in the project root directory (already ignored via .gitignore):

googleads.yaml — Google Ad Manager API credentials (network_code, path_to_private_key_file).

key.json / credentials1.json — Google Service Account / OAuth credentials with Editor access to the target Google Sheet and Google Drive root folder.

▶️ Running the Suite
Start Automated Daily Scheduler (Prefect Local Worker)
Keep this running on your local machine for Indian-geo ad capture:

Bash
python prefect_flow.py
Run Immediate Local Verification (One-Liners)
Update Column G (GAM Preview URLs) Now:

Bash
python -c "from prefect_flow import update_col_g_flow; update_col_g_flow()"
Capture Screenshots, Upload to Drive & Update Column I Now:

Bash
python -c "from prefect_flow import adproof_daily_flow; adproof_daily_flow()"
Launch Interactive Web Studio (Streamlit UI)
Bash
streamlit run ad_proof_enterprise.py
🔒 Security Note
All API keys, OAuth tokens (token.json), service account JSON files (credentials1.json, key.json), and googleads.yaml are excluded from version control via .gitignore.


---

### GitHub Par Kaise Add Karein:
1. Screenshot mein neeche dikh rahe green/blue **"Add a README"** button par click karein[cite: 6].
2. Upar diya poora Markdown text paste karein.
3. Top-right mein **"Commit changes..."** button par click karke save kar dein!
