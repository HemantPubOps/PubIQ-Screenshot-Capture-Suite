from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import os
import re
import tempfile
import time
import urllib.request
from urllib.parse import quote, unquote, urlparse
import zipfile
from fpdf import FPDF
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleads import ad_manager
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
import requests
import streamlit as st

if __name__ == "__main__":
  st.set_page_config(
      page_title="PubIQ Studio — Enterprise Ad Verification & PoE Suite",
      page_icon="🛡️",
      layout="wide",
      initial_sidebar_state="expanded",
  )

  # ================= AGENCY STUDIO CUSTOM CSS (OBSIDIAN + SAPPHIRE + EMERALD) =================
  st.markdown(
      """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

    :root {
        --primary-color: #2563EB;
    }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    code, .mono-text {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Main Workspace Canvas */
    .stApp {
        background-color: #F1F5F9;
    }

    /* Hide / Blend Top White Streamlit Header Bar */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2.2rem !important;
    }
    div[data-testid="stDecoration"] {
        display: none !important;
    }
    .block-container {
        padding-top: 1.8rem !important;
        padding-bottom: 3rem;
        max-width: 1400px;
    }

    /* Obsidian Dark Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #090D16 0%, #0F172A 100%);
        border-right: 1px solid #1E293B;
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
        letter-spacing: -0.2px;
    }
    section[data-testid="stSidebar"] input {
        background-color: #1E293B !important;
        border: 1px solid #334155 !important;
        color: #F8FAFC !important;
        border-radius: 8px !important;
        font-size: 13px !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #1E293B !important;
        border: 1px solid #334155 !important;
    }
    section[data-testid="stSidebar"] details {
        background-color: rgba(30, 41, 59, 0.55) !important;
        border: 1px solid #1E293B !important;
        border-radius: 10px !important;
        margin-bottom: 8px;
    }
    section[data-testid="stSidebar"] summary {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border-radius: 8px !important;
    }

    /* Agency Top Command Header */
    .agency-hero {
        background: linear-gradient(125deg, #090D16 0%, #0F172A 48%, #1E3A8A 100%);
        border: 1px solid #1E3A8A;
        border-radius: 16px;
        padding: 22px 28px;
        margin-bottom: 16px;
        box-shadow: 0 12px 28px -6px rgba(9, 13, 22, 0.28);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 14px;
    }
    .agency-hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(37, 99, 235, 0.25);
        border: 1px solid rgba(96, 165, 250, 0.45);
        color: #93C5FD !important;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .agency-hero-title {
        color: #FFFFFF !important;
        font-size: 25px !important;
        font-weight: 800 !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.2 !important;
        letter-spacing: -0.4px;
    }
    .agency-hero-sub {
        color: #94A3B8 !important;
        font-size: 13.5px;
        margin-top: 6px;
        margin-bottom: 0;
    }
    .agency-hero-right {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 10px 16px;
        text-align: right;
    }
    .hero-stat-lbl {
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 0.9px;
        color: #94A3B8;
        font-weight: 700;
    }
    .hero-stat-val {
        font-size: 13px;
        font-weight: 700;
        color: #38BDF8;
        font-family: 'JetBrains Mono', monospace;
        margin-top: 2px;
    }

    /* Top KPI Strip */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 13px 16px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        position: relative;
    }
    .kpi-label {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        color: #64748B;
        letter-spacing: 0.6px;
    }
    .kpi-value {
        font-size: 15px;
        font-weight: 800;
        color: #0F172A;
        margin-top: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Workflow Context Banners */
    .wf-banner-govt {
        background: linear-gradient(90deg, #EFF6FF 0%, #F8FAFC 100%);
        border: 1px solid #BFDBFE;
        border-left: 5px solid #2563EB;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 16px;
        font-size: 13.5px;
        color: #1E3A8A;
    }
    .wf-banner-cpd {
        background: linear-gradient(90deg, #F5F3FF 0%, #F8FAFC 100%);
        border: 1px solid #DDD6FE;
        border-left: 5px solid #7C3AED;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 16px;
        font-size: 13.5px;
        color: #4C1D95;
    }
    .wf-banner-std {
        background: linear-gradient(90deg, #F0FDFA 0%, #F8FAFC 100%);
        border: 1px solid #99F6E4;
        border-left: 5px solid #0D9488;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 16px;
        font-size: 13.5px;
        color: #115E59;
    }

    /* Section Step Headers */
    .step-title {
        font-size: 14.5px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .step-num {
        background: #0F172A;
        color: #FFFFFF;
        font-size: 10.5px;
        font-weight: 800;
        padding: 3px 10px;
        border-radius: 6px;
        letter-spacing: 0.6px;
    }

    /* Summary Card */
    .summary-panel {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 15px 18px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
    }
    .summary-row {
        display: flex;
        justify-content: space-between;
        padding: 8px 0;
        border-bottom: 1px dashed #E2E8F0;
        font-size: 13px;
        color: #1E293B;
    }
    .summary-row:last-child {
        border-bottom: none;
    }

    /* Audit Scorecard Cards */
    .audit-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 14px 16px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }
    .audit-num {
        font-size: 24px;
        font-weight: 800;
        line-height: 1.1;
    }
    .audit-lbl {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        color: #64748B;
        margin-top: 4px;
        letter-spacing: 0.5px;
    }

    /* Proof Gallery Frame */
    .proof-card-header {
        background: #0F172A;
        color: #F8FAFC;
        border: 1px solid #1E293B;
        border-bottom: none;
        padding: 10px 14px;
        border-radius: 10px 10px 0 0;
        font-size: 12.5px;
        font-weight: 700;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .proof-badge {
        background: rgba(56, 189, 248, 0.18);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 2px 8px;
        border-radius: 5px;
        font-size: 11px;
        font-family: 'JetBrains Mono', monospace;
    }

    /* Segmented Navigation Bar */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #E2E8F0;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #CBD5E1;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        padding: 10px 22px;
        font-weight: 700;
        font-size: 13.5px;
        color: #334155 !important;
        background-color: transparent;
    }
    .stTabs [aria-selected="true"] {
        background: #0F172A !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.22);
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    /* Override All Streamlit Default Red Accents -> Sapphire Blue */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.58rem 1.3rem !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.28) !important;
        transition: all 0.15s ease !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%) !important;
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.36) !important;
    }
    .stButton > button[kind="secondary"], .stDownloadButton > button {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 9px !important;
        font-weight: 600 !important;
    }
    .stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover {
        border-color: #2563EB !important;
        color: #2563EB !important;
        background-color: #EFF6FF !important;
    }
    div[data-baseweb="slider"] div[role="slider"] {
        background-color: #2563EB !important;
    }
    div[data-baseweb="checkbox"] span[aria-checked="true"] {
        background-color: #2563EB !important;
        border-color: #2563EB !important;
    }
</style>
""",
      unsafe_allow_html=True,
  )


def get_ordinal_day(day_int):
  if 11 <= (day_int % 100) <= 13:
    suffix = "th"
  else:
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(day_int % 10, "th")
  return f"{day_int}{suffix}"


def get_live_date_tag():
  return datetime.now().strftime("%d-%b-%Y")


def get_local_save_folder(category_folder_name, date_tag=None):
  d_tag = date_tag or get_live_date_tag()
  safe_cat = (
      category_folder_name.replace("/", "_")
      .replace("\\", "_")
      .replace("  ", " ")
      .strip()
  )
  folder_path = os.path.join("Enterprise_PoE_Suite", safe_cat, d_tag)
  os.makedirs(folder_path, exist_ok=True)
  return folder_path


TODAY_DT = datetime.now()
TODAY_DATE_TAG = get_live_date_tag()
TODAY_ORDINAL_TAB = get_ordinal_day(TODAY_DT.day)
HISTORY_FILE = "saved_campaigns_history.json"
DRIVE_SCOPES = ["https://www.googleapis.com/auth/drive"]
MASTER_SHEET_URL = "https://docs.google.com/spreadsheets/d/1Lnwbl-ebNB3n6a1ol7hWMPWHpqb6-pylj_2PLEYExsM/edit?gid=890749674#gid=890749674"
DEFAULT_GOVT_TAB = "Campaign Details"

# Exact Google Drive Category Folder Names inside AdSanity_PoE_Reports
DRIVE_FOLDER_GOVT = "Govt / DAVP Campaigns"
DRIVE_FOLDER_CPD = "CPD Campaigns (Sponsership)"
DRIVE_FOLDER_STD_BULK = "Standard & Bulk Campaigns"


# ================= ANTI-DUPLICATE IMAGE FINGERPRINT HELPER =================
def compute_visual_hash(image_path):
  try:
    with Image.open(image_path) as img:
      rgb = img.convert("L")
      w, h = rgb.size
      top_crop = 80 if h > 200 else 0
      bot_crop = h - 50 if h > 200 else h
      cropped = rgb.crop((0, top_crop, w, bot_crop))
      small = cropped.resize((16, 16), Image.Resampling.LANCZOS)
      pixels = list(small.getdata())
      avg = sum(pixels) / len(pixels)
      bits = "".join("1" if p > avg else "0" for p in pixels)
      return bits
  except Exception:
    return None


def hamming_distance(hash1, hash2):
  if not hash1 or not hash2 or len(hash1) != len(hash2):
    return 999
  return sum(c1 != c2 for c1, c2 in zip(hash1, hash2))


def is_duplicate_in_folder(new_image_path, folder, threshold=6):
  new_hash = compute_visual_hash(new_image_path)
  if not new_hash:
    return False, None

  for fname in os.listdir(folder):
    if not fname.lower().endswith(".png"):
      continue
    existing_path = os.path.join(folder, fname)
    if os.path.abspath(existing_path) == os.path.abspath(new_image_path):
      continue
    old_hash = compute_visual_hash(existing_path)
    if hamming_distance(new_hash, old_hash) <= threshold:
      return True, fname
  return False, None


# ================= LIVE TELEMETRY EXECUTION CARD =================
def render_live_telemetry_card(
    status_box,
    job_idx,
    total_jobs,
    campaign_name,
    pass_num,
    max_passes,
    stage_num,
    stage_title,
    detail_text,
    captured_cnt=0,
    dup_cnt=0,
):
  if not status_box:
    return

  stages = [
      (1, "🌐 Load URL"),
      (2, "🔍 Scan Slots"),
      (3, "🎨 Render Ad"),
      (4, "☁️ Drive Sync"),
  ]
  pills_html = ""
  for s_id, s_lbl in stages:
    if s_id < stage_num:
      bg, col, bdr = "#DCFCE7", "#166534", "#86EFAC"
    elif s_id == stage_num:
      bg, col, bdr = "#2563EB", "#FFFFFF", "#2563EB"
    else:
      bg, col, bdr = "#F1F5F9", "#64748B", "#E2E8F0"
    pills_html += (
        f'<span style="background:{bg}; color:{col}; border:1px solid {bdr};'
        " font-size:11px; font-weight:700; padding:3px 10px;"
        f' border-radius:999px;">{s_lbl}</span>'
    )

  html = f"""
  <div style="background:#FFFFFF; border:1px solid #CBD5E1; border-left:5px solid #2563EB;
              border-radius:12px; padding:14px 18px; margin:8px 0;
              box-shadow:0 4px 14px rgba(15,23,42,0.06);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
          <div style="display:flex; align-items:center; gap:10px;">
              <span style="background:#EFF6FF; color:#1D4ED8; font-size:11px; font-weight:800;
                           padding:3px 10px; border-radius:6px; letter-spacing:0.5px;">
                  URL {job_idx} / {total_jobs}
              </span>
              <span style="font-size:15px; font-weight:800; color:#0F172A;">
                  {campaign_name}
              </span>
          </div>
          <div style="display:flex; align-items:center; gap:8px;">
              <span style="background:#ECFDF5; color:#047857; border:1px solid #A7F3D0;
                           font-size:11px; font-weight:700; padding:2px 9px; border-radius:6px;">
                  ✅ Verified: {captured_cnt}
              </span>
              <span style="background:#FFFBEB; color:#B45309; border:1px solid #FDE68A;
                           font-size:11px; font-weight:700; padding:2px 9px; border-radius:6px;">
                  🛡️ Dups Blocked: {dup_cnt}
              </span>
              <span style="background:#F8FAFC; color:#334155; border:1px solid #CBD5E1;
                           font-size:11px; font-weight:700; padding:2px 9px; border-radius:6px;">
                  Attempt {pass_num}/{max_passes}
              </span>
          </div>
      </div>
      <div style="display:flex; gap:6px; flex-wrap:wrap; margin-top:10px;">
          {pills_html}
      </div>
      <div style="margin-top:10px; font-size:13px; color:#334155; background:#F8FAFC;
                  padding:7px 11px; border-radius:8px; border:1px dashed #CBD5E1;">
          <b style="color:#0F172A;">{stage_title}:</b> {detail_text}
      </div>
  </div>
  """
  status_box.markdown(html, unsafe_allow_html=True)


# ================= GOOGLE DRIVE OAUTH / SERVICE ACCOUNT UPLOADER =================
def get_drive_service(sa_json_path):
  with open(sa_json_path, "r", encoding="utf-8") as f:
    raw_info = json.load(f)

  if raw_info.get("type") == "service_account":
    creds = service_account.Credentials.from_service_account_file(
        sa_json_path,
        scopes=DRIVE_SCOPES,
    )
    return build("drive", "v3", credentials=creds)

  token_path = os.path.join(
      os.path.dirname(os.path.abspath(sa_json_path)), "token.json"
  )
  creds = None
  if os.path.exists(token_path):
    creds = Credentials.from_authorized_user_file(token_path, DRIVE_SCOPES)

  if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          sa_json_path, DRIVE_SCOPES
      )
      creds = flow.run_local_server(port=0)
    with open(token_path, "w", encoding="utf-8") as token_file:
      token_file.write(creds.to_json())

  return build("drive", "v3", credentials=creds)


def get_or_create_drive_folder(service, folder_name, parent_id):
  safe_name = folder_name.replace("'", "\\'")
  query = (
      f"name = '{safe_name}' and mimeType = 'application/vnd.google-apps.folder'"
      f" and '{parent_id}' in parents and trashed = false"
  )
  resp = (
      service.files()
      .list(
          q=query,
          spaces="drive",
          fields="files(id, name)",
          supportsAllDrives=True,
          includeItemsFromAllDrives=True,
      )
      .execute()
  )
  files = resp.get("files", [])
  if files:
    return files[0]["id"]

  metadata = {
      "name": folder_name,
      "mimeType": "application/vnd.google-apps.folder",
      "parents": [parent_id],
  }
  folder = (
      service.files()
      .create(body=metadata, fields="id", supportsAllDrives=True)
      .execute()
  )
  return folder.get("id")


