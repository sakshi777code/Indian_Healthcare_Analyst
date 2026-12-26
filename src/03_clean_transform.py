"""
Step 03 — Clean and Transform NFHS-5 District Dataset
Preserves data/raw/nfhs5_raw.csv untouched.
Outputs:
  - data/processed/nfhs5_clean.csv            (707 rows, normalized types + flags + region + derived indices)
  - data/processed/nfhs5_reliability_flags.csv (long-format cell-level audit for every '*' and '(value)' cell)
  - data/processed/cleaning_log.json          (exact transformation log + SHA-256 of inputs/outputs)
"""
import csv
import hashlib
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "raw" / "nfhs5_raw.csv"
CLEAN_CSV = BASE_DIR / "data" / "processed" / "nfhs5_clean.csv"
FLAGS_CSV = BASE_DIR / "data" / "processed" / "nfhs5_reliability_flags.csv"
LOG_JSON = BASE_DIR / "data" / "processed" / "cleaning_log.json"

PAREN_RE = re.compile(r"^\(\s*([+-]?\d+(?:\.\d+)?)\s*\)$")
NUM_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")

STATE_NORMALIZATION = {
    "Maharastra": "Maharashtra",
}

REGION_MAP = {
    "Chandigarh": "North",
    "Haryana": "North",
    "Himachal Pradesh": "North",
    "Jammu & Kashmir": "North",
    "Ladakh": "North",
    "NCT of Delhi": "North",
    "Punjab": "North",
    "Rajasthan": "North",
    "Uttar Pradesh": "Central",
    "Uttarakhand": "Central",
    "Chhattisgarh": "Central",
    "Madhya Pradesh": "Central",
    "Bihar": "East",
    "Jharkhand": "East",
    "Odisha": "East",
    "West Bengal": "East",
    "Dadra and Nagar Haveli & Daman and Diu": "West",
    "Goa": "West",
    "Gujarat": "West",
    "Maharashtra": "West",
    "Andhra Pradesh": "South",
    "Karnataka": "South",
    "Kerala": "South",
    "Puducherry": "South",
    "Tamil Nadu": "South",
    "Telangana": "South",
    "Arunachal Pradesh": "Northeast",
    "Assam": "Northeast",
    "Manipur": "Northeast",
    "Meghalaya": "Northeast",
    "Mizoram": "Northeast",
    "Nagaland": "Northeast",
    "Sikkim": "Northeast",
    "Tripura": "Northeast",
    "Andaman & Nicobar Islands": "Islands",
    "Lakshadweep": "Islands",
}

