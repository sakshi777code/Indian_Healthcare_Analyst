"""
Step 02 — Inspect and Validate Source Data (NFHS-5 District Dataset)
Uses Python standard library so auditing runs with zero external dependencies.
Never modifies data/raw/nfhs5_raw.csv.
"""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "raw" / "nfhs5_raw.csv"
OUT_JSON = BASE_DIR / "reports" / "validation" / "source_validation_report.json"
OUT_MD = BASE_DIR / "reports" / "validation" / "source_validation_report.md"

PAREN_RE = re.compile(r"^\(\s*([+-]?\d+(?:\.\d+)?)\s*\)$")
NUM_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main():
    with RAW_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)

    n_rows = len(rows)
    n_cols = len(header)
    row_lengths = Counter(len(r) for r in rows)

    # Identify index, key, and indicator columns
    index_col_name = header[0] if header[0] == "" else None
    indicator_cols = [c for c in header if c not in ("", "district", "state_ut")]

    # Inspect state/ut whitespace & spelling anomalies
    raw_states = [r[header.index("state_ut")] for r in rows]
    stripped_states = [s.strip() for s in raw_states]
    ws_states = sorted({s for s in raw_states if s != s.strip()})
    state_counts = Counter(stripped_states)

    # Inspect district whitespace & duplicate district names
    raw_districts = [r[header.index("district")] for r in rows]
    stripped_districts = [d.strip() for d in raw_districts]
    ws_districts_count = sum(1 for d in raw_districts if d != d.strip())
    district_name_counts = Counter(stripped_districts)
    repeated_district_names = {k: v for k, v in sorted(district_name_counts.items()) if v > 1}

    # Check (state_ut, district) composite key uniqueness
    key_pairs = [(stripped_states[i], stripped_districts[i]) for i in range(n_rows)]
    dup_keys = {f"{k[0]} | {k[1]}": v for k, v in Counter(key_pairs).items() if v > 1}

    # Check identical metric vectors (detect cross-state copy anomalies like Chandel!)
    metric_indices = [header.index(c) for c in indicator_cols]
    sig_map = defaultdict(list)
    for i, r in enumerate(rows):
        sig = tuple(r[j].strip() for j in metric_indices)
        sig_map[sig].append((i, stripped_states[i], stripped_districts[i]))
    identical_metric_rows = [
        [{"source_row_id": x[0], "state_ut": x[1], "district": x[2]} for x in grp]
        for grp in sig_map.values()
        if len(grp) > 1
    ]

    # Classify every indicator cell
    col_stats = {}
    total_cells = 0
    total_star = 0
    total_paren = 0
    total_blank = 0
    total_invalid = 0

    for c in indicator_cols:
        idx = header.index(c)
        n_star = 0
        n_paren = 0
        n_blank = 0
        n_numeric = 0
        n_invalid = 0
        invalid_samples = []
        vals = []
        for r in rows:
            raw_val = r[idx].strip()
            total_cells += 1
            if raw_val == "":
                n_blank += 1
                total_blank += 1
            elif raw_val == "*":
                n_star += 1
                total_star += 1
            elif PAREN_RE.match(raw_val):
                n_paren += 1
                total_paren += 1
                vals.append(float(PAREN_RE.match(raw_val).group(1)))
            elif NUM_RE.match(raw_val):
                n_numeric += 1
                vals.append(float(raw_val))
            else:
                n_invalid += 1
                total_invalid += 1
                if len(invalid_samples) < 5:
                    invalid_samples.append(raw_val)

        col_stats[c] = {
            "standard_numeric": n_numeric,
            "low_sample_paren": n_paren,
            "suppressed_star": n_star,
            "blank": n_blank,
            "invalid": n_invalid,
            "missing_or_suppressed_pct": round(100.0 * (n_star + n_blank) / n_rows, 2),
            "low_sample_pct": round(100.0 * n_paren / n_rows, 2),
            "min": round(min(vals), 2) if vals else None,
            "max": round(max(vals), 2) if vals else None,
            "invalid_samples": invalid_samples,
        }

    top_suppressed = sorted(
        col_stats.items(),
        key=lambda kv: kv[1]["suppressed_star"] + kv[1]["blank"],
        reverse=True,
    )[:15]
    top_low_sample = sorted(
        col_stats.items(),
        key=lambda kv: kv[1]["low_sample_paren"],
        reverse=True,
    )[:10]

    # Check percentage columns out of [0, 100]
    non_pct_cols = {
        "households_surveyed", "women_interviewed", "men_interviewed",
        "sex_ratio_total", "sex_ratio_at_birth", "public_delivery_out_of_pocket_cost",
    }
    pct_out_of_range = {
        c: {"min": s["min"], "max": s["max"]}
        for c, s in col_stats.items()
        if c not in non_pct_cols and s["min"] is not None and (s["min"] < 0 or s["max"] > 100)
    }

    report = {
        "source_file": str(RAW_PATH.relative_to(BASE_DIR)).replace("\\", "/"),
        "sha256": sha256_file(RAW_PATH),
        "row_count": n_rows,
        "column_count": n_cols,
        "indicator_count": len(indicator_cols),
        "has_unnamed_index_col": index_col_name == "",
        "row_length_distribution": {str(k): v for k, v in row_lengths.items()},
        "unique_states_uts": len(state_counts),
        "states_with_whitespace": ws_states,
        "state_district_counts": dict(sorted(state_counts.items())),
        "districts_with_whitespace_count": ws_districts_count,
        "repeated_district_names_across_states": repeated_district_names,
        "duplicate_state_district_keys": dup_keys,
        "identical_metric_row_groups": identical_metric_rows,
        "cell_audit": {
            "total_indicator_cells": total_cells,
            "suppressed_star_cells": total_star,
            "low_sample_paren_cells": total_paren,
            "blank_cells": total_blank,
            "invalid_non_numeric_cells": total_invalid,
            "suppressed_pct": round(100.0 * total_star / total_cells, 2),
            "low_sample_pct": round(100.0 * total_paren / total_cells, 2),
        },
        "pct_columns_out_of_0_100": pct_out_of_range,
        "top_15_suppressed_indicators": [
            {"indicator": k, **v} for k, v in top_suppressed
        ],
        "top_10_low_sample_indicators": [
            {"indicator": k, **v} for k, v in top_low_sample
        ],
        "column_stats": col_stats,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Write human-readable Markdown summary
    md = [
        "# 02 — Source Data Inspection & Validation Report",
        "",
        f"- **Source file:** `{report['source_file']}`",
        f"- **SHA-256:** `{report['sha256']}`",
        f"- **Rows:** `{n_rows}` districts",
        f"- **Columns:** `{n_cols}` total (`1` unnamed index + `2` identifiers + `{len(indicator_cols)}` healthcare indicators)",
        f"- **Unique States/UTs (after trimming whitespace):** `{len(state_counts)}`",
        f"- **Composite key `(state_ut, district)` duplicates:** `{len(dup_keys)}`",
        f"- **Identical metric-vector row groups (data anomaly check):** `{len(identical_metric_rows)}`",
        f"- **Indicator cells audited:** `{total_cells:,}`",
        f"  - Suppressed (`*`, <25 unweighted cases): `{total_star:,}` ({report['cell_audit']['suppressed_pct']}%)",
        f"  - Low-sample (`(value)`, 25–49 unweighted cases): `{total_paren:,}` ({report['cell_audit']['low_sample_pct']}%)",
        f"  - Blank cells: `{total_blank:,}`",
        f"  - Unexpected non-numeric tokens: `{total_invalid:,}`",
        f"- **Percentage indicators outside [0, 100]:** `{len(pct_out_of_range)}`",
        "",
        "## Data Quality Anomalies Found",
        "",
        f"1. **Leading/trailing whitespace in `state_ut`:** `{ws_states}`",
        f"2. **Leading/trailing whitespace in `district`:** `{ws_districts_count}` district values have trailing/leading spaces.",
        f"3. **Spelling variation in `state_ut`:** Check `Maharastra` vs `Maharashtra` (and exact NFHS-5 source labels).",
        f"4. **Same district name appearing in multiple states ({len(repeated_district_names)} names):** `{', '.join(f'{k} ({v})' for k, v in repeated_district_names.items())}` — mostly genuine homonymous districts (e.g., Aurangabad in Bihar & Maharashtra; Hamirpur in HP & UP; Bilaspur in Chhattisgarh & HP; Pratapgarh in Rajasthan & UP; Bijapur in Chhattisgarh & Karnataka; Balrampur in Chhattisgarh & UP; Raigarh in Chhattisgarh & Maharashtra).",
        "5. **Identical Metric Vector Groups (Critical Data Integrity Finding!):**",
    ]
    for grp in identical_metric_rows:
        md.append("   - " + " **vs.** ".join(f"`row {x['source_row_id']}: {x['district']} ({x['state_ut']})`" for x in grp))
    if not identical_metric_rows:
        md.append("   - None detected.")

    md += [
        "",
        "## Top 15 Indicators with Suppressed Values (`*`)",
        "",
        "| Indicator | Suppressed (`*`) | Missing % | Low-Sample `(...)` | Min | Max |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for k, v in top_suppressed:
        md.append(f"| `{k}` | {v['suppressed_star']} | {v['missing_or_suppressed_pct']}% | {v['low_sample_paren']} | {v['min']} | {v['max']} |")

    md += [
        "",
        "## Top 10 Indicators with Low-Sample Estimates `(25–49 cases)`",
        "",
        "| Indicator | Low-Sample `(...)` | Low-Sample % | Suppressed (`*`) | Min | Max |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for k, v in top_low_sample:
        md.append(f"| `{k}` | {v['low_sample_paren']} | {v['low_sample_pct']}% | {v['suppressed_star']} | {v['min']} | {v['max']} |")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Rows: {n_rows} | Cols: {n_cols} | Indicators: {len(indicator_cols)} | States/UTs: {len(state_counts)}")
    print(f"Whitespace states: {ws_states}")
    print(f"Duplicate (state, district) keys: {len(dup_keys)}")
    print(f"Repeated district names across states ({len(repeated_district_names)}): {repeated_district_names}")
    print(f"Identical metric vector groups: {identical_metric_rows}")
    print(f"Suppressed (*): {total_star:,} ({report['cell_audit']['suppressed_pct']}%) | Low-sample (...): {total_paren:,} ({report['cell_audit']['low_sample_pct']}%) | Invalid: {total_invalid}")
    print(f"Percentage cols out of [0,100]: {pct_out_of_range}")
    print(f"Saved: {OUT_MD}")


if __name__ == "__main__":
    main()
