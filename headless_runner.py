import os
import sys
from ad_proof_enterprise import (
    DEFAULT_GOVT_TAB,
    DRIVE_FOLDER_GOVT,
    MASTER_SHEET_URL,
    fetch_google_sheet_tab,
    get_live_date_tag,
    parse_govt_sheet_to_batch,
    run_multi_preview_batch,
)

ROOT_FOLDER_ID = os.environ.get("DRIVE_ROOT_FOLDER_ID", "")
SA_JSON_PATH = "credentials1.json"


def main():
  if not ROOT_FOLDER_ID:
    print("❌ DRIVE_ROOT_FOLDER_ID secret missing.")
    sys.exit(1)

  today_tag = get_live_date_tag()
  print(f"🚀 [AdProof Studio] Starting Daily Capture for {today_tag}...")

  df, resolved_tab = fetch_google_sheet_tab(
      MASTER_SHEET_URL, DEFAULT_GOVT_TAB, sa_path=SA_JSON_PATH
  )
  batch = parse_govt_sheet_to_batch(df, resolved_tab)
  print(f"📋 Loaded {len(batch)} URLs from '{resolved_tab}'.")

  results, _, _ = run_multi_preview_batch(
      batch_items=batch,
      max_retries=3,
      highlight_ad=False,
      add_browser_frame=True,
      gdrive_enabled=True,
      sa_json_path=SA_JSON_PATH,
      root_folder_id=ROOT_FOLDER_ID,
      category_folder=DRIVE_FOLDER_GOVT,
      proxy_server="",
      geo_label="India (Default)",
      skip_visual_dups=False,
  )

  verified = sum(1 for r in results if r.get("Status") == "VERIFIED_CAPTURED")
  print(f"✅ Done! Verified Proofs: {verified} / {len(results)}")
  if verified == 0:
    sys.exit(1)


if __name__ == "__main__":
  main()