INT_COLS = {
    "households_surveyed",
    "women_interviewed",
    "men_interviewed",
    "sex_ratio_total",
    "sex_ratio_at_birth",
    "public_delivery_out_of_pocket_cost",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def parse_cell(raw_val: str):
    """Returns (numeric_or_None, flag_str)."""
    s = raw_val.strip()
    if s == "":
        return None, "blank"
    if s == "*":
        return None, "suppressed_lt25"
    m = PAREN_RE.match(s)
    if m:
        return float(m.group(1)), "low_sample_25_49"
    if NUM_RE.match(s):
        return float(s), "standard"
    raise ValueError(f"Unexpected non-numeric value: {raw_val!r}")


def safe_mean(vals):
    valid = [v for v in vals if v is not None]
    return round(sum(valid) / len(valid), 2) if valid else None


def main():
    with RAW_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        raw_rows = list(reader)

    indicator_cols = [c for c in header if c not in ("", "district", "state_ut")]
    idx_district = header.index("district")
    idx_state = header.index("state_ut")
    metric_indices = [header.index(c) for c in indicator_cols]

    # Detect identical metric vector groups
    sig_map = {}
    for i, r in enumerate(raw_rows):
        sig = tuple(r[j].strip() for j in metric_indices)
        sig_map.setdefault(sig, []).append(i)
    duplicate_anomaly_rows = set()
    for idxs in sig_map.values():
        if len(idxs) > 1:
            # Flag subsequent occurrences as duplicate metric anomalies while preserving source order
            for extra_i in idxs[1:]:
                duplicate_anomaly_rows.add(extra_i)

    # First pass: parse rows and collect metadata for min-max scaling of priority index
    parsed_records = []
    flag_rows = []
    state_fixes = []
    district_ws_fixed = 0
    state_ws_fixed = 0
    n_suppressed_total = 0
    n_low_sample_total = 0

    for i, r in enumerate(raw_rows):
        raw_id = int(r[0].strip()) if header[0] == "" else i
        raw_dist = r[idx_district]
        raw_state = r[idx_state]

        if raw_dist != raw_dist.strip():
            district_ws_fixed += 1
        if raw_state != raw_state.strip():
            state_ws_fixed += 1

        district = re.sub(r"\s+", " ", raw_dist.strip())
        state_trimmed = re.sub(r"\s+", " ", raw_state.strip())
        state_clean = STATE_NORMALIZATION.get(state_trimmed, state_trimmed)
        if state_clean != state_trimmed:
            state_fixes.append({"source_row_id": raw_id, "from": state_trimmed, "to": state_clean})

        region = REGION_MAP[state_clean]
        is_dup_anomaly = 1 if i in duplicate_anomaly_rows else 0

        rec = {
            "source_row_id": raw_id,
            "district": district,
            "state_ut": state_clean,
            "region": region,
            "is_duplicate_metric_anomaly": is_dup_anomaly,
        }

        row_suppressed = 0
        row_low_sample = 0

        for c in indicator_cols:
            raw_val = r[header.index(c)]
            val, flag = parse_cell(raw_val)
            if flag == "suppressed_lt25":
                row_suppressed += 1
                n_suppressed_total += 1
                flag_rows.append([raw_id, state_clean, district, c, raw_val.strip(), "", flag])
            elif flag == "low_sample_25_49":
                row_low_sample += 1
                n_low_sample_total += 1
                flag_rows.append([raw_id, state_clean, district, c, raw_val.strip(), val, flag])
            elif flag == "blank":
                flag_rows.append([raw_id, state_clean, district, c, "", "", flag])
            rec[c] = val

        rec["suppressed_indicator_count"] = row_suppressed
        rec["low_sample_indicator_count"] = row_low_sample
        rec["valid_indicator_count"] = len(indicator_cols) - row_suppressed
        rec["data_completeness_pct"] = round(100.0 * rec["valid_indicator_count"] / len(indicator_cols), 2)

        # Derived domain indicators (preserving source definitions)
        # 1. C-section private-minus-public gap (percentage points)
        if rec["private_facility_caesarean"] is not None and rec["public_facility_caesarean"] is not None:
            rec["csection_private_public_gap_pp"] = round(
                rec["private_facility_caesarean"] - rec["public_facility_caesarean"], 2
            )
        else:
            rec["csection_private_public_gap_pp"] = None

        # 2. Maternal care drop-off (early ANC -> 4+ ANC, and institutional -> postnatal)
        if rec["early_antenatal_checkup"] is not None and rec["four_or_more_antenatal_visits"] is not None:
            rec["anc_early_to_4plus_drop_pp"] = round(
                rec["early_antenatal_checkup"] - rec["four_or_more_antenatal_visits"], 2
            )
        else:
            rec["anc_early_to_4plus_drop_pp"] = None

        if rec["institutional_births"] is not None and rec["maternal_postnatal_care"] is not None:
            rec["inst_to_postnatal_drop_pp"] = round(
                rec["institutional_births"] - rec["maternal_postnatal_care"], 2
            )
        else:
            rec["inst_to_postnatal_drop_pp"] = None

        # 3. Literacy-quartile / category helper (fixed policy-friendly bins)
        lit = rec["women_literacy"]
        if lit is None:
            rec["literacy_band"] = "Unknown"
        elif lit < 60:
            rec["literacy_band"] = "Low (<60%)"
        elif lit < 75:
            rec["literacy_band"] = "Moderate (60-74.9%)"
        elif lit < 85:
            rec["literacy_band"] = "High (75-84.9%)"
        else:
            rec["literacy_band"] = "Very High (85%+)"

        parsed_records.append(rec)

    # Compute transparent composite Healthcare Need / Priority Index (0 = lowest need / best, 100 = highest need / urgent)
    # Using 6 equally weighted core NFHS-5 policy pillars:
    #   Need ↑ when: child_anaemia ↑, women_anaemia_all ↑, child_stunting ↑,
    #                institutional_births ↓, four_or_more_antenatal_visits ↓, children_fully_vaccinated ↓
    need_specs = [
        ("child_anaemia", False),
        ("women_anaemia_all", False),
        ("child_stunting", False),
        ("institutional_births", True),
        ("four_or_more_antenatal_visits", True),
        ("children_fully_vaccinated", True),
    ]
    ranges = {}
    for col, _ in need_specs:
        vals = [r[col] for r in parsed_records if r[col] is not None and r["is_duplicate_metric_anomaly"] == 0]
        ranges[col] = (min(vals), max(vals))

    for r in parsed_records:
        scores = []
        for col, invert in need_specs:
            v = r[col]
            if v is not None:
                lo, hi = ranges[col]
                norm = (v - lo) / (hi - lo) if hi > lo else 0.5
                scores.append((1.0 - norm) if invert else norm)
        if len(scores) >= 5:
            idx_val = round(100.0 * sum(scores) / len(scores), 2)
            r["priority_need_index"] = idx_val
            if idx_val >= 60:
                r["priority_tier"] = "Critical Priority (60+)"
            elif idx_val >= 45:
                r["priority_tier"] = "High Priority (45-59.9)"
            elif idx_val >= 30:
                r["priority_tier"] = "Moderate Priority (30-44.9)"
            else:
                r["priority_tier"] = "Lower Need / Top Performing (<30)"
        else:
            r["priority_need_index"] = None
            r["priority_tier"] = "Insufficient Data"

    # Output columns order
    meta_cols = [
        "source_row_id", "district", "state_ut", "region", "is_duplicate_metric_anomaly",
        "literacy_band", "priority_need_index", "priority_tier",
        "csection_private_public_gap_pp", "anc_early_to_4plus_drop_pp", "inst_to_postnatal_drop_pp",
        "suppressed_indicator_count", "low_sample_indicator_count", "valid_indicator_count", "data_completeness_pct",
    ]
    out_cols = meta_cols + indicator_cols

    CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)
    with CLEAN_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out_cols)
        w.writeheader()
        for r in parsed_records:
            row_out = {}
            for k in out_cols:
                v = r[k]
                if v is None:
                    row_out[k] = ""
                elif k in INT_COLS and isinstance(v, float) and v.is_integer():
                    row_out[k] = int(v)
                else:
                    row_out[k] = v
            w.writerow(row_out)

    with FLAGS_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source_row_id", "state_ut", "district", "indicator", "raw_value", "parsed_numeric_value", "reliability_flag"])
        w.writerows(flag_rows)

    log = {
        "raw_input_file": str(RAW_PATH.relative_to(BASE_DIR)).replace("\\", "/"),
        "raw_input_sha256": sha256_file(RAW_PATH),
        "clean_output_file": str(CLEAN_CSV.relative_to(BASE_DIR)).replace("\\", "/"),
        "clean_output_sha256": sha256_file(CLEAN_CSV),
        "flags_output_file": str(FLAGS_CSV.relative_to(BASE_DIR)).replace("\\", "/"),
        "flags_output_sha256": sha256_file(FLAGS_CSV),
        "rows_in": len(raw_rows),
        "rows_out": len(parsed_records),
        "indicator_columns": len(indicator_cols),
        "total_output_columns": len(out_cols),
        "transformations": [
            "Preserved original raw file untouched in data/raw/nfhs5_raw.csv.",
            "Renamed unnamed index column to source_row_id for 1-to-1 audit traceability.",
            f"Trimmed/collapsed whitespace on {district_ws_fixed} district names and {state_ws_fixed} state_ut values (e.g., ' Lakshadweep ' -> 'Lakshadweep').",
            f"Corrected state_ut spelling typo 'Maharastra' -> 'Maharashtra' across {len(state_fixes)} district records.",
            "Added geographic 'region' classification (7 regions covering all 36 States/UTs).",
            f"Parsed {n_suppressed_total:,} '*' tokens (<25 unweighted cases) to NULL/blank numeric and logged in nfhs5_reliability_flags.csv.",
            f"Parsed {n_low_sample_total:,} '(value)' tokens (25-49 unweighted cases) to numeric values and logged uncertainty flag in nfhs5_reliability_flags.csv.",
            f"Flagged {len(duplicate_anomaly_rows)} identical metric-vector duplicate row(s) with is_duplicate_metric_anomaly = 1 (row 405: Chandel, Mizoram duplicates row 393: Chandel, Manipur) WITHOUT silent deletion.",
            "Engineered derived fields: literacy_band, csection_private_public_gap_pp, anc_early_to_4plus_drop_pp, inst_to_postnatal_drop_pp, data_completeness_pct, priority_need_index (0-100 composite of 6 core indicators), and priority_tier.",
        ],
        "priority_need_index_formula": {
            "description": "Unweighted mean of min-max normalized (0-100) core indicators; higher = greater healthcare need. Computed when >=5 of 6 indicators are available.",
            "components": {
                col: {"direction": "inverted (100-norm)" if inv else "direct (norm)", "min": ranges[col][0], "max": ranges[col][1]}
                for col, inv in need_specs
            },
        },
        "flagged_duplicate_rows": [
            {"source_row_id": r["source_row_id"], "state_ut": r["state_ut"], "district": r["district"]}
            for r in parsed_records
            if r["is_duplicate_metric_anomaly"] == 1
        ],
        "reliability_flag_rows_written": len(flag_rows),
    }
    LOG_JSON.write_text(json.dumps(log, indent=2), encoding="utf-8")

    print(f"Cleaned rows: {len(parsed_records)} | Total columns: {len(out_cols)}")
    print(f"State whitespace fixed: {state_ws_fixed} | District whitespace fixed: {district_ws_fixed} | Maharastra->Maharashtra: {len(state_fixes)}")
    print(f"Duplicate anomaly rows flagged: {len(duplicate_anomaly_rows)}")
    print(f"Reliability flags logged: {len(flag_rows):,} rows ({n_suppressed_total:,} suppressed, {n_low_sample_total:,} low-sample)")
    print(f"Saved: {CLEAN_CSV}")


if __name__ == "__main__":
    main()