def upload_file_to_daily_drive_folder(
    local_filepath,
    sa_json_path,
    root_folder_id,
    category_folder,
    custom_date_tag=None,
):
  if not sa_json_path or not os.path.exists(sa_json_path):
    return None, f"Credentials JSON file nahi mili: {sa_json_path}"
  if not root_folder_id:
    return None, "Root Google Drive Folder ID empty hai."

  try:
    service = get_drive_service(sa_json_path)
    d_folder = custom_date_tag or get_live_date_tag()

    cat_id = get_or_create_drive_folder(
        service, category_folder, root_folder_id.strip()
    )
    day_id = get_or_create_drive_folder(service, d_folder, cat_id)

    file_name = os.path.basename(local_filepath)
    mime = (
        "application/pdf"
        if file_name.lower().endswith(".pdf")
        else "image/png"
    )
    media = MediaFileUpload(local_filepath, mimetype=mime, resumable=True)

    # Re-runs on the same day should replace the existing file instead of
    # creating duplicate screenshots with the same name.
    safe_name = file_name.replace("'", "\\'")
    existing = (
        service.files()
        .list(
            q=(
                f"name = '{safe_name}' and '{day_id}' in parents"
                " and trashed = false"
            ),
            spaces="drive",
            fields="files(id, name)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        )
        .execute()
        .get("files", [])
    )
    if existing:
      uploaded = (
          service.files()
          .update(
              fileId=existing[0]["id"],
              media_body=media,
              fields="id, webViewLink",
              supportsAllDrives=True,
          )
          .execute()
      )
    else:
      file_meta = {"name": file_name, "parents": [day_id]}
      uploaded = (
          service.files()
          .create(
              body=file_meta,
              media_body=media,
              fields="id, webViewLink",
              supportsAllDrives=True,
          )
          .execute()
      )
    return uploaded.get("webViewLink"), None
  except Exception as e:
    return None, str(e)


# ================= GOOGLE SHEET LOADER =================
def fetch_google_sheet_tab(sheet_url, tab_name, sa_path="credentials1.json"):
  m_id = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", sheet_url)
  if not m_id:
    raise ValueError("Valid Google Sheet URL nahi hai.")
  spreadsheet_id = m_id.group(1)

  clean_tab = tab_name.strip()

  if sa_path and os.path.exists(sa_path):
    try:
      drive_svc = get_drive_service(sa_path)
      xlsx_bytes = (
          drive_svc.files()
          .export(
              fileId=spreadsheet_id,
              mimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
          )
          .execute()
      )
      excel_buf = io.BytesIO(xlsx_bytes)
      xl = pd.ExcelFile(excel_buf)
      if not clean_tab:
        matched_sheet = xl.sheet_names[0]
      else:
        matched_sheet = None
        for s_name in xl.sheet_names:
          if s_name.strip().lower() == clean_tab.lower():
            matched_sheet = s_name
            break
        if not matched_sheet:
          raise ValueError(
              f"Tab '{clean_tab}' sheet mein nahi mila. Available tabs:"
              f" {xl.sheet_names}"
          )
      df = xl.parse(matched_sheet)
      df.columns = [str(c).strip() for c in df.columns]
      return df, matched_sheet
    except ValueError:
      raise
    except Exception:
      pass

  target_q = clean_tab or DEFAULT_GOVT_TAB
  export_url = (
      f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/gviz/tq"
      f"?tqx=out:csv&sheet={quote(target_q)}"
  )
  df = pd.read_csv(export_url)
  df.columns = [str(c).strip() for c in df.columns]
  return df, target_q


def infer_ad_units_from_campaign_row(size_str, order_str, target_str):
  if target_str and target_str.lower() != "nan":
    return [u.strip() for u in target_str.split(",") if u.strip()]

  size_norm = (
      str(size_str or "")
      .lower()
      .replace("×", "x")
      .replace(" ", "")
  )
  combined = f"{size_norm} {str(order_str or '').lower()}"

  # Govt/DAVP sheet mapping: creative size -> page-level ad unit.
  # 728x90 creative renders in the page-level ATF unit; 300x250 renders in MREC_1.
  if "728x90" in size_norm:
    return ["ATF"]
  if "300x250" in size_norm:
    return ["MREC_1"]
  if "320x50" in size_norm or "300x50" in size_norm:
    return ["ATF"]
  if (
      "125x600" in size_norm
      or "160x600" in size_norm
      or "skin" in combined
      or "gutter" in combined
  ):
    return ["SKIN_RHS", "SKIN_LHS"]
  if "cube" in combined:
    return ["Cube"]
  if "interstitial" in combined or "int" in combined:
    return ["INT"]

  # Fallback when Creative Size is blank/unknown: use order name hints.
  if "728x90" in combined or "_lb_" in combined or "leaderboard" in combined:
    return ["ATF"]
  if "300x250" in combined or "mrec" in combined:
    return ["MREC_1"]
  if "banner" in combined:
    return ["ATF"]
  if "int" in combined:
    return ["INT"]
  return ["MREC_1"]


def parse_govt_sheet_to_batch(df, tab_label):
  data_cols = [c for c in df.columns if c != "Select"]
  col_order = None
  col_site = None
  col_size = None
  col_target = None
  col_url = None
  col_expresso = None

  for c in data_cols:
    cl = c.lower()
    if cl == "order" or "order" in cl:
      col_order = c
    elif cl == "site" or "section" in cl:
      col_site = c
    elif "size" in cl:
      col_size = c
    elif "expresso" in cl or "expreso" in cl:
      col_expresso = c
    elif "target" in cl or "unit" in cl or "slot" in cl:
      col_target = c
    elif "google preview url" in cl or "preview url" in cl or cl == "url":
      col_url = c

  if not col_url:
    if len(data_cols) >= 7:
      col_url = data_cols[6]
    else:
      raise ValueError(
          f"Sheet tab '{tab_label}' mein Column G ('Google Preview URL') nahi"
          " mila."
      )

  batch = []
  seen = set()
  for idx, row in df.iterrows():
    p_url = str(row.get(col_url, "")).strip()
    if not p_url.startswith("http"):
      continue

    order_val = str(row.get(col_order, "")).strip() if col_order else ""
    site_val = (
        str(row.get(col_site, "")).strip()
        if col_site
        else extract_website_tag(p_url)
    )
    if site_val.lower() in ("nan", "none"):
      site_val = ""
    if not site_val:
      site_val = extract_website_tag(p_url)
    size_val = str(row.get(col_size, "")).strip() if col_size else ""
    if size_val.lower() in ("nan", "none"):
      size_val = ""
    target_val = str(row.get(col_target, "")).strip() if col_target else ""
    if target_val.lower() in ("nan", "none"):
      target_val = ""

    expresso_val = ""
    if col_expresso:
      e_raw = row.get(col_expresso, "")
      try:
        if pd.notna(e_raw) and float(e_raw).is_integer():
          expresso_val = str(int(float(e_raw)))
        elif pd.isna(e_raw):
          expresso_val = ""
        else:
          expresso_val = str(e_raw).strip()
      except Exception:
        expresso_val = str(e_raw).strip()
      if expresso_val.lower() in ("nan", "none"):
        expresso_val = ""

    units = infer_ad_units_from_campaign_row(size_val, order_val, target_val)

    dedup_key = (p_url, tuple(sorted(u.lower() for u in units)))
    if dedup_key in seen:
      continue
    seen.add(dedup_key)

    if order_val and order_val.lower() != "nan":
      camp_label = order_val[:45]
    else:
      site_short = extract_website_tag(
          site_val if site_val.startswith("http") else f"https://{site_val}"
      )
      camp_label = f"{site_short}_{tab_label}_{idx + 1}"

    batch.append({
        "campaign": camp_label,
        "url": p_url,
        "units": units,
        "site": site_val,
        "creative_size": size_val,
        "expresso_id": expresso_val,
    })
  return batch


# ================= HISTORY, URL & NAMING HELPERS =================
def load_history():
  if os.path.exists(HISTORY_FILE):
    try:
      with open(HISTORY_FILE, "r") as f:
        return json.load(f)
    except:
      return {}
  return {}


def save_to_history(campaign_name, order_id, url, devices):
  hist = load_history()
  label = f"{campaign_name} | Order: {order_id} | {url[:35]}"
  hist[label] = {
      "campaign_name": campaign_name,
      "order_id": order_id,
      "url": url,
      "devices": devices,
  }
  with open(HISTORY_FILE, "w") as f:
    json.dump(hist, f, indent=2)


def clean_display_url(raw_url):
  u = str(raw_url or "").strip()
  if not u:
    return ""
  # GAM preview redirect wrapper: extract the real destination URL if present.
  if "redirect=" in u:
    cand = u.split("redirect=", 1)[1].split("&", 1)[0]
    try:
      cand = unquote(cand)
    except Exception:
      pass
    if cand.startswith(("http://", "https://")):
      u = cand
  # Remove query string and fragment from the displayed URL.
  u = u.split("#", 1)[0].split("?", 1)[0]
  return u


def extract_website_tag(url):
  clean_u = clean_display_url(url).lower()
  domain = urlparse(clean_u).netloc.replace("www.", "")
  if "economictimes" in domain:
    return "ET"
  if "navbharattimes" in domain:
    return "NBT"
  if "timesofindia" in domain:
    return "TOI"
  if "maharashtratimes" in domain:
    return "MT"
  if "vijaykarnataka" in domain:
    return "VK"
  if "telugu.samayam" in domain:
    return "TeluguSamayam"
  if "tamil.samayam" in domain:
    return "TamilSamayam"
  if "eisamay" in domain:
    return "EiSamay"
  if "iamgujarat" in domain:
    return "IamGujarat"
  base = domain.split(".")[0] if domain else "Website"
  return "".join(c for c in base.capitalize() if c.isalnum()) or "Website"


def clean_innovation_tag(innovation_type):
  raw = str(innovation_type).strip()
  if "(" in raw:
    raw = raw.split("(", 1)[0].strip()
  return (
      "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in raw).strip(
          "_"
      )
      or "AdUnit"
  )


def build_standard_filename(
    folder,
    website_tag,
    innovation_type,
    ext="png",
    date_tag=None,
    expresso_id=None,
    creative_size=None,
):
  d_tag = date_tag or get_live_date_tag()
  safe_web = "".join(c if c.isalnum() else "_" for c in str(website_tag))
  safe_inn = clean_innovation_tag(innovation_type)

  expo_raw = "" if expresso_id is None else str(expresso_id).strip()
  if expo_raw.lower() in ("nan", "none"):
    expo_raw = ""
  safe_expo = "".join(c if c.isalnum() else "_" for c in expo_raw).strip("_")

  size_raw = "" if creative_size is None else str(creative_size).strip()
  if size_raw.lower() in ("nan", "none"):
    size_raw = ""
  size_raw = size_raw.replace("×", "x").replace(" ", "")
  safe_size = "".join(c if c.isalnum() else "_" for c in size_raw).strip("_")

  if safe_expo and safe_web and safe_size:
    base_name = f"{safe_expo}_{safe_web}_{safe_size}"
  else:
    base_name = f"{safe_web}_{d_tag}_{safe_inn}"
  candidate = os.path.join(folder, f"{base_name}.{ext}")
  counter = 2
  while os.path.exists(candidate):
    candidate = os.path.join(folder, f"{base_name}_{counter}.{ext}")
    counter += 1
  return candidate


# ================= SMART AD UNIT & INNOVATION MATCHER =================
def normalize_kw(text):
  return (
      str(text)
      .lower()
      .replace("_", "")
      .replace("+", "")
      .replace("-", "")
      .replace(" ", "")
  )


def matches_target_unit(unit_path, dom_id, target_kw):
  raw_combined = f"{unit_path} {dom_id}".lower()
  tokens = [t for t in re.split(r"[^a-z0-9]+", raw_combined) if t]
  norm_combined = normalize_kw(raw_combined)

  kw_clean = clean_innovation_tag(target_kw).lower()
  kw_norm = normalize_kw(kw_clean)

  if kw_norm in ("int", "interstitial", "intinterstitial"):
    return ("int" in tokens) or ("interstitial" in norm_combined)

  if "cube" in kw_norm:
    return ("cube" in tokens) or ("cube" in norm_combined)

  if kw_norm in ("skinrhs", "rhsskin", "skinright"):
    has_skin = ("skin" in norm_combined) or ("gutter" in norm_combined)
    has_rhs = (
        ("rhs" in tokens) or ("right" in tokens) or ("rhs" in norm_combined)
    )
    return has_skin and has_rhs

  if kw_norm in ("skinlhs", "lhsskin", "skinleft"):
    has_skin = ("skin" in norm_combined) or ("gutter" in norm_combined)
    has_lhs = (
        ("lhs" in tokens) or ("left" in tokens) or ("lhs" in norm_combined)
    )
    return has_skin and has_lhs

  if kw_norm == "skin":
    return ("skin" in norm_combined) or ("gutter" in norm_combined)

  if kw_norm == "atf":
    return ("atf" in tokens) or ("atf" in norm_combined)

  if kw_norm == "mrec1":
    return ("mrec1" in norm_combined) or ("mrec" in tokens and "1" in tokens)

  if kw_norm in ("leaderboard", "lb", "728x90"):
    return (
        ("leaderboard" in norm_combined)
        or ("lb" in tokens)
        or ("728x90" in norm_combined)
        or ("atf" in tokens)
        or ("top" in tokens and "banner" in tokens)
    )

  m_mrec = re.match(r"^mrec(\d+)$", kw_norm)
  if m_mrec:
    num = m_mrec.group(1)
    return (
        (f"mrec{num}" in norm_combined)
        or ("mrec" in tokens and num in tokens)
    )

  return kw_norm in norm_combined


# ================= 1. GAM ORDER & LINE ITEM TYPE FETCHERS =================
@st.cache_data(ttl=300, show_spinner=False)
def fetch_order_line_items(
    order_id, allowed_types=("SPONSORSHIP", "STANDARD", "BULK")
):
  try:
    client = ad_manager.AdManagerClient.LoadFromStorage("googleads.yaml")
    line_item_service = client.GetService("LineItemService", version="v202605")

    statement = (
        ad_manager.StatementBuilder(version="v202605")
        .Where("orderId = :orderId AND status = :status")
        .WithBindVariable("orderId", int(order_id))
        .WithBindVariable("status", "DELIVERING")
    )

    response = line_item_service.getLineItemsByStatement(statement.ToStatement())
    valid_items = {}

    if getattr(response, "results", None) and len(response["results"]) > 0:
      for li in response["results"]:
        li_type = str(li["lineItemType"])
        if li_type in allowed_types:
          placeholders = getattr(li, "creativePlaceholders", []) or []
          sizes = [
              f"{c['size']['width']}x{c['size']['height']}"
              for c in placeholders
              if getattr(c, "size", None)
          ]
          valid_items[str(li["id"])] = {
              "name": str(li["name"]),
              "type": li_type,
              "sizes": sizes,
              "order_id": str(li["orderId"]),
          }
    return valid_items, None
  except Exception as e:
    return {}, str(e)


@st.cache_data(ttl=300, show_spinner=False)
def get_line_item_types_by_ids(li_ids_tuple):
  if not li_ids_tuple:
    return {}
  try:
    client = ad_manager.AdManagerClient.LoadFromStorage("googleads.yaml")
    line_item_service = client.GetService("LineItemService", version="v202605")
    int_ids = [int(x) for x in li_ids_tuple if str(x).isdigit()]
    if not int_ids:
      return {}

    ids_csv = ", ".join(str(i) for i in int_ids)
    statement = ad_manager.StatementBuilder(version="v202605").Where(
        f"id IN ({ids_csv})"
    )
    response = line_item_service.getLineItemsByStatement(statement.ToStatement())

    info_map = {}
    if getattr(response, "results", None):
      for li in response["results"]:
        info_map[str(li["id"])] = {
            "type": str(li["lineItemType"]),
            "name": str(li["name"]),
            "order_id": str(li["orderId"]),
        }
    return info_map
  except Exception:
    return {}


# ================= 2. PDF & ZIP PACKAGER =================
def clean_pdf_text(text):
  s = str(text).replace("—", "-").replace("–", "-")
  return s.encode("latin-1", "replace").decode("latin-1")


