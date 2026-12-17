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

              page.evaluate(
                  """({ targetDomId, shouldHighlight, isSpecial }) => {
                      document.querySelectorAll("div[id^='div-gpt-ad']").forEach(d => {
                          d.style.outline = "none";
                      });
                      const el = document.getElementById(targetDomId);
                      if (el) {
                          if (!isSpecial) {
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
                  },
              )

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

              ts_human = datetime.now().strftime("%d-%b-%Y %I:%M:%S %p IST")
              site_for_name = (
                  item.get("site").strip()
                  if item.get("site")
                  and str(item.get("site")).lower() != "nan"
                  else website_tag
              )
              adtype_for_name = (
                  item.get("adtype").strip()
                  if item.get("adtype")
                  and str(item.get("adtype")).lower() != "nan"
                  else clean_kw_tag
              )
              expresso_for_name = item.get("expresso_id", "")

              filepath = build_standard_filename(
                  save_folder,
                  site_for_name,
                  adtype_for_name,
                  ext="png",
                  date_tag=d_tag,
                  expresso_id=expresso_for_name,
              )

              page.screenshot(path=filepath, full_page=False)

              if add_browser_frame:
                apply_chrome_incognito_and_taskbar(
                    filepath, landed_url, page_title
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
              saved_creative_name = os.path.splitext(
                  os.path.basename(filepath)
              )[0]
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
                  "Creative_File_Name": saved_creative_name,
                  "Sheet_Row": item.get("sheet_row"),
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
          viewport={"width": 1440, "height": 780},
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
                    filepath, landed_url, page_title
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
        viewport={"width": 1440, "height": 780},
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
            apply_chrome_incognito_and_taskbar(atf_path, clean_u, page_title)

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
                      btf_path, clean_u, page_title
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
