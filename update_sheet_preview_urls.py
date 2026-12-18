import os
import random
import sys

import gspread
import yaml
from google.oauth2.service_account import Credentials
from googleads import ad_manager

API_VERSION = os.environ.get("GAM_API_VERSION", "v202602")

# ==========================================
# CONFIGURATION
# ==========================================
GOOGLE_SHEET_ID = "1Lnwbl-ebNB3n6a1ol7hWMPWHpqb6-pylj_2PLEYExsM"
SITE_URLS_TAB = "Site_URLS"
CAMPAIGN_TAB = "Campaign Details"

# 'Site_URLS' Tab Columns (1-based: A=1, C=3)
SITE_COL_NAME = 1  # Column A (Site Name e.g., TOI, ET)
SITE_COL_URL = 3  # Column C (Latest Article URL)

# 'Campaign Details' Tab Columns (1-based: B=2, C=3, D=4, G=7)
CAMP_COL_SITE = 2  # Column B (Site Name)
CAMP_COL_LINE_ITEM = 3  # Column C (Line Item ID)
CAMP_COL_CREATIVE = 4  # Column D (Creative ID)
CAMP_COL_OUTPUT_G = 7  # Column G (Output Google Preview URL)

# True = Sirf khali Column G wali rows bharega | False = Sabhi rows ko overwrite karega
ONLY_FILL_EMPTY_COL_G = False
# ==========================================


def get_gspread_client(yaml_path="googleads.yaml"):
    with open(yaml_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    key_file = config.get("ad_manager", {}).get(
        "path_to_private_key_file", "key.json"
    )
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file(key_file, scopes=scopes)
    return gspread.authorize(creds)


def load_site_urls_map(spreadsheet):
    """'Site_URLS' tab ke Column A (Site Name) -> Column C (URL) ka dictionary banata hai"""
    ws = spreadsheet.worksheet(SITE_URLS_TAB)
    rows = ws.get_all_values()

    site_map = {}

    for row in rows[1:]:  # Row 1 header skip karein
        site_name = row[SITE_COL_NAME - 1].strip() if len(row) >= SITE_COL_NAME else ""
        site_url = row[SITE_COL_URL - 1].strip() if len(row) >= SITE_COL_URL else ""

        if site_name and site_url.startswith("http"):
            key = site_name.upper()
            site_map.setdefault(key, [])
            if site_url not in site_map[key]:
                site_map[key].append(site_url)

    return site_map


def clean_id(raw_val):
    s = str(raw_val).strip()
    if not s:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def main():
    print("--- Google Sheet Preview URL Automation Started ---")
    gc = get_gspread_client("googleads.yaml")
    spreadsheet = gc.open_by_key(GOOGLE_SHEET_ID)

    # 1. 'Site_URLS' se Column A -> Column C mapping load karein
    site_map = load_site_urls_map(spreadsheet)
    print(
        f"'{SITE_URLS_TAB}' (Col A -> Col C) se loaded sites:"
        f" { {k: len(v) for k, v in site_map.items()} }"
    )

    if not site_map:
        print(
            f"ERROR: '{SITE_URLS_TAB}' ke Column A aur Column C mein valid Site/URL nahi mila."
        )
        sys.exit(1)

    # 2. GAM API initialize karein
    gam_client = ad_manager.AdManagerClient.LoadFromStorage("googleads.yaml")
    lica_service = gam_client.GetService(
        "LineItemCreativeAssociationService", version=API_VERSION
    )

    # 3. 'Campaign Details' read karein
    campaign_ws = spreadsheet.worksheet(CAMPAIGN_TAB)
    all_rows = campaign_ws.get_all_values()

    if len(all_rows) <= 1:
        print(f"'{CAMPAIGN_TAB}' mein koi data rows nahi hain.")
        sys.exit(1)

    # Column G header check karein
    header_row = all_rows[0]
    g_header = (
        header_row[CAMP_COL_OUTPUT_G - 1] if len(header_row) >= CAMP_COL_OUTPUT_G else ""
    )
    if not g_header.strip():
        campaign_ws.update_cell(1, CAMP_COL_OUTPUT_G, "Google Preview URL")

    cells_to_update = []
    success_count = 0
    error_count = 0

    for row_idx, row in enumerate(all_rows[1:], start=2):

        def get_cell(col_num):
            return row[col_num - 1].strip() if len(row) >= col_num else ""

        site_key = get_cell(CAMP_COL_SITE).upper()
        li_id = clean_id(get_cell(CAMP_COL_LINE_ITEM))
        cr_id = clean_id(get_cell(CAMP_COL_CREATIVE))
        existing_g = get_cell(CAMP_COL_OUTPUT_G)

        if not li_id or not cr_id:
            continue

        if ONLY_FILL_EMPTY_COL_G and existing_g.startswith("http"):
            continue

        # Site_URLS ke Column A se exact match (ya partial fallback) dhoondhein
        url_pool = site_map.get(site_key)
        if not url_pool and site_key:
            for k, urls in site_map.items():
                if site_key in k or k in site_key:
                    url_pool = urls
                    break

        if not url_pool:
            msg = f"ERROR: Site '{site_key}' Site_URLS Col A mein nahi mila"
            cells_to_update.append(
                gspread.Cell(row_idx, CAMP_COL_OUTPUT_G, msg)
            )
            error_count += 1
            print(f"Row {row_idx} -> {msg}")
            continue

        target_article_url = random.choice(url_pool)

        try:
            preview_url = lica_service.getPreviewUrl(
                li_id, cr_id, target_article_url
            )
            cells_to_update.append(
                gspread.Cell(row_idx, CAMP_COL_OUTPUT_G, preview_url)
            )
            success_count += 1
            print(
                f"Row {row_idx} [{site_key}] -> LI:{li_id}, CR:{cr_id} | Preview Generated"
            )
        except Exception as e:
            err_msg = f"ERROR: {str(e)}"
            cells_to_update.append(
                gspread.Cell(row_idx, CAMP_COL_OUTPUT_G, err_msg)
            )
            error_count += 1
            print(f"Row {row_idx} Failed -> {err_msg}")

    # 4. Batch update Column G
    if cells_to_update:
        campaign_ws.update_cells(cells_to_update)
        print(
            f"\nDone! '{CAMPAIGN_TAB}' ke Column G mein {success_count} Preview URLs"
            f" update ho gaye (Errors: {error_count})."
        )
    else:
        print("\nUpdate karne ke liye koi nayi row nahi mili.")

    if success_count == 0:
        print("ERROR: Koi bhi preview URL generate nahi hua.")
        sys.exit(1)


if __name__ == "__main__":
    main()