def generate_client_pdf_deck(
    campaign_name, results, save_folder, date_tag=None
):
  d_tag = date_tag or get_live_date_tag()
  ts = datetime.now().strftime("%H%M%S")
  pdf_path = os.path.join(
      save_folder, f"{campaign_name}_PoE_Report_{d_tag}_{ts}.pdf"
  )
  pdf = FPDF(orientation="L", unit="mm", format="A4")
  pdf.set_auto_page_break(auto=False)

  valid_shots = [
      r for r in results if r.get("File") and os.path.exists(r["File"])
  ]
  if not valid_shots:
    return None

  for item in valid_shots:
    pdf.add_page()
    pdf.set_fill_color(15, 23, 42)
    pdf.rect(0, 0, 297, 22, "F")
    pdf.set_text_color(56, 189, 248)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_xy(10, 6)
    pdf.cell(
        0,
        10,
        clean_pdf_text(f"PROOF OF EXECUTION | Campaign: {item['Campaign']}"),
        ln=True,
    )

    pdf.set_text_color(40, 40, 40)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(10, 25)
    meta_line = clean_pdf_text(
        f"Platform: {item['Device']}   |   {item['Matched_Info']}   |   Geo:"
        f" {item['Geo']}   |   Captured: {item['Timestamp']}"
    )
    pdf.cell(0, 6, meta_line, ln=True)
    pdf.set_xy(10, 31)
    pdf.cell(
        0,
        6,
        clean_pdf_text(f"URL: {clean_display_url(item['URL'])[:115]}"),
        ln=True,
    )
    pdf.image(item["File"], x=10, y=39, w=277, h=162)

  pdf.output(pdf_path)
  return pdf_path


def create_zip_bundle(results):
  valid_shots = [
      r for r in results if r.get("File") and os.path.exists(r["File"])
  ]
  if not valid_shots:
    return None
  buf = io.BytesIO()
  with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
    for item in valid_shots:
      zf.write(item["File"], arcname=os.path.basename(item["File"]))
  buf.seek(0)
  return buf.getvalue()


def send_failure_alert(webhook_url, message):
  if not webhook_url:
    return
  try:
    requests.post(webhook_url, json={"text": message}, timeout=5)
  except:
    pass


# ================= 3. CHROME + WINDOWS 11 TASKBAR FRAME COMPOSITOR =================
_FRAME_ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "frame")
_FRAME_FAVICON_DIR = os.path.join(_FRAME_ASSET_DIR, "favicons")


def _load_ui_font(size, bold=False):
  candidates = (
      [
          r"C:\Windows\Fonts\segoeuib.ttf",
          r"C:\Windows\Fonts\arialbd.ttf",
          "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
      ]
      if bold
      else [
          r"C:\Windows\Fonts\segoeui.ttf",
          r"C:\Windows\Fonts\arial.ttf",
          "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
      ]
  )
  for path in candidates:
    if os.path.exists(path):
      try:
        return ImageFont.truetype(path, size)
      except Exception:
        pass
  return ImageFont.load_default()


def _fit_frame_text(draw, text, font, max_width):
  raw_txt = str(text or "")
  if max_width <= 0:
    return ""
  try:
    if draw.textlength(raw_txt, font=font) <= max_width:
      return raw_txt
  except Exception:
    return raw_txt
  ell = "..."
  lo, hi = 0, len(raw_txt)
  while lo < hi:
    mid = (lo + hi + 1) // 2
    cand = raw_txt[:mid].rstrip() + ell
    try:
      w = draw.textlength(cand, font=font)
    except Exception:
      w = max_width + 1
    if w <= max_width:
      lo = mid
    else:
      hi = mid - 1
  return raw_txt[:lo].rstrip() + ell


def _draw_text_right(draw, x_right, y, text, font, fill):
  try:
    tw = draw.textlength(str(text), font=font)
  except Exception:
    tw = 0
  draw.text((x_right - tw, y), str(text), fill=fill, font=font)


def _frame_asset(name):
  path = os.path.join(_FRAME_ASSET_DIR, name)
  return path if os.path.isfile(path) else None


def _favicon_candidates(host):
  host = (host or "").lower().strip(".")
  if not host:
    return []
  out = [host]
  parts = host.split(".")
  for i in range(1, len(parts) - 1):
    out.append(".".join(parts[i:]))
  return out


def _normalize_favicon(img):
  img = img.convert("RGBA")
  w, h = img.size
  side = min(w, h)
  if w != h:
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))
  return img.resize((16, 16), Image.LANCZOS)


def _get_frame_favicon(page_url):
  try:
    host = (urlparse(str(page_url or "")).hostname or "").lower().replace("www.", "")
  except Exception:
    host = ""
  candidates = _favicon_candidates(host)

  # 1) Bundled real favicons (offline, crisp, deterministic)
  try:
    files = sorted(os.listdir(_FRAME_FAVICON_DIR))
  except Exception:
    files = []
  for cand in candidates:
    for fname in files:
      if not fname.lower().endswith(".png"):
        continue
      base = os.path.splitext(fname)[0].lower()
      if cand == base or cand.endswith("." + base) or base.endswith("." + cand):
        try:
          with Image.open(os.path.join(_FRAME_FAVICON_DIR, fname)) as im:
            return _normalize_favicon(im)
        except Exception:
          pass

  if not host:
    return None

  # 2) Runtime fetch for any other publisher site (cached in temp)
  cache_dir = os.path.join(tempfile.gettempdir(), "pubiq_favicons")
  try:
    os.makedirs(cache_dir, exist_ok=True)
  except Exception:
    cache_dir = ""
  cache_path = os.path.join(cache_dir, host + ".png") if cache_dir else ""
  if cache_path and os.path.isfile(cache_path):
    try:
      with Image.open(cache_path) as im:
        return _normalize_favicon(im)
    except Exception:
      pass

  fetch_urls = [f"https://www.google.com/s2/favicons?domain={host}&sz=64"]
  try:
    parsed = urlparse(str(page_url or ""))
    if parsed.scheme in ("http", "https") and parsed.netloc:
      fetch_urls.append(f"{parsed.scheme}://{parsed.netloc}/favicon.ico")
  except Exception:
    pass
  for url in fetch_urls:
    try:
      resp = requests.get(url, timeout=6, headers={"User-Agent": "Mozilla/5.0"})
      if resp.status_code == 200 and len(resp.content) > 80:
        im = Image.open(io.BytesIO(resp.content))
        if cache_path:
          try:
            im.save(cache_path)
          except Exception:
            pass
        return _normalize_favicon(im)
    except Exception:
      continue
  return None


def _draw_favicon_fallback(canvas, x, y, page_url):
  # Only used if the real site favicon cannot be loaded at all.
  host = (urlparse(str(page_url or "")).hostname or "").lower().replace("www.", "")
  label = (host.split(".")[0][:2] or "WEB").upper()
  colors = {
      "timesofindia": "#D9251D",
      "economictimes": "#C62828",
      "navbharattimes": "#3F2A8A",
      "maharashtratimes": "#0B5CAD",
      "vijaykarnataka": "#111111",
      "eisamay": "#F59E0B",
      "iamgujarat": "#0E7C9B",
      "samayam": "#E11D48",
  }
  bg = next((c for k, c in colors.items() if k in host), "#1A73E8")
  draw = ImageDraw.Draw(canvas)
  draw.rounded_rectangle([(x, y), (x + 16, y + 16)], radius=4, fill=bg)
  f = _load_ui_font(7, bold=True)
  bbox = draw.textbbox((0, 0), label, font=f)
  tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
  draw.text(
      (x + (16 - tw) / 2 - bbox[0], y + (16 - th) / 2 - bbox[1]),
      label,
      fill="#FFFFFF",
      font=f,
  )


def _draw_chrome_light_frame(canvas, page_url, page_title):
  w = canvas.width
  top_path = _frame_asset("chrome_top_base.png")
  if top_path:
    with Image.open(top_path) as top_img:
      top_img = top_img.convert("RGB")
      if top_img.size != (w, 86):
        top_img = top_img.resize((w, 86), Image.LANCZOS)
      canvas.paste(top_img, (0, 0))
  else:
    # Minimal safe fallback if the bundled frame asset is missing.
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(0, 0), (w, 40)], fill="#DEE1E6")
    draw.rectangle([(0, 40), (w, 86)], fill="#FFFFFF")
    draw.line([(0, 85), (w, 85)], fill="#DADCE0", width=1)
    draw.rounded_rectangle([(945, 6), (1010, 42)], radius=8, fill="#FFFFFF")
    draw.rounded_rectangle([(108, 46), (w - 218, 80)], radius=17, fill="#EEEDEB")

  # Real site favicon in the active tab (same 16x16 slot as Chrome).
  fav = _get_frame_favicon(page_url)
  if fav is not None:
    canvas.paste(fav, (953, 12), fav)
  else:
    _draw_favicon_fallback(canvas, 953, 12, page_url)

  # Clean URL (preview query removed) inside the real omnibox.
  draw = ImageDraw.Draw(canvas)
  raw_u = clean_display_url(page_url).split("#", 1)[0]
  disp_u = re.sub(r"^https?://", "", raw_u)
  disp_u = re.sub(r"^www\.", "", disp_u)
  f_url = _load_ui_font(14, bold=False)
  url_x = 156
  url_max_w = 784 - url_x
  disp_u = _fit_frame_text(draw, disp_u, f_url, url_max_w)
  draw.text((url_x, 54), disp_u, fill="#202124", font=f_url)


def _draw_windows_taskbar(canvas, tb_y, bot_h):
  w = canvas.width
  tb_path = _frame_asset("taskbar_base.png")
  if tb_path:
    with Image.open(tb_path) as tb_img:
      tb_img = tb_img.convert("RGB")
      if tb_img.size != (w, bot_h):
        tb_img = tb_img.resize((w, bot_h), Image.LANCZOS)
      canvas.paste(tb_img, (0, tb_y))
  else:
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(0, tb_y), (w, tb_y + bot_h)], fill="#D7DCEB")
    draw.line([(0, tb_y), (w, tb_y)], fill="#B1B3BD", width=1)

  # Current IST time/date drawn into the real Windows 11 system tray.
  draw = ImageDraw.Draw(canvas)
  ist_now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
  f_time = _load_ui_font(12, bold=False)
  f_date = _load_ui_font(10, bold=False)
  right_x = w - 16
  _draw_text_right(draw, right_x, tb_y + 8, ist_now.strftime("%H:%M"), f_time, "#1F2328")
  _draw_text_right(draw, right_x, tb_y + 26, ist_now.strftime("%d-%m-%Y"), f_date, "#1F2328")


def apply_chrome_incognito_and_taskbar(image_path, page_url, page_title):
  with Image.open(image_path) as src:
    web_img = src.convert("RGB")
  w, h = web_img.size

  top_h = 86
  bot_h = 48

  canvas = Image.new("RGB", (w, top_h + h + bot_h), "#F7F8FA")
  canvas.paste(web_img, (0, top_h))

  _draw_chrome_light_frame(canvas, page_url, page_title)
  _draw_windows_taskbar(canvas, top_h + h, bot_h)

  canvas.save(image_path)


# ================= 4. BROWSER POPUP, INTERSTITIAL & AD LOAD WAITER =================
def dismiss_popups(page):
  selectors = [
      "button:has-text('Accept')",
      "button:has-text('Allow')",
      "button:has-text('Not Now')",
      "button:has-text('Later')",
      "button:has-text('Got it')",
      "[aria-label='Close']",
      ".close-btn",
  ]
  for sel in selectors:
    try:
      if page.locator(sel).first.is_visible(timeout=300):
        page.locator(sel).first.click(timeout=300)
    except:
      pass


def close_billboard_expando(page):
  """Click the creative's 'Close X' button to collapse an expanded top
  leaderboard (e.g. ET Axis Mutual Fund expando) back to the normal
  728x90 LB. Without this the expanded creative pushes MREC_1 down."""
  closed = 0
  for fr in list(page.frames):
    try:
      clicked = fr.evaluate(
          """() => {
              const container = document.querySelector(
                  '#BillBoard_Container, [id*="BillBoard_Container"]'
              );
              const cRect = container ? container.getBoundingClientRect() : null;
              const isExpanded = !!(
                  cRect && cRect.height > 100 && cRect.width > 300
              );
              const sel = "#BillBoard_close, [onclick*='BillBoardAdClose'], [id*='BillBoard_close']";
              for (const el of document.querySelectorAll(sel)) {
                  if (isExpanded) {
                      el.click();
                      return true;
                  }
                  const r = el.getBoundingClientRect();
                  const st = getComputedStyle(el);
                  if (
                      r.width > 0 && r.height > 0 &&
                      st.display !== 'none' && st.visibility !== 'hidden'
                  ) {
                      el.click();
                      return true;
                  }
              }
              if (isExpanded) {
                  try {
                      if (typeof BillBoardAdClose === 'function') {
                          BillBoardAdClose();
                          return true;
                      }
                      if (typeof BillBoardAdCollapse === 'function') {
                          BillBoardAdCollapse();
                          return true;
                      }
                  } catch (e) {}
              }
              return false;
          }"""
      )
      if clicked:
        closed += 1
        page.wait_for_timeout(700)
    except Exception:
      pass
  return closed


def close_floating_popups(page, target_dom_id=None):
  """Close product/website popups (e.g. ET survey widget) that overlap the
  ad slot. Clicks the popup's own close button first; if none is found
  hides the popup container so it cannot cover the creative."""
  try:
    res = page.evaluate(
        """({ targetDomId }) => {
            const target = targetDomId
                ? document.getElementById(targetDomId)
                : null;
            const vw = window.innerWidth || 1366;
            const vh = window.innerHeight || 634;
            const isVisible = (el) => {
                const r = el.getBoundingClientRect();
                const st = getComputedStyle(el);
                return (
                    r.width > 0 && r.height > 0 &&
                    r.right > 0 && r.bottom > 0 &&
                    r.left < vw && r.top < vh &&
                    st.display !== 'none' &&
                    st.visibility !== 'hidden' &&
                    parseFloat(st.opacity || '1') > 0.05
                );
            };
            const popupRe = /survey|popup|modal|overlay|notification|newsletter|workshop|promo|consent|subscribe|sv__/i;
            const skipRe = /header|navbar|nav-|masthead|skinning|sidebar|footer/i;
            const containers = [];
            for (const el of document.querySelectorAll('body *')) {
                if (el.tagName === 'SCRIPT' || el.tagName === 'STYLE') continue;
                if (target && (el === target || el.contains(target))) continue;
                const cls = (typeof el.className === 'string' ? el.className : '');
                const key = (el.id || '') + ' ' + cls;
                if (!popupRe.test(key) || skipRe.test(key)) continue;
                const st = getComputedStyle(el);
                if (st.position !== 'fixed' && st.position !== 'sticky') continue;
                const r = el.getBoundingClientRect();
                if (r.width < 120 || r.height < 60 || r.width > 900 || r.height > 620) continue;
                if (!isVisible(el)) continue;
                if (containers.some(c => c.contains(el) || el.contains(c))) continue;
                containers.push(el);
            }
            let acted = 0;
            for (const box of containers) {
                let clicked = false;
                const closeCands = Array.from(box.querySelectorAll(
                    'button, a, span, div, i, svg, p'
                )).filter(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width <= 0 || r.height <= 0 || r.width > 90 || r.height > 90) return false;
                    const cls = (typeof el.className === 'string' ? el.className : (el.className && el.className.baseVal) || '');
                    const attr = ((el.id || '') + ' ' + cls + ' ' +
                        (el.getAttribute('aria-label') || '') + ' ' +
                        (el.getAttribute('title') || '') + ' ' +
                        (el.getAttribute('data-testid') || '')).toLowerCase();
                    const txt = (el.innerText || '').trim();
                    if (/close|dismiss|cross/.test(attr)) return true;
                    if (/^(x|\\u00d7|\\u2715|\\u2716|\\u2573)$/i.test(txt)) return true;
                    return false;
                });
                closeCands.sort((a, b) => {
                    const ra = a.getBoundingClientRect();
                    const rb = b.getBoundingClientRect();
                    return (ra.width * ra.height) - (rb.width * rb.height);
                });
                if (closeCands.length) {
                    try {
                        closeCands[0].click();
                        clicked = true;
                    } catch (e) {}
                }
                if (!clicked || isVisible(box)) {
                    try {
                        box.style.setProperty('display', 'none', 'important');
                        box.style.setProperty('visibility', 'hidden', 'important');
                        box.style.setProperty('opacity', '0', 'important');
                        box.style.setProperty('pointer-events', 'none', 'important');
                    } catch (e) {}
                }
                acted += 1;
            }
            return acted;
        }""",
        {"targetDomId": target_dom_id},
    )
    return int(res or 0)
  except Exception:
    return 0


def close_minitv_player(page):
  """Close the sticky mini-TV video player shown on TOI / NBT pages."""
  closed = 0
  close_selectors = [
      "#minitv_close_btn",
      "#outer_minitv_container .minitv_close button",
      "#outer_minitv_container .minitv_close",
      "#outer_minitv_container .close_icon",
      ".mini-tv-sticky .close_icon",
      ".minitv_close",
  ]
  for sel in close_selectors:
    try:
      loc = page.locator(sel)
      if loc.count() > 0 and loc.first.is_visible(timeout=300):
        try:
          loc.first.click(timeout=1200)
        except Exception:
          page.evaluate(
              "(s) => { const el = document.querySelector(s); if (el) el.click(); }",
              sel,
          )
        closed += 1
        page.wait_for_timeout(600)
        break
    except Exception:
      pass

  still_visible_js = """() => {
      const el = document.querySelector('#outer_minitv_container, .mini-tv-sticky');
      if (!el) return false;
      const r = el.getBoundingClientRect();
      const st = getComputedStyle(el);
      return (
          r.width > 0 && r.height > 0 &&
          st.display !== 'none' && st.visibility !== 'hidden'
      );
  }"""
  try:
    if page.evaluate(still_visible_js):
      page.evaluate(
          """() => {
              try {
                  if (
                      window.LangPlayer &&
                      typeof window.LangPlayer.destroyMinitv === 'function'
                  ) {
                      window.LangPlayer.destroyMinitv();
                      return;
                  }
              } catch (e) {}
              const btn = document.querySelector(
                  "#minitv_close_btn, .minitv_close .close_icon, .minitv_close, #outer_minitv_container .close_icon"
              );
              if (btn) btn.click();
          }"""
      )
      page.wait_for_timeout(500)
      if page.evaluate(still_visible_js):
        page.evaluate(
            """() => {
                const el = document.querySelector('#outer_minitv_container, .mini-tv-sticky');
                if (el) el.remove();
            }"""
        )
        closed += 1
        page.wait_for_timeout(300)
  except Exception:
    pass
  return closed


def close_blocking_ad_overlays(page, target_dom_id=None):
  """Dismiss expandos/billboards, mini-TV and site popups before capture."""
  closed = 0
  try:
    closed += close_billboard_expando(page)
  except Exception:
    pass
  try:
    closed += close_minitv_player(page)
  except Exception:
    pass
  try:
    closed += close_floating_popups(page, target_dom_id=target_dom_id)
  except Exception:
    pass
  if closed:
    page.wait_for_timeout(700)
  return closed


def bypass_et_interstitial(page, status_box=None, dev="Web"):
  for _ in range(5):
    curr_url = page.url.lower()
    has_skip_text = False
    try:
      has_skip_text = (
          page.locator("text=/Click here to go to/i").first.is_visible(
              timeout=800
          )
      )
    except:
      pass

    if "defaultinterstitial" in curr_url or has_skip_text:
      clicked = False
      for sel in [
          "a:has-text('Click here to go to')",
          "text=/Click here to go to/i",
          "a[href*='economictimes.indiatimes.com']:not([href*='interstitial'])",
          ".skip-btn",
          "#skip_btn",
      ]:
        try:
          loc = page.locator(sel).first
          if loc.is_visible(timeout=800):
            loc.click(force=True, timeout=2000)
            clicked = True
            break
        except:
          pass

      if not clicked:
        page.evaluate(
            """() => {
                const links = Array.from(document.querySelectorAll('a'));
                const skip = links.find(a => a.innerText && a.innerText.toLowerCase().includes('click here to go to'));
                if (skip) { skip.click(); return; }
                if (typeof redirectUrl !== 'undefined' && redirectUrl) { window.location.href = redirectUrl; return; }
                window.location.href = 'https://economictimes.indiatimes.com/';
            }"""
        )
      page.wait_for_timeout(3500)
    else:
      break


def wait_for_ad_creative_loaded(page, dom_id, max_wait_ms=10000):
  waited = 0
  step = 500
  while waited < max_wait_ms:
    is_fully_loaded = page.evaluate(
        """(targetId) => {
            const el = document.getElementById(targetId);
            if (!el) return false;
            const rect = el.getBoundingClientRect();
            if (rect.width < 80 || rect.height < 40) return false;

            const iframe = el.querySelector('iframe');
            if (iframe) {
                const iRect = iframe.getBoundingClientRect();
                if (iRect.width < 80 || iRect.height < 40) return false;
                try {
                    const idoc = iframe.contentDocument || iframe.contentWindow.document;
                    if (idoc && idoc.readyState === 'complete' && idoc.body && idoc.body.innerHTML.trim().length > 30) {
                        return true;
                    }
                } catch (e) {
                    return true;
                }
            }
            const img = el.querySelector('img');
            if (img && img.complete && img.naturalWidth > 40) return true;

            const canvas = el.querySelector('canvas');
            if (canvas && canvas.width > 40) return true;

            return false;
        }""",
        dom_id,
    )
    if is_fully_loaded:
      page.wait_for_timeout(2200)
      return True
    page.wait_for_timeout(step)
    waited += step
  return False


# ================= 5A. PREVIEW URL BATCH ENGINE (GOVT & STANDARD/BULK) =================
def install_toi_document_route(page):
  """Bypass TOI's Akamai 403 for the main HTML document.

  Headless Chromium gets "403 Access Denied" from timesofindia.indiatimes.com
  even though the same URL returns 200 to a plain HTTP client. Fetch only the
  document HTML via urllib and let the browser load all scripts/ads normally,
  so the GAM preview and live ad slots still render inside Chromium.
  """
  chrome_headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
      ),
      "Accept": (
          "text/html,application/xhtml+xml,application/xml;q=0.9,"
          "image/avif,image/webp,*/*;q=0.8"
      ),
      "Accept-Language": "en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7",
  }

  def _handle_route(route):
    req = route.request
    if (
        req.resource_type == "document"
        and "timesofindia.indiatimes.com" in req.url.lower()
    ):
      try:
        http_req = urllib.request.Request(req.url, headers=chrome_headers)
        with urllib.request.urlopen(http_req, timeout=30) as resp:
          body = resp.read()
          route.fulfill(
              status=200,
              content_type="text/html; charset=utf-8",
              body=body,
          )
          return
      except Exception:
        pass
    route.continue_()

  page.route("**/*", _handle_route)


def run_multi_preview_batch(
    batch_items,
    max_retries,
    highlight_ad,
    add_browser_frame,
    gdrive_enabled,
    sa_json_path,
    root_folder_id,
    category_folder,
    proxy_server,
    geo_label,
    skip_visual_dups=False,
    status_box=None,
    progress_bar=None,
):
  all_results = []
  dev = "Web"
  d_tag = get_live_date_tag()
  save_folder = get_local_save_folder(category_folder, d_tag)

  processed_url_unit_pairs = set()

  with sync_playwright() as p:
    launch_kwargs = {
        "headless": True,
        "args": [
            "--disable-blink-features=AutomationControlled",
            "--disable-http2",
            "--no-sandbox",
            "--disable-dev-shm-usage",
        ],
    }
    if proxy_server:
      launch_kwargs["proxy"] = {"server": proxy_server}

    browser = p.chromium.launch(**launch_kwargs)
    total_jobs = len(batch_items)

    for job_idx, item in enumerate(batch_items, start=1):
      campaign_name = item["campaign"]
      preview_url = item["url"].strip()
      target_keywords = item["units"]

      unique_kws_for_url = []
      for kw in target_keywords:
        pair_key = (preview_url, clean_innovation_tag(kw).lower())
        if pair_key not in processed_url_unit_pairs:
          processed_url_unit_pairs.add(pair_key)
          unique_kws_for_url.append(kw)

      if not unique_kws_for_url:
        if progress_bar:
          progress_bar.progress(job_idx / total_jobs)
        continue

      context = browser.new_context(
          viewport={"width": 1366, "height": 634},
          user_agent=(
              "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
              " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
          ),
          extra_http_headers={
              "Accept-Language": "en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7",
          },
      )
      page = context.new_page()
      if "timesofindia.indiatimes.com" in preview_url.lower():
        install_toi_document_route(page)
      pending_kws = list(unique_kws_for_url)
      all_seen_units = []
      captured_dom_ids_this_page = set()

      for attempt in range(1, max_retries + 1):
        if not pending_kws:
          break

        try:
          cap_now = sum(
              1 for r in all_results if r["Status"] == "VERIFIED_CAPTURED"
          )
          dup_now = sum(
              1 for r in all_results if "SKIPPED_DUPLICATE" in r["Status"]
          )
          render_live_telemetry_card(
              status_box,
              job_idx,
              total_jobs,
              campaign_name,
              attempt,
              max_retries,
              1,
              "Initializing Preview Session",
              f"Destination: AdSanity_PoE_Reports / {category_folder} / {d_tag}",
              cap_now,
              dup_now,
          )

          page.goto(preview_url, wait_until="domcontentloaded", timeout=45000)
          page.wait_for_timeout(3500)

          wants_int = any(
              normalize_kw(clean_innovation_tag(k))
              in ("int", "interstitial", "intinterstitial")
              for k in pending_kws
          )
          if not wants_int:
            bypass_et_interstitial(page, status_box=status_box, dev=dev)
          dismiss_popups(page)

          # Ad expandos / late-filling banners (e.g. ET leaderboard expando)
          # push page content down after load. Wait 20s so the final layout
          # settles before locating the target slot and taking the screenshot.
          page.wait_for_timeout(20000)
          dismiss_popups(page)
          close_blocking_ad_overlays(page)
          dismiss_popups(page)
          page.wait_for_timeout(700)

          def scan_slots():
            return page.evaluate(
                """() => {
                    const found = [];
                    if (window.googletag && googletag.pubads) {
                        const slots = googletag.pubads().getSlots();
                        for (const slot of slots) {
                            const unitPath = String(slot.getAdUnitPath() || "");
                            const domId = String(slot.getSlotElementId() || "");
                            const el = document.getElementById(domId);
                            let hasCreative = false;
                            if (el) {
                                const iframe = el.querySelector('iframe');
                                hasCreative = el.offsetHeight > 35 && el.offsetWidth > 60 && (iframe || el.innerHTML.trim().length > 25);
                            }
                            found.push({ unitPath, domId, hasCreative, isOverlay: false });
                        }
                    }
                    const divs = Array.from(document.querySelectorAll(
                        "div[id*='div-gpt-ad'], div[id*='mrec'], div[id*='MREC'], div[id*='lb'], div[id*='LB'], div[id*='leaderboard'], div[id*='cube'], div[id*='CUBE'], div[id*='skin'], div[id*='SKIN'], div[id*='gutter'], div[id*='int'], div[id*='INT'], div[id*='interstitial'], div[class*='cube'], div[class*='skin']"
                    ));
                    for (const el of divs) {
                        const idStr = el.id || el.className || "";
                        if (!idStr) continue;
                        if (!found.some(f => f.domId === el.id && el.id !== "")) {
                            const iframe = el.querySelector('iframe');
                            const hasCreative = el.offsetHeight > 35 && el.offsetWidth > 60 && (iframe || el.innerHTML.trim().length > 25);
                            const st = window.getComputedStyle(el);
                            const isOverlay = (st.position === 'fixed' || st.position === 'absolute') && (el.offsetWidth > 500 && el.offsetHeight > 400);
                            if (!el.id) {
                                el.id = "adsnap_auto_" + found.length;
                            }
                            found.push({ unitPath: String(idStr), domId: el.id, hasCreative, isOverlay });
                        }
                    }
                    return found;
                }"""
            )

          page.wait_for_timeout(3000)

          def is_unit_ready(slots_list, kw):
            return any(
                s["hasCreative"]
                and matches_target_unit(s["unitPath"], s["domId"], kw)
                for s in slots_list
            )

          max_scroll_steps = 30
          rendered_slots = scan_slots()
          top_view_only = all(
              normalize_kw(clean_innovation_tag(k)) in ("atf", "mrec1")
              for k in pending_kws
          )

          if top_view_only:
            # ATF / MREC_1 are page-level slots visible on initial load.
            # Do not scroll down searching; just poll in place for the creative.
            for _ in range(4):
              if all(is_unit_ready(rendered_slots, k) for k in pending_kws):
                break
              page.wait_for_timeout(1500)
              rendered_slots = scan_slots()
          else:
            for s_idx in range(max_scroll_steps):
              if all(is_unit_ready(rendered_slots, k) for k in pending_kws):
                break

              page.evaluate(
                  """() => {
                      document.documentElement.style.setProperty('overflow', 'auto', 'important');
                      document.body.style.setProperty('overflow', 'auto', 'important');
                      window.scrollBy(0, 650);
                  }"""
              )
              page.mouse.wheel(0, 650)
              page.wait_for_timeout(1800)

              scroll_metrics = page.evaluate(
                  """() => ({
                      scrollY: Math.round(window.scrollY || document.documentElement.scrollTop || 0),
                      clientH: document.documentElement.clientHeight,
                      totalH: Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)
                  })"""
              )
              rendered_slots = scan_slots()

              render_live_telemetry_card(
                  status_box,
                  job_idx,
                  total_jobs,
                  campaign_name,
                  attempt,
                  max_retries,
                  2,
                  "Scanning Ad Inventory",
                  (
                      f"Scroll depth {scroll_metrics['scrollY']}px /"
                      f" {scroll_metrics['totalH']}px • Target slots:"
                      f" {', '.join(pending_kws)}"
                  ),
                  cap_now,
                  dup_now,
              )

              if (
                  scroll_metrics["scrollY"] + scroll_metrics["clientH"]
                  >= scroll_metrics["totalH"] - 15
              ):
                page.wait_for_timeout(2500)
                rendered_slots = scan_slots()
                break

          all_seen_units = [
              s["unitPath"] or s["domId"]
              for s in rendered_slots
              if s["unitPath"] or s["domId"]
          ]
          landed_url = clean_display_url(page.url)
          page_title = page.title()
          website_tag = extract_website_tag(landed_url)

          still_missing = []
          for kw in pending_kws:
            clean_kw_tag = clean_innovation_tag(kw)
            kw_norm = normalize_kw(clean_kw_tag)
            matched_slot = None
            for slot in rendered_slots:
              if not slot["hasCreative"]:
                continue
              if slot["domId"] in captured_dom_ids_this_page:
                continue
              if matches_target_unit(slot["unitPath"], slot["domId"], kw):
                matched_slot = slot
                break

            if matched_slot:
              captured_dom_ids_this_page.add(matched_slot["domId"])
              is_special_floating = (
                  kw_norm in ("int", "interstitial", "intinterstitial")
                  or "cube" in kw_norm
                  or "skin" in kw_norm
                  or matched_slot.get("isOverlay", False)
              )

              is_top_view_slot = kw_norm in ("atf", "mrec1")
              page.evaluate(
                  """({ targetDomId, shouldHighlight, isSpecial, isTopView }) => {
                      document.querySelectorAll("div[id^='div-gpt-ad']").forEach(d => {
                          d.style.outline = "none";
                      });
                      const el = document.getElementById(targetDomId);
                      if (el) {
                          if (isTopView) {
                              // Keep ATF at top; for MREC_1 scroll only the minimum
                              // needed so the full 300x250 creative is visible.
                              const rect = el.getBoundingClientRect();
                              const vh = window.innerHeight || document.documentElement.clientHeight || 634;
                              const margin = 14;
                              let delta = 0;
                              if (rect.bottom > vh - margin) {
                                  delta = rect.bottom - (vh - margin);
                              } else if (rect.top < margin) {
                                  delta = rect.top - margin;
                              }
                              if (Math.abs(delta) > 1) {
                                  window.scrollBy(0, delta);
                              }
                          } else if (!isSpecial) {
                              el.scrollIntoView({ behavior: 'instant', block: 'center' });
                          } else {
                              window.scrollTo(0, 0);
                          }
                          if (shouldHighlight) {
                              el.style.outline = "4px solid #FF0033";
                              el.style.outlineOffset = "2px";
                          }
                      }
                  }""",
                  {
                      "targetDomId": matched_slot["domId"],
                      "shouldHighlight": highlight_ad,
                      "isSpecial": is_special_floating,
                      "isTopView": is_top_view_slot,
                  },
              )
              if is_top_view_slot:
                page.wait_for_timeout(600)

              render_live_telemetry_card(
                  status_box,
                  job_idx,
                  total_jobs,
                  campaign_name,
                  attempt,
                  max_retries,
                  3,
                  f"Rendering Slot [{clean_kw_tag}]",
                  "Waiting for ad iframe/creative to stabilize before capture...",
                  cap_now,
                  dup_now,
              )
              wait_for_ad_creative_loaded(
                  page, matched_slot["domId"], max_wait_ms=10000
              )

              # Re-check overlays right before capture (expando / mini-TV /
              # coachmark can appear/re-open late), then re-fit the target.
              try:
                dismiss_popups(page)
                close_blocking_ad_overlays(page, target_dom_id=matched_slot["domId"])
                page.wait_for_timeout(500)
              except Exception:
                pass

              if is_top_view_slot:
                # Re-fit ATF / MREC_1 right before capture in case an expando
                # or late creative changed the page layout during the wait.
                page.evaluate(
                    """({ targetDomId, margin }) => {
                        const el = document.getElementById(targetDomId);
                        if (!el) return;
                        const rect = el.getBoundingClientRect();
                        const vh = window.innerHeight || document.documentElement.clientHeight || 634;
                        let delta = 0;
                        if (rect.bottom > vh - margin) {
                            delta = rect.bottom - (vh - margin);
                        } else if (rect.top < margin) {
                            delta = rect.top - margin;
                        }
                        if (Math.abs(delta) > 1) {
                            window.scrollBy(0, delta);
                        }
                    }""",
                    {"targetDomId": matched_slot["domId"], "margin": 14},
                )
                page.wait_for_timeout(600)

              try:
                page.keyboard.press("Escape")
                page.mouse.move(2, 2)
                page.wait_for_timeout(400)
              except Exception:
                pass

              # Final late-overlay pass immediately before the screenshot:
              # expandos/popups can re-open after the wait or scroll above.
              try:
                late_closed = close_blocking_ad_overlays(
                    page, target_dom_id=matched_slot["domId"]
                )
                if late_closed:
                  page.wait_for_timeout(300)
                  if is_top_view_slot:
                    page.evaluate(
                        """({ targetDomId, margin }) => {
                            const el = document.getElementById(targetDomId);
                            if (!el) return;
                            const rect = el.getBoundingClientRect();
                            const vh = window.innerHeight || document.documentElement.clientHeight || 634;
                            let delta = 0;
                            if (rect.bottom > vh - margin) {
                                delta = rect.bottom - (vh - margin);
                            } else if (rect.top < margin) {
                                delta = rect.top - margin;
                            }
                            if (Math.abs(delta) > 1) {
                                window.scrollBy(0, delta);
                            }
                        }""",
                        {"targetDomId": matched_slot["domId"], "margin": 14},
                    )
                    page.wait_for_timeout(300)
                page.keyboard.press("Escape")
                page.mouse.move(2, 2)
                page.wait_for_timeout(150)
              except Exception:
                pass

              ts_human = datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST")
              filename_site = item.get("site") or website_tag
              filepath = build_standard_filename(
                  save_folder,
                  filename_site,
                  clean_kw_tag,
                  ext="png",
                  date_tag=d_tag,
                  expresso_id=item.get("expresso_id"),
                  creative_size=item.get("creative_size"),
              )

              page.screenshot(path=filepath, full_page=False)

              if add_browser_frame:
                apply_chrome_incognito_and_taskbar(
                    filepath, page.url, page_title
                )

              if skip_visual_dups:
                is_dup, dup_of = is_duplicate_in_folder(
                    filepath, save_folder, threshold=6
                )
                if is_dup:
                  try:
                    os.remove(filepath)
                  except Exception:
                    pass
                  all_results.append({
                      "Campaign": campaign_name,
                      "Device": f"{website_tag} ({clean_kw_tag})",
                      "Base_Device": "Web",
                      "Target_Unit": clean_kw_tag,
                      "Raw_Preview_URL": preview_url,
                      "Geo": geo_label,
                      "URL": landed_url,
                      "Status": f"SKIPPED_DUPLICATE (Identical to {dup_of})",
                      "Matched_Info": f"[{clean_kw_tag}] Duplicate prevented",
                      "Attempt": attempt,
                      "Timestamp": ts_human,
                      "File": None,
                      "Drive_Link": None,
                      "Drive_Error": None,
                  })
                  continue

              drive_link = None
              drive_err = None
              if gdrive_enabled:
                render_live_telemetry_card(
                    status_box,
                    job_idx,
                    total_jobs,
                    campaign_name,
                    attempt,
                    max_retries,
                    4,
                    "Syncing Proof to Google Drive",
                    (
                        f"Uploading {os.path.basename(filepath)} →"
                        f" {category_folder} / {d_tag}..."
                    ),
                    cap_now + 1,
                    dup_now,
                )
                drive_link, drive_err = upload_file_to_daily_drive_folder(
                    filepath,
                    sa_json_path,
                    root_folder_id,
                    category_folder=category_folder,
                    custom_date_tag=d_tag,
                )

              unit_label = matched_slot["unitPath"] or clean_kw_tag
              all_results.append({
                  "Campaign": campaign_name,
                  "Device": f"{website_tag} ({clean_kw_tag})",
                  "Base_Device": "Web",
                  "Target_Unit": clean_kw_tag,
                  "Raw_Preview_URL": preview_url,
                  "Geo": geo_label,
                  "URL": landed_url,
                  "Status": "VERIFIED_CAPTURED",
                  "Matched_Info": f"[{clean_kw_tag}] {unit_label}",
                  "Attempt": attempt,
                  "Timestamp": ts_human,
                  "File": filepath,
                  "Drive_Link": drive_link,
                  "Drive_Error": drive_err,
              })
            else:
              still_missing.append(kw)

          pending_kws = still_missing

        except Exception as e:
          if attempt == max_retries:
            for kw in pending_kws:
              clean_kw_tag = clean_innovation_tag(kw)
              all_results.append({
                  "Campaign": campaign_name,
                  "Device": f"URL #{job_idx} ({clean_kw_tag})",
                  "Base_Device": "Web",
                  "Target_Unit": clean_kw_tag,
                  "Raw_Preview_URL": preview_url,
                  "Geo": geo_label,
                  "URL": clean_display_url(preview_url),
                  "Status": f"ERROR: {str(e)[:55]}",
                  "Matched_Info": "-",
                  "Attempt": attempt,
                  "Timestamp": datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST"),
                  "File": None,
                  "Drive_Link": None,
                  "Drive_Error": None,
              })
            pending_kws = []

      for kw in pending_kws:
        clean_kw_tag = clean_innovation_tag(kw)
        all_results.append({
            "Campaign": campaign_name,
            "Device": f"URL #{job_idx} ({clean_kw_tag})",
            "Base_Device": "Web",
            "Target_Unit": clean_kw_tag,
            "Raw_Preview_URL": preview_url,
            "Geo": geo_label,
            "URL": clean_display_url(preview_url),
            "Status": f"'{clean_kw_tag}' not rendered in {max_retries} tries",
            "Matched_Info": f"Seen Slots: {all_seen_units[:8]}",
            "Attempt": max_retries,
            "Timestamp": datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST"),
            "File": None,
            "Drive_Link": None,
            "Drive_Error": None,
        })

      context.close()
      if progress_bar:
        progress_bar.progress(job_idx / total_jobs)

    browser.close()

  first_camp = batch_items[0]["campaign"] if batch_items else "PoE_Batch"
  safe_batch_name = "".join(
      c if c.isalnum() or c in ("_", "-") else "_" for c in first_camp
  )
  pdf_path = generate_client_pdf_deck(
      safe_batch_name, all_results, save_folder, date_tag=d_tag
  )
  if pdf_path and gdrive_enabled:
    upload_file_to_daily_drive_folder(
        pdf_path,
        sa_json_path,
        root_folder_id,
        category_folder=category_folder,
        custom_date_tag=d_tag,
    )

  return all_results, save_folder, pdf_path


# ================= 5B. CPD SPONSORSHIP-ONLY LIVE ARTICLE CAPTURE ENGINE =================
def run_cpd_sponsorship_batch(
    article_rows,
    max_retries,
    highlight_ad,
    add_browser_frame,
    gdrive_enabled,
    sa_json_path,
    root_folder_id,
    category_folder,
    proxy_server,
    geo_label,
    skip_visual_dups=False,
    status_box=None,
    progress_bar=None,
):
  all_results = []
  d_tag = get_live_date_tag()
  save_folder = get_local_save_folder(category_folder, d_tag)

  with sync_playwright() as p:
    launch_kwargs = {
        "headless": True,
        "args": [
            "--disable-blink-features=AutomationControlled",
            "--disable-http2",
            "--no-sandbox",
            "--disable-dev-shm-usage",
        ],
    }
    if proxy_server:
      launch_kwargs["proxy"] = {"server": proxy_server}

    browser = p.chromium.launch(**launch_kwargs)
    total_jobs = len(article_rows)

    for job_idx, item in enumerate(article_rows, start=1):
      section_name = item.get("section", f"CPD_URL_{job_idx}")
      article_url = item["url"].strip()

      context = browser.new_context(
          viewport={"width": 1366, "height": 634},
          user_agent=(
              "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
              " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
          ),
      )
      page = context.new_page()
      captured_any_sponsorship = False

      for attempt in range(1, max_retries + 1):
        try:
          cap_now = sum(
              1 for r in all_results if r["Status"] == "VERIFIED_CAPTURED"
          )
          dup_now = sum(
              1 for r in all_results if "SKIPPED_DUPLICATE" in r["Status"]
          )
          render_live_telemetry_card(
              status_box,
              job_idx,
              total_jobs,
              section_name,
              attempt,
              max_retries,
              1,
              "Opening Live Publisher Page",
              f"Destination: AdSanity_PoE_Reports / {category_folder} / {d_tag}",
              cap_now,
              dup_now,
          )

          page.goto(article_url, wait_until="domcontentloaded", timeout=45000)
          page.wait_for_timeout(3500)
          bypass_et_interstitial(page, status_box=status_box, dev="Web")
          dismiss_popups(page)

          render_live_telemetry_card(
              status_box,
              job_idx,
              total_jobs,
              section_name,
              attempt,
              max_retries,
              2,
              "Verifying GAM LineItemType == SPONSORSHIP",
              "Querying GAM LineItemService to filter out non-CPD ads...",
              cap_now,
              dup_now,
          )

          for sy in [500, 1100, 1700, 2300]:
            page.evaluate(f"window.scrollTo(0, {sy})")
            page.wait_for_timeout(1200)
          page.evaluate("window.scrollTo(0, 0)")
          page.wait_for_timeout(1500)

          rendered_gpt_slots = page.evaluate(
              """() => {
                  const out = [];
                  if (window.googletag && googletag.pubads) {
                      for (const slot of googletag.pubads().getSlots()) {
                          const resp = slot.getResponseInformation();
                          const domId = String(slot.getSlotElementId() || "");
                          const unitPath = String(slot.getAdUnitPath() || "");
                          const el = document.getElementById(domId);
                          if (resp && resp.lineItemId && el && el.offsetHeight > 25 && el.offsetWidth > 60) {
                              out.push({
                                  domId: domId,
                                  unitPath: unitPath,
                                  lineItemId: String(resp.lineItemId)
                              });
                          }
                      }
                  }
                  return out;
              }"""
          )

          unique_li_ids = tuple(
              sorted({s["lineItemId"] for s in rendered_gpt_slots})
          )
          li_meta_map = get_line_item_types_by_ids(unique_li_ids)

          sponsorship_slots = [
              s
              for s in rendered_gpt_slots
              if li_meta_map.get(s["lineItemId"], {}).get("type")
              == "SPONSORSHIP"
          ]

          if sponsorship_slots:
            landed_url = clean_display_url(page.url)
            page_title = page.title()
            website_tag = extract_website_tag(landed_url)
            seen_li_on_page = set()

            for s_slot in sponsorship_slots:
              li_id = s_slot["lineItemId"]
              if li_id in seen_li_on_page:
                continue
              seen_li_on_page.add(li_id)

              li_info = li_meta_map[li_id]
              u_lower = (
                  f"{s_slot['unitPath']} {s_slot['domId']}".lower()
              )
              if "skin" in u_lower or "gutter" in u_lower:
                slot_tag = "CPD_SKIN"
              elif "cube" in u_lower:
                slot_tag = "CPD_Cube"
              elif "int" in u_lower or "interstitial" in u_lower:
                slot_tag = "CPD_INT"
              else:
                slot_tag = "CPD_SPONSORSHIP"

              render_live_telemetry_card(
                  status_box,
                  job_idx,
                  total_jobs,
                  section_name,
                  attempt,
                  max_retries,
                  3,
                  f"Capturing CPD Sponsorship ({slot_tag})",
                  f"Line Item: {li_info['name'][:40]} (ID: {li_id})",
                  cap_now,
                  dup_now,
              )

              page.evaluate(
                  """({ targetDomId, shouldHighlight }) => {
                      const el = document.getElementById(targetDomId);
                      if (el) {
                          el.scrollIntoView({ behavior: 'instant', block: 'center' });
                          if (shouldHighlight) {
                              el.style.outline = "4px solid #FF0033";
                              el.style.outlineOffset = "2px";
                          }
                      }
                  }""",
                  {
                      "targetDomId": s_slot["domId"],
                      "shouldHighlight": highlight_ad,
                  },
              )
              wait_for_ad_creative_loaded(
                  page, s_slot["domId"], max_wait_ms=9000
              )

              ts_human = datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST")
              filepath = build_standard_filename(
                  save_folder,
                  website_tag,
                  slot_tag,
                  ext="png",
                  date_tag=d_tag,
              )
              page.screenshot(path=filepath, full_page=False)

              if add_browser_frame:
                apply_chrome_incognito_and_taskbar(
                    filepath, page.url, page_title
                )

              if skip_visual_dups:
                is_dup, dup_of = is_duplicate_in_folder(
                    filepath, save_folder, threshold=6
                )
                if is_dup:
                  try:
                    os.remove(filepath)
                  except Exception:
                    pass
                  continue

              drive_link, drive_err = (None, None)
              if gdrive_enabled:
                render_live_telemetry_card(
                    status_box,
                    job_idx,
                    total_jobs,
                    section_name,
                    attempt,
                    max_retries,
                    4,
                    "Syncing CPD Proof to Google Drive",
                    (
                        f"Uploading {os.path.basename(filepath)} →"
                        f" {category_folder} / {d_tag}..."
                    ),
                    cap_now + 1,
                    dup_now,
                )
                drive_link, drive_err = upload_file_to_daily_drive_folder(
                    filepath,
                    sa_json_path,
                    root_folder_id,
                    category_folder=category_folder,
                    custom_date_tag=d_tag,
                )

              all_results.append({
                  "Campaign": f"{section_name} | {li_info['name'][:28]}",
                  "Device": f"{website_tag} ({slot_tag})",
                  "Base_Device": "Web",
                  "Target_Unit": slot_tag,
                  "Geo": geo_label,
                  "URL": landed_url,
                  "Status": "VERIFIED_CAPTURED",
                  "Matched_Info": (
                      f"SPONSORSHIP | LI: {li_id} | Order:"
                      f" {li_info['order_id']}"
                  ),
                  "Attempt": attempt,
                  "Timestamp": ts_human,
                  "File": filepath,
                  "Drive_Link": drive_link,
                  "Drive_Error": drive_err,
              })
              captured_any_sponsorship = True

            if captured_any_sponsorship:
              break

        except Exception as e:
          if attempt == max_retries:
            all_results.append({
                "Campaign": section_name,
                "Device": "Web (CPD Sponsorship)",
                "Base_Device": "Web",
                "Geo": geo_label,
                "URL": article_url,
                "Status": f"ERROR: {str(e)[:55]}",
                "Matched_Info": "-",
                "Attempt": attempt,
                "Timestamp": datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST"),
                "File": None,
                "Drive_Link": None,
                "Drive_Error": None,
            })

      if not captured_any_sponsorship:
        all_results.append({
            "Campaign": section_name,
            "Device": "Web (CPD Sponsorship)",
            "Base_Device": "Web",
            "Geo": geo_label,
            "URL": article_url,
            "Status": "SKIPPED (No SPONSORSHIP Line Item active on this URL)",
            "Matched_Info": "Only Standard/Programmatic ads found",
            "Attempt": max_retries,
            "Timestamp": datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST"),
            "File": None,
            "Drive_Link": None,
            "Drive_Error": None,
        })

      context.close()
      if progress_bar:
        progress_bar.progress(job_idx / total_jobs)

    browser.close()

  pdf_path = generate_client_pdf_deck(
      "CPD_Sponsorship_PoE", all_results, save_folder, date_tag=d_tag
  )
  if pdf_path and gdrive_enabled:
    upload_file_to_daily_drive_folder(
        pdf_path,
        sa_json_path,
        root_folder_id,
        category_folder=category_folder,
        custom_date_tag=d_tag,
    )

  return all_results, save_folder, pdf_path


# ================= 5C. ORDER ID LIVE CAPTURE ENGINE (CPD / STANDARD / BULK) =================
def run_order_capture(
    campaign_name,
    target_map,
    url,
    max_retries,
    full_page,
    highlight_ad,
    capture_btf_slots,
    add_browser_frame,
    gdrive_enabled,
    sa_json_path,
    root_folder_id,
    category_folder,
    proxy_server,
    geo_label,
    webhook_url,
    status_box=None,
):
  results = []
  dev = "Web"
  safe_campaign = "".join(
      c if c.isalnum() or c in ("_", "-") else "_" for c in campaign_name
  )
  d_tag = get_live_date_tag()
  save_folder = get_local_save_folder(category_folder, d_tag)
  website_tag = extract_website_tag(url)

  with sync_playwright() as p:
    launch_kwargs = {
        "headless": True,
        "args": [
            "--disable-blink-features=AutomationControlled",
            "--disable-http2",
            "--no-sandbox",
            "--disable-dev-shm-usage",
        ],
    }
    if proxy_server:
      launch_kwargs["proxy"] = {"server": proxy_server}

    browser = p.chromium.launch(**launch_kwargs)
    context = browser.new_context(
        viewport={"width": 1366, "height": 634},
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
    )
    page = context.new_page()
    captured_for_device = False

    for attempt in range(1, max_retries + 1):
      render_live_telemetry_card(
          status_box,
          1,
          1,
          campaign_name,
          attempt,
          max_retries,
          1,
          "Scanning Live Order Delivery",
          f"Destination: AdSanity_PoE_Reports / {category_folder} / {d_tag}",
          0,
          0,
      )

      detected_ads = {}

      def intercept_gam(response):
        if "doubleclick.net/gampad/ads" in response.url:
          headers = response.headers
          raw_li = headers.get("google-lineitem-id", "")
          raw_cr = headers.get("google-creative-id", "N/A")
          li_list = [x.strip() for x in str(raw_li).split(",") if x.strip()]
          cr_list = [x.strip() for x in str(raw_cr).split(",") if x.strip()]
          for idx, single_li in enumerate(li_list):
            cr_val = cr_list[idx] if idx < len(cr_list) else "N/A"
            detected_ads[single_li] = cr_val

      page.on("response", intercept_gam)

      try:
        page.goto(url, wait_until="domcontentloaded", timeout=45000)
        page.wait_for_timeout(3500)
        bypass_et_interstitial(page, status_box=status_box, dev=dev)
        dismiss_popups(page)

        for scroll_y in [500, 1100, 1700, 2400, 3200]:
          page.evaluate(f"window.scrollTo(0, {scroll_y})")
          page.wait_for_timeout(1300)

        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(2000)

        matched_lis = [
            li_id for li_id in target_map.keys() if li_id in detected_ads
        ]

        if matched_lis:
          target_li_set = list(matched_lis)

          slot_positions = page.evaluate(
              """({ targetLis, shouldHighlight }) => {
                  const foundSlots = [];
                  if (window.googletag && googletag.pubads) {
                      const slots = googletag.pubads().getSlots();
                      for (const slot of slots) {
                          const resp = slot.getResponseInformation();
                          if (resp && targetLis.includes(String(resp.lineItemId))) {
                              const domId = slot.getSlotElementId();
                              const el = document.getElementById(domId);
                              if (el && el.offsetHeight > 20) {
                                  if (shouldHighlight) {
                                      el.style.outline = "4px solid #FF0033";
                                      el.style.outlineOffset = "2px";
                                  }
                                  const rect = el.getBoundingClientRect();
                                  const absTop = rect.top + window.scrollY;
                                  foundSlots.push({
                                      domId: domId,
                                      unitPath: String(slot.getAdUnitPath() || ""),
                                      lineItemId: String(resp.lineItemId),
                                      absTop: Math.round(absTop),
                                      isBTF: absTop > 750
                                  });
                              }
                          }
                      }
                  }
                  return foundSlots;
              }""",
              {"targetLis": target_li_set, "shouldHighlight": highlight_ad},
          )

          page.evaluate("window.scrollTo(0, 0)")
          if slot_positions:
            wait_for_ad_creative_loaded(
                page, slot_positions[0]["domId"], max_wait_ms=8000
            )
          else:
            page.wait_for_timeout(2000)

          primary_li = matched_lis[0]
          p_info = target_map[primary_li]
          ts_human = datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST")
          clean_u = clean_display_url(page.url)
          page_title = page.title()

          atf_tag = p_info["type"]
          for s in slot_positions:
            u_str = f"{s.get('unitPath', '')} {s.get('domId', '')}".lower()
            if "interstitial" in u_str or "_int" in u_str or "/int" in u_str:
              atf_tag = "INT"
              break
            elif "cube" in u_str:
              atf_tag = "Cube"
              break
            elif ("skin" in u_str or "gutter" in u_str) and "rhs" in u_str:
              atf_tag = "SKIN_RHS"
              break
            elif ("skin" in u_str or "gutter" in u_str) and "lhs" in u_str:
              atf_tag = "SKIN_LHS"
              break

          atf_path = build_standard_filename(
              save_folder, website_tag, atf_tag, ext="png", date_tag=d_tag
          )
          atf_label = (
              f"{p_info['type']} | Order: {p_info['order_id']} | LI:"
              f" {primary_li} | {p_info['name'][:20]}"
          )

          page.screenshot(path=atf_path, full_page=full_page)
          if add_browser_frame and not full_page:
            apply_chrome_incognito_and_taskbar(atf_path, page.url, page_title)

          d_link, d_err = (None, None)
          if gdrive_enabled:
            d_link, d_err = upload_file_to_daily_drive_folder(
                atf_path,
                sa_json_path,
                root_folder_id,
                category_folder=category_folder,
                custom_date_tag=d_tag,
            )

          results.append({
              "Campaign": campaign_name,
              "Device": f"{website_tag} ({atf_tag})",
              "Base_Device": "Web",
              "Geo": geo_label,
              "URL": clean_u,
              "Status": "VERIFIED_CAPTURED",
              "Matched_Info": atf_label,
              "Attempt": attempt,
              "Timestamp": ts_human,
              "File": atf_path,
              "Drive_Link": d_link,
              "Drive_Error": d_err,
          })

          if capture_btf_slots and not full_page:
            btf_slots = [s for s in slot_positions if s["isBTF"]]
            if btf_slots:
              for slot in btf_slots[:2]:
                page.evaluate(
                    f"document.getElementById('{slot['domId']}').scrollIntoView({{behavior:"
                    " 'instant', block: 'center'})"
                )
                wait_for_ad_creative_loaded(
                    page, slot["domId"], max_wait_ms=8000
                )

                b_li = slot["lineItemId"]
                b_info = target_map.get(b_li, p_info)
                btf_path = build_standard_filename(
                    save_folder,
                    website_tag,
                    f"{b_info['type']}_BTF",
                    ext="png",
                    date_tag=d_tag,
                )
                btf_label = (
                    f"{b_info['type']} | Slot: {slot['domId']} | LI: {b_li} |"
                    f" {b_info['name'][:18]}"
                )

                page.screenshot(path=btf_path, full_page=False)
                if add_browser_frame:
                  apply_chrome_incognito_and_taskbar(
                      btf_path, page.url, page_title
                  )

                bd_link, bd_err = (None, None)
                if gdrive_enabled:
                  bd_link, bd_err = upload_file_to_daily_drive_folder(
                      btf_path,
                      sa_json_path,
                      root_folder_id,
                      category_folder=category_folder,
                      custom_date_tag=d_tag,
                  )

                results.append({
                    "Campaign": campaign_name,
                    "Device": f"{website_tag} (BTF: {slot['domId']})",
                    "Base_Device": "Web",
                    "Geo": geo_label,
                    "URL": clean_u,
                    "Status": "VERIFIED_CAPTURED",
                    "Matched_Info": btf_label,
                    "Attempt": attempt,
                    "Timestamp": ts_human,
                    "File": btf_path,
                    "Drive_Link": bd_link,
                    "Drive_Error": bd_err,
                })

          captured_for_device = True
          break

      except Exception as e:
        if attempt == max_retries:
          results.append({
              "Campaign": campaign_name,
              "Device": "Web",
              "Base_Device": "Web",
              "Geo": geo_label,
              "URL": clean_display_url(url),
              "Status": f"ERROR: {str(e)[:60]}",
              "Matched_Info": "-",
              "Attempt": attempt,
              "Timestamp": datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST"),
              "File": None,
              "Drive_Link": None,
              "Drive_Error": None,
          })

    if not captured_for_device and not results:
      fail_msg = (
          f"🚨 Under-Delivery Alert: '{campaign_name}' (Web | {geo_label}) did"
          f" NOT serve target Order ad on {url} after {max_retries} attempts."
      )
      send_failure_alert(webhook_url, fail_msg)
      results.append({
          "Campaign": campaign_name,
          "Device": "Web",
          "Base_Device": "Web",
          "Geo": geo_label,
          "URL": clean_display_url(url),
          "Status": f"NOT_FOUND (0 match in {max_retries} tries)",
          "Matched_Info": f"Expected LIs: {list(target_map.keys())}",
          "Attempt": max_retries,
          "Timestamp": datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST"),
          "File": None,
          "Drive_Link": None,
          "Drive_Error": None,
      })

    context.close()
    browser.close()

  pdf_path = generate_client_pdf_deck(
      safe_campaign, results, save_folder, date_tag=d_tag
  )
  if pdf_path and gdrive_enabled:
    upload_file_to_daily_drive_folder(
        pdf_path,
        sa_json_path,
        root_folder_id,
        category_folder=category_folder,
        custom_date_tag=d_tag,
    )

  return results, save_folder, pdf_path


if __name__ == "__main__":
  # ================= 6. AGENCY STUDIO UI (3 CLEAN WORKFLOWS) =================
  if "last_results" not in st.session_state:
    st.session_state["last_results"] = None
  if "last_folder" not in st.session_state:
    st.session_state["last_folder"] = ""
  if "last_pdf" not in st.session_state:
    st.session_state["last_pdf"] = None
  if "last_batch_items" not in st.session_state:
    st.session_state["last_batch_items"] = []
  if "last_category_folder" not in st.session_state:
    st.session_state["last_category_folder"] = DRIVE_FOLDER_GOVT
  if "govt_loaded_df" not in st.session_state:
    st.session_state["govt_loaded_df"] = None
  if "govt_loaded_tab" not in st.session_state:
    st.session_state["govt_loaded_tab"] = ""
  if "cpd_loaded_df" not in st.session_state:
    st.session_state["cpd_loaded_df"] = None

  LIVE_DATE_NOW = get_live_date_tag()

  with st.sidebar:
    st.markdown("### ☁️ Drive & Cloud Vault")
    gdrive_enabled = st.toggle(
        "Auto-Sync to Google Drive",
        value=True,
        help=(
            f"Auto-archives into AdSanity_PoE_Reports/<Category>/{LIVE_DATE_NOW}"
        ),
    )
    sa_json_path = st.text_input(
        "OAuth Credentials File",
        value="credentials1.json",
    )
    root_folder_id = st.text_input(
        "Root Folder ID (AdSanity_PoE_Reports)",
        value=os.environ.get("DRIVE_ROOT_FOLDER_ID", ""),
    )

    with st.expander("🛡️ Capture & Verification Rules", expanded=True):
      skip_visual_dups = st.checkbox(
          "Visual Duplicate Guard",
          value=False,
          help="OFF rakhne se har unique Line Item / Order ka alag proof save hota hai",
      )
      add_browser_frame = st.checkbox(
          "Chrome Incognito + Taskbar Clock",
          value=True,
      )
      highlight_ad = st.checkbox(
          "Highlight Ad Slot (Red Border)",
          value=False,
      )
      geo_label = st.selectbox(
          "Verification Geo Tag",
          ["India (Default)", "Mumbai", "Delhi NCR", "Bengaluru", "Kolkata"],
      )

    with st.expander("🌐 Proxy, Webhooks & Order Settings", expanded=False):
      proxy_server = st.text_input(
          "Residential Proxy URL",
          placeholder="http://user:pass@in-mumbai-proxy:8000",
      )
      webhook_url = st.text_input(
          "Slack / Teams Alert Webhook",
          placeholder="https://hooks.slack.com/services/...",
      )
      capture_btf = st.checkbox("Capture BTF Slots (Order Mode)", value=True)
      full_pg = st.checkbox("Capture Full Page (Order Mode)", value=False)

  # --- AGENCY COMMAND HERO HEADER ---
  st.markdown(
      f"""
<div class="agency-hero">
    <div>
        <div class="agency-hero-badge">🛡️ PubIQ Screenshot Capture Suite</div>
        <h1 class="agency-hero-title">📸 PubIQ Screenshot Capture Suite</h1>
        <p class="agency-hero-sub">
            Instant Live Ad Proof Capture, Slot Verification & Auto-Organized Drive Folders
    </div>
    <div class="agency-hero-right">
        <div class="hero-stat-lbl">ACTIVE ARCHIVE PARTITION</div>
        <div class="hero-stat-val">AdSanity_PoE_Reports / {LIVE_DATE_NOW}</div>
    </div>
</div>
""",
      unsafe_allow_html=True,
  )

  # --- TOP KPI STATUS BAR ---
  k1, k2, k3, k4 = st.columns(4)
  with k1:
    st.markdown(
        f"""<div class="kpi-card" style="border-top-color: #2563EB;">
          <div class="kpi-label">📅 Daily Folder Tag</div>
          <div class="kpi-value">{LIVE_DATE_NOW}</div>
      </div>""",
        unsafe_allow_html=True,
    )
  with k2:
    st.markdown(
        """<div class="kpi-card" style="border-top-color: #0D9488;">
          <div class="kpi-label">🗂️ Drive Vault</div>
          <div class="kpi-value">AdSanity_PoE_Reports</div>
      </div>""",
        unsafe_allow_html=True,
    )
  with k3:
    st.markdown(
        f"""<div class="kpi-card" style="border-top-color: #7C3AED;">
          <div class="kpi-label">🛡️ Duplicate Guard</div>
          <div class="kpi-value">{"ON (Strict Visual)" if skip_visual_dups else "OFF (Per-Order PoE)"}</div>
      </div>""",
        unsafe_allow_html=True,
    )
  with k4:
    sync_badge = "🟢 OAuth Connected" if gdrive_enabled else "⚪ Local Mode"
    st.markdown(
        f"""<div class="kpi-card" style="border-top-color: #059669;">
          <div class="kpi-label">☁️ Cloud Archiving</div>
          <div class="kpi-value">{sync_badge}</div>
      </div>""",
        unsafe_allow_html=True,
    )

  # --- COLLAPSIBLE QUICK SOP & TEAM INSTRUCTIONS ---
  with st.expander(
      "📖 Quick SOP & Team Instructions (Click to View)", expanded=False
  ):
    ic1, ic2, ic3 = st.columns(3)
    with ic1:
      st.markdown(
          """
        **🏛️ 1. Govt / DAVP Campaigns**
        * Pehle Master Sheet mein **`Campaign Details`** tab update karein (Column G = `Google Preview URL`).
        * **Visual Duplicate Guard** ko **OFF** rakhein taaki har unique Order ID ka alag proof save ho.
        * Drive Path: `AdSanity_PoE_Reports / Govt / DAVP Campaigns / <Date>`
        """
      )
    with ic2:
      st.markdown(
          """
        **👑 2. CPD Campaigns (Sponsorship)**
        * Daily capture se pehle Apps Script (`getFirstArticleUrls`) run karke `gid=0` mein fresh `.cms` links update karein.
        * Tool sirf **`SPONSORSHIP`** line items capture karega; Standard/Programmatic ads skip honge.
        * Drive Path: `AdSanity_PoE_Reports / CPD Campaigns (Sponsership) / <Date>`
        """
      )
    with ic3:
      st.markdown(
          """
        **📦 3. Standard & Bulk + Daily Rules**
        * Regular **`STANDARD` / `BULK`** campaigns ke liye Tab 3 mein Preview URLs, CSV, ya Order ID use karein.
        * **Daily Date Sync:** Har roz subah browser **`F5`** se refresh karein taaki nayi date (`16-Dec-2026`, `17-Dec-2026`) ka folder auto-create ho.
        * **Missed Slots:** Agar koi ad lazy-load ki wajah se miss ho, toh `Retries per URL` ko `3–4` karke Re-Shoot dabayein.
        """
      )

  st.write("")

  # ================= 3 MAIN WORKFLOW TABS =================
  tab_govt, tab_cpd, tab_std_bulk = st.tabs([
      "🏛️ 1. Govt / DAVP Campaigns",
      "👑 2. CPD Campaigns (Sponsorship)",
      "📦 3. Standard & Bulk Campaigns",
  ])


  def parse_multi_preview_lines(raw_text, default_camp, default_units):
    items = []
    seen_urls = set()
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    for idx, line in enumerate(lines, start=1):
      if "|" in line:
        parts = [p.strip() for p in line.split("|") if p.strip()]
        camp = parts[0]
        url = parts[1] if len(parts) > 1 else ""
        units = (
            [u.strip() for u in parts[2].split(",") if u.strip()]
            if len(parts) > 2
            else list(default_units)
        )
      else:
        camp = f"{default_camp}_{idx}" if len(lines) > 1 else default_camp
        url = line
        units = list(default_units)
      if url.startswith("http"):
        dedup_key = (url, tuple(sorted(units)))
        if dedup_key not in seen_urls:
          seen_urls.add(dedup_key)
          items.append({"campaign": camp, "url": url, "units": units})
    return items


  def execute_preview_batch(batch_items, category_folder, retries_val=3):
    if not batch_items:
      st.error("Kam se kam ek valid URL dalein.")
      return
    s_box = st.empty()
    p_bar = st.progress(0)
    res, folder, pdf_p = run_multi_preview_batch(
        batch_items,
        retries_val,
        highlight_ad,
        add_browser_frame,
        gdrive_enabled and bool(root_folder_id.strip()),
        sa_json_path.strip(),
        root_folder_id.strip(),
        category_folder,
        proxy_server.strip(),
        geo_label,
        skip_visual_dups,
        s_box,
        p_bar,
    )
    s_box.empty()
    p_bar.empty()
    st.session_state["last_results"] = res
    st.session_state["last_folder"] = folder
    st.session_state["last_pdf"] = pdf_p
    st.session_state["last_batch_items"] = batch_items
    st.session_state["last_category_folder"] = category_folder
    st.session_state["last_mode"] = "preview"


  # ==============================================================================
  # WORKFLOW 1: GOVT / DAVP CAMPAIGNS
  # ==============================================================================
  with tab_govt:
    live_d = get_live_date_tag()
    st.markdown(
        '<div class="wf-banner-govt"><b>🏛️ Govt / DAVP Workflow:</b>'
      " <code>Campaign Details</code> sheet ke Column G se preview links"
      " capture karke seedha Google Drive ke"
      f" <code>AdSanity_PoE_Reports / {DRIVE_FOLDER_GOVT} / {live_d}</code>"
      " folder mein archive karein.</div>",
        unsafe_allow_html=True,
    )

    gc1, gc2, gc3 = st.columns([2.4, 1.0, 1.0])
    with gc1:
      govt_sheet_url = st.text_input(
          "Govt / DAVP Master Google Sheet URL",
          value=MASTER_SHEET_URL,
          key="govt_sheet_url",
      )
    with gc2:
      govt_tab_input = st.text_input(
          "Sheet Tab Name",
          value=DEFAULT_GOVT_TAB,
          key="govt_tab_input",
      )
    with gc3:
      govt_retries = st.slider(
          "Retries per URL", 1, 6, 3, key="govt_retries"
      )

    if st.button(
        f"📥 Load Govt Campaigns from '{govt_tab_input.strip() or DEFAULT_GOVT_TAB}'",
        type="primary",
        key="btn_load_govt",
    ):
      try:
        with st.spinner("Campaign Details sheet se Column G URLs fetch ho rahe hain..."):
          df_g, resolved_g_tab = fetch_google_sheet_tab(
              govt_sheet_url.strip(),
              govt_tab_input.strip(),
              sa_path=sa_json_path.strip(),
          )
          df_g.insert(0, "Select", True)
          st.session_state["govt_loaded_df"] = df_g
          st.session_state["govt_loaded_tab"] = resolved_g_tab
      except Exception as e:
        st.error(f"Sheet load error: {e}")

    if st.session_state["govt_loaded_df"] is not None:
      df_g_view = st.session_state["govt_loaded_df"]
      g_tab_name = st.session_state["govt_loaded_tab"]

      st.markdown(
          f'<div class="step-title" style="margin-top:10px;"><span'
        f' class="step-num">REVIEW</span> {len(df_g_view)} Govt Line Items'
        f" Loaded from `{g_tab_name}`</div>",
          unsafe_allow_html=True,
      )
      edited_govt_df = st.data_editor(
          df_g_view,
          use_container_width=True,
          hide_index=True,
          key="govt_sheet_editor",
      )
      selected_govt_df = edited_govt_df[edited_govt_df["Select"] == True]

      if st.button(
          f"🚀 Capture {len(selected_govt_df)} Govt Screenshot(s) →"
        f" '{DRIVE_FOLDER_GOVT}/{live_d}'",
          type="primary",
          use_container_width=True,
          key="btn_run_govt",
      ):
        try:
          govt_batch = parse_govt_sheet_to_batch(selected_govt_df, g_tab_name)
          execute_preview_batch(
              govt_batch,
              category_folder=DRIVE_FOLDER_GOVT,
              retries_val=govt_retries,
          )
        except Exception as e:
          st.error(f"Error: {e}")


  # ==============================================================================
  # WORKFLOW 2: CPD CAMPAIGNS (SPONSORSHIP)
  # ==============================================================================
  with tab_cpd:
    live_d = get_live_date_tag()
    st.markdown(
        '<div class="wf-banner-cpd"><b>👑 CPD (Sponsorship) Workflow:</b> Sirf'
      " <code>SPONSORSHIP</code> line items capture honge aur Google Drive"
      f" mein <code>AdSanity_PoE_Reports / {DRIVE_FOLDER_CPD} / {live_d}</code>"
      " folder mein save honge.</div>",
        unsafe_allow_html=True,
    )

    cpd_source_mode = st.radio(
        "Choose CPD Capture Source:",
        [
            "📰 Auto-Scan Latest Articles Sheet (gid=0 — All 16 Sections)",
            "🎯 Specific CPD Order ID + Live Website URL",
        ],
        horizontal=True,
        key="cpd_source_mode",
    )

    if "Auto-Scan" in cpd_source_mode:
      cc1, cc2, cc3 = st.columns([2.4, 1.0, 1.0])
      with cc1:
        cpd_sheet_url = st.text_input(
            "Latest Articles Google Sheet URL (gid=0)",
            value="https://docs.google.com/spreadsheets/d/1Lnwbl-ebNB3n6a1ol7hWMPWHpqb6-pylj_2PLEYExsM/edit?gid=0#gid=0",
            key="cpd_sheet_url",
        )
      with cc2:
        cpd_tab_name = st.text_input(
            "Tab Name (Blank = First Tab / gid=0)",
            value="",
            key="cpd_tab_name",
        )
      with cc3:
        cpd_retries = st.slider("Retries per URL", 1, 5, 2, key="cpd_retries")

      if st.button(
          "📥 Load Latest Publisher Article URLs",
          type="primary",
          key="btn_load_cpd_articles",
      ):
        try:
          with st.spinner("Latest Article URLs load ho rahe hain..."):
            df_c, _ = fetch_google_sheet_tab(
                cpd_sheet_url.strip(),
                cpd_tab_name.strip(),
                sa_path=sa_json_path.strip(),
            )
            df_c.insert(0, "Select", True)
            st.session_state["cpd_loaded_df"] = df_c
        except Exception as e:
          st.error(f"Error loading articles tab: {e}")

      if st.session_state["cpd_loaded_df"] is not None:
        edited_cpd_df = st.data_editor(
            st.session_state["cpd_loaded_df"],
            use_container_width=True,
            hide_index=True,
            key="cpd_sheet_editor",
        )
        sel_cpd_df = edited_cpd_df[edited_cpd_df["Select"] == True]

        if st.button(
            f"👑 Scan {len(sel_cpd_df)} URL(s) & Save SPONSORSHIP Ads →"
          f" '{DRIVE_FOLDER_CPD}/{live_d}'",
            type="primary",
            use_container_width=True,
            key="btn_run_cpd_articles",
        ):
          art_rows = []
          for idx, r in sel_cpd_df.iterrows():
            u_val = str(
                r.get("Latest Article URL", r.get("Google Preview URL", ""))
            ).strip()
            sec_val = str(
                r.get("Section", r.get("Site", f"Section_{idx+1}"))
            ).strip()
            if u_val.startswith("http"):
              art_rows.append({"section": sec_val, "url": u_val})

          if not art_rows:
            st.error("Koi valid URL nahi mila.")
          else:
            s_box = st.empty()
            p_bar = st.progress(0)
            res, folder, pdf_p = run_cpd_sponsorship_batch(
                art_rows,
                cpd_retries,
                highlight_ad,
                add_browser_frame,
                gdrive_enabled and bool(root_folder_id.strip()),
                sa_json_path.strip(),
                root_folder_id.strip(),
                DRIVE_FOLDER_CPD,
                proxy_server.strip(),
                geo_label,
                skip_visual_dups,
                s_box,
                p_bar,
            )
            s_box.empty()
            p_bar.empty()
            st.session_state["last_results"] = res
            st.session_state["last_folder"] = folder
            st.session_state["last_pdf"] = pdf_p
            st.session_state["last_category_folder"] = DRIVE_FOLDER_CPD
            st.session_state["last_mode"] = "cpd"

    else:
      oc1, oc2 = st.columns([2, 1], gap="large")
      with oc1:
        cpd_camp_name = st.text_input(
            "CPD Campaign / Client Name", value="ET_CPD_Sponsorship"
        )
        cpd_live_url = st.text_input(
            "Live Publisher URL", value="https://economictimes.indiatimes.com/"
        )
        cpd_oid = st.text_input("GAM Order ID (Sponsorship)", value="4275098348")

        cpd_target_map = {}
        if cpd_oid.strip():
          items, err = fetch_order_line_items(
              cpd_oid.strip(), allowed_types=("SPONSORSHIP",)
          )
          if err:
            st.error(f"GAM API Error: {err}")
          elif items:
            st.success(
                f"✅ Found {len(items)} Delivering SPONSORSHIP Line Item(s):"
            )
            for li_id, info in items.items():
              st.write(
                  f"- **SPONSORSHIP** | LI: `{li_id}` | Sizes:"
                f" `{', '.join(info['sizes'])}` | {info['name']}"
              )
            cpd_target_map = items
          else:
            st.warning("Is Order ID mein koi DELIVERING SPONSORSHIP item nahi mila.")

      with oc2:
        cpd_ord_retries = st.slider(
            "Max Refresh Attempts", 1, 10, 5, key="cpd_ord_retries"
        )
        if st.button(
            f"👑 Capture CPD Order → '{DRIVE_FOLDER_CPD}/{live_d}'",
            type="primary",
            use_container_width=True,
            key="btn_run_cpd_order",
        ):
          if not cpd_target_map:
            st.error("Valid SPONSORSHIP Order ID dalein.")
          else:
            s_box = st.empty()
            res, folder, pdf_p = run_order_capture(
                cpd_camp_name,
                cpd_target_map,
                cpd_live_url.strip(),
                cpd_ord_retries,
                full_pg,
                highlight_ad,
                capture_btf,
                add_browser_frame,
                gdrive_enabled and bool(root_folder_id.strip()),
                sa_json_path.strip(),
                root_folder_id.strip(),
                DRIVE_FOLDER_CPD,
                proxy_server.strip(),
                geo_label,
                webhook_url.strip(),
                s_box,
            )
            s_box.empty()
            st.session_state["last_results"] = res
            st.session_state["last_folder"] = folder
            st.session_state["last_pdf"] = pdf_p
            st.session_state["last_category_folder"] = DRIVE_FOLDER_CPD
            st.session_state["last_mode"] = "order"


  # ==============================================================================
  # WORKFLOW 3: STANDARD & BULK CAMPAIGNS
  # ==============================================================================
  with tab_std_bulk:
    live_d = get_live_date_tag()
    st.markdown(
        '<div class="wf-banner-std"><b>📦 Standard &amp; Bulk Workflow:</b> Is'
      " tab ke saare screenshots Google Drive mein"
      f" <code>AdSanity_PoE_Reports / {DRIVE_FOLDER_STD_BULK} / {live_d}</code>"
      " folder mein save honge.</div>",
        unsafe_allow_html=True,
    )

    sb_mode = st.radio(
        "Choose Standard / Bulk Input Method:",
        [
            "🔗 Multi-Preview URLs (Paste Links)",
            "📂 Bulk Preview URLs CSV",
            "🎯 Live GAM Order ID (STANDARD & BULK)",
        ],
        horizontal=True,
        key="sb_mode",
    )

    if "Multi-Preview" in sb_mode:
      p_col1, p_col2 = st.columns([2.2, 1], gap="large")
      with p_col1:
        prev_camp = st.text_input(
            "Client / Campaign Tag",
            value="Standard_Bulk_Campaign",
            key="prev_camp",
        )
        prev_urls_raw = st.text_area(
            "Paste 1 or Multiple Google Preview URLs (One link per line)",
            height=135,
            placeholder=(
                "https://economictimes.indiatimes.com/?google_preview=AAA...\n"
              "https://timesofindia.indiatimes.com/?google_preview=BBB...\n"
            ),
            key="prev_urls_raw",
        )
        u_col1, u_col2 = st.columns([1.4, 1])
        with u_col1:
          selected_units = st.multiselect(
              "Target Ad Slots",
              options=[
                  "MREC_1",
                  "MREC_2",
                  "MREC_3",
                  "Leaderboard",
                  "ATF",
                  "INT (Interstitial)",
                  "Cube",
                  "SKIN_RHS",
                  "SKIN_LHS",
              ],
              default=["MREC_1"],
              key="sb_units",
          )
        with u_col2:
          custom_unit = st.text_input(
              "Custom Slot Keyword (Optional)",
              placeholder="e.g. MREC_4, Masthead",
              key="sb_custom_unit",
          )

        final_target_units = list(selected_units)
        if custom_unit.strip():
          for cu in custom_unit.split(","):
            if cu.strip() and cu.strip() not in final_target_units:
              final_target_units.append(cu.strip())

      with p_col2:
        parsed_preview_batch = parse_multi_preview_lines(
            prev_urls_raw, prev_camp, final_target_units
        )
        slots_display = (
            ", ".join(clean_innovation_tag(u) for u in final_target_units)
            if final_target_units
            else "None"
        )
        st.markdown(
            f"""<div class="summary-panel">
              <div class="summary-row"><span><b>Unique URLs</b></span><span>{len(parsed_preview_batch)} URL(s)</span></div>
              <div class="summary-row"><span><b>Target Slots</b></span><span>{slots_display}</span></div>
              <div class="summary-row"><span><b>Drive Folder</b></span><span>{DRIVE_FOLDER_STD_BULK}/{live_d}</span></div>
          </div>""",
            unsafe_allow_html=True,
        )
        st.write("")
        prev_retries = st.slider(
            "Retries per URL", 1, 8, 3, key="prev_retries"
        )
        if st.button(
            f"🚀 Capture {len(parsed_preview_batch)} URL(s) →"
          f" '{DRIVE_FOLDER_STD_BULK}/{live_d}'",
            type="primary",
            key="btn_prev_run",
            use_container_width=True,
        ):
          if not final_target_units:
            st.error("Kam se kam ek Ad Unit select karein.")
          else:
            execute_preview_batch(
                parsed_preview_batch,
                category_folder=DRIVE_FOLDER_STD_BULK,
                retries_val=prev_retries,
            )

    elif "Bulk Preview CSV" in sb_mode:
      c_csv1, c_csv2 = st.columns([2, 1])
      with c_csv1:
        st.caption(
            "Required Columns: `Campaign_Name`, `Preview_URL`, `Ad_Units` (e.g."
          " `MREC_1, Leaderboard`)"
        )
      with c_csv2:
        sample_prev_csv = (
            "Campaign_Name,Preview_URL,Ad_Units\n"
          'Client_A_ET,"https://economictimes.indiatimes.com/?google_preview=EXAMPLE1","MREC_1"\n'
          'Client_B_TOI,"https://timesofindia.indiatimes.com/?google_preview=EXAMPLE2","Leaderboard"\n'
        )
        st.download_button(
            "📥 Download Sample CSV",
            data=sample_prev_csv,
            file_name="standard_bulk_preview.csv",
            mime="text/csv",
            use_container_width=True,
        )

      prev_csv_file = st.file_uploader(
          "Upload Bulk Preview CSV", type=["csv"], key="prev_csv_uploader"
      )
      if prev_csv_file:
        df_prev = pd.read_csv(prev_csv_file)
        st.dataframe(df_prev, use_container_width=True)
        if st.button(
            f"🚀 Run All Bulk CSV URLs → '{DRIVE_FOLDER_STD_BULK}/{live_d}'",
            type="primary",
            use_container_width=True,
            key="btn_run_bulk_csv",
        ):
          csv_batch = []
          seen_csv = set()
          for idx, row in df_prev.iterrows():
            c_nm = str(row.get("Campaign_Name", f"Bulk_{idx+1}")).strip()
            p_u = str(row.get("Preview_URL", "")).strip()
            u_raw = str(row.get("Ad_Units", "MREC_1")).strip()
            u_list = [x.strip() for x in u_raw.split(",") if x.strip()]
            if p_u.startswith("http"):
              d_key = (p_u, tuple(sorted(u_list)))
              if d_key not in seen_csv:
                seen_csv.add(d_key)
                csv_batch.append({"campaign": c_nm, "url": p_u, "units": u_list})
          execute_preview_batch(
              csv_batch,
              category_folder=DRIVE_FOLDER_STD_BULK,
              retries_val=3,
          )

    else:
      sc1, sc2 = st.columns([2, 1], gap="large")
      with sc1:
        sb_camp_name = st.text_input(
            "Standard / Bulk Campaign Name", value="ET_Standard_Bulk"
        )
        sb_live_url = st.text_input(
            "Live Website URL", value="https://economictimes.indiatimes.com/"
        )
        sb_oid = st.text_input("Enter GAM Order ID (STANDARD / BULK)", value="")

        sb_target_map = {}
        if sb_oid.strip():
          items, err = fetch_order_line_items(
              sb_oid.strip(), allowed_types=("STANDARD", "BULK")
          )
          if err:
            st.error(f"GAM API Error: {err}")
          elif items:
            st.success(
                f"✅ Found {len(items)} Delivering STANDARD / BULK Line Item(s):"
            )
            for li_id, info in items.items():
              st.write(
                  f"- **{info['type']}** | LI: `{li_id}` | Sizes:"
                f" `{', '.join(info['sizes'])}` | {info['name']}"
              )
            sb_target_map = items
          else:
            st.warning(
                "Is Order ID mein koi DELIVERING STANDARD ya BULK item nahi mila."
            )

      with sc2:
        sb_ord_retries = st.slider(
            "Max Refresh Attempts", 1, 10, 5, key="sb_ord_retries"
        )
        if st.button(
            f"📦 Capture Standard/Bulk Order → '{DRIVE_FOLDER_STD_BULK}/{live_d}'",
            type="primary",
            use_container_width=True,
            key="btn_run_sb_order",
        ):
          if not sb_target_map:
            st.error("Valid STANDARD / BULK Order ID dalein.")
          else:
            s_box = st.empty()
            res, folder, pdf_p = run_order_capture(
                sb_camp_name,
                sb_target_map,
                sb_live_url.strip(),
                sb_ord_retries,
                full_pg,
                highlight_ad,
                capture_btf,
                add_browser_frame,
                gdrive_enabled and bool(root_folder_id.strip()),
                sa_json_path.strip(),
                root_folder_id.strip(),
                DRIVE_FOLDER_STD_BULK,
                proxy_server.strip(),
                geo_label,
                webhook_url.strip(),
                s_box,
            )
            s_box.empty()
            st.session_state["last_results"] = res
            st.session_state["last_folder"] = folder
            st.session_state["last_pdf"] = pdf_p
            st.session_state["last_category_folder"] = DRIVE_FOLDER_STD_BULK
            st.session_state["last_mode"] = "order"


  # ================= AGENCY PROOF GALLERY, AUDIT SCORECARD & EXPORT BAR =================
  if st.session_state["last_results"]:
    st.divider()
    res = st.session_state["last_results"]
    folder = st.session_state["last_folder"]
    pdf_path = st.session_state["last_pdf"]
    last_mode = st.session_state.get("last_mode", "preview")
    last_cat = st.session_state.get("last_category_folder", DRIVE_FOLDER_GOVT)

    # --- AGENCY AUDIT SCORECARD ---
    total_count = len(res)
    verified_count = sum(
        1 for r in res if r.get("File") and os.path.exists(r["File"])
    )
    skipped_count = sum(1 for r in res if "SKIPPED" in r.get("Status", ""))
    missed_count = total_count - verified_count - skipped_count

    st.markdown("### 📊 Execution Audit & Client Deliverables")
    a1, a2, a3, a4 = st.columns(4)
    with a1:
      st.markdown(
          f"""<div class="audit-box" style="border-top:3px solid #2563EB;">
            <div class="audit-num" style="color:#0F172A;">{total_count}</div>
            <div class="audit-lbl">Total URLs Processed</div>
        </div>""",
          unsafe_allow_html=True,
      )
    with a2:
      st.markdown(
          f"""<div class="audit-box" style="border-top:3px solid #059669;">
            <div class="audit-num" style="color:#059669;">{verified_count}</div>
            <div class="audit-lbl">✅ Verified Proofs</div>
        </div>""",
          unsafe_allow_html=True,
      )
    with a3:
      st.markdown(
          f"""<div class="audit-box" style="border-top:3px solid #D97706;">
            <div class="audit-num" style="color:#D97706;">{skipped_count}</div>
            <div class="audit-lbl">⏭️ Skipped / Filtered</div>
        </div>""",
          unsafe_allow_html=True,
      )
    with a4:
      st.markdown(
          f"""<div class="audit-box" style="border-top:3px solid #DC2626;">
            <div class="audit-num" style="color:#DC2626;">{missed_count}</div>
            <div class="audit-lbl">⚠️ Missed / Retry Needed</div>
        </div>""",
          unsafe_allow_html=True,
      )

    st.write("")
    act_col1, act_col2, act_col3, act_col4 = st.columns([2.3, 1.2, 1.4, 1.4])
    with act_col1:
      st.success(
          f"📁 Drive Vault: `AdSanity_PoE_Reports / {last_cat} /"
        f" {get_live_date_tag()}`"
      )
    with act_col2:
      if st.button("🔄 Re-Run Batch", use_container_width=True):
        if last_mode == "preview":
          execute_preview_batch(
              st.session_state.get("last_batch_items", []),
              category_folder=last_cat,
              retries_val=3,
          )
        st.rerun()
    with act_col3:
      zip_bytes = create_zip_bundle(res)
      if zip_bytes:
        st.download_button(
            "🗜️ Download ZIP",
            data=zip_bytes,
            file_name=f"PoE_Screenshots_{get_live_date_tag()}.zip",
            mime="application/zip",
            use_container_width=True,
        )
    with act_col4:
      if pdf_path and os.path.exists(pdf_path):
        with open(pdf_path, "rb") as pdf_file:
          st.download_button(
              "📄 Client PDF Deck",
              data=pdf_file,
              file_name=os.path.basename(pdf_path),
              mime="application/pdf",
              use_container_width=True,
          )

    # --- FILTERABLE GALLERY ---
    gallery_filter = st.radio(
        "Filter Gallery View:",
        ["All Items", "✅ Verified Screenshots Only", "⚠️ Missed / Skipped Only"],
        horizontal=True,
        key="gallery_filter",
    )

    filtered_res = []
    for item in res:
      has_img = bool(item.get("File") and os.path.exists(item["File"]))
      if gallery_filter == "✅ Verified Screenshots Only" and not has_img:
        continue
      if gallery_filter == "⚠️ Missed / Skipped Only" and has_img:
        continue
      filtered_res.append(item)

    cols = st.columns(2, gap="medium")
    for idx, item in enumerate(filtered_res):
      target_col = cols[idx % 2]
      with target_col:
        if item["File"] and os.path.exists(item["File"]):
          fname = os.path.basename(item["File"])
          unit_tag = item.get("Target_Unit", item["Device"])
          st.markdown(
              f"""<div class="proof-card-header">
                <span>✅ {fname}</span>
                <span class="proof-badge">{unit_tag}</span>
            </div>""",
              unsafe_allow_html=True,
          )
          st.image(item["File"], use_container_width=True)

          b1, b2, b3 = st.columns([1.3, 1.3, 1])
          with b1:
            if item.get("Drive_Link"):
              st.link_button(
                  "☁️ Open in Drive",
                  item["Drive_Link"],
                  use_container_width=True,
              )
            elif item.get("Drive_Error"):
              st.error("Drive Err")
          with b2:
            with open(item["File"], "rb") as img_file:
              st.download_button(
                  "⬇️ Download PNG",
                  data=img_file,
                  file_name=fname,
                  mime="image/png",
                  key=f"dl_{idx}_{fname}",
                  use_container_width=True,
              )
          with b3:
            if (
                last_mode == "preview"
                and item.get("Raw_Preview_URL")
                and st.button(
                    "🔄 Re-Shoot",
                    key=f"reshoot_{idx}_{fname}",
                    use_container_width=True,
                )
            ):
              single_job = [{
                  "campaign": item["Campaign"],
                  "url": item["Raw_Preview_URL"],
                  "units": [item.get("Target_Unit", "MREC_1")],
              }]
              execute_preview_batch(
                  single_job, category_folder=last_cat, retries_val=3
              )
              st.rerun()

          if item.get("Drive_Error"):
            st.caption(f"⚠️ {item['Drive_Error']}")
          st.write("")
        else:
          st.warning(
              f"⚠️ {item['Campaign']} | {item['Device']}: {item['Status']}"
          )
