"""
ATC Clean Core Assessment Dashboard Generator
==============================================
Parses an ATC findings ZIP export and generates a self-contained HTML dashboard
in SAP Horizon look & feel, covering:

  - Run metadata header
  - KPI summary: total score, potential score, level distribution
  - Top packages by technical debt score (bar chart)
  - Top objects by technical debt score
  - Top objects by Level D (Priority 1) findings
  - Top referenced SAP objects by impact
  - Per top-package: top 3 referenced SAP objects
  - Potential score analysis (successor-available findings)

Usage:
  python scripts/generate_dashboard.py <path-to-atc-zip> [--out <output.html>] [--top <N>]

In-scope check classes (per KPI definition):
  CL_YCM_CC_CHECK_API_USAGE        Usage of APIs
  CL_CI_TEST_CRITICAL_STATEMENTS   Critical statements
  CL_CI_TEST_ADMISSIBLE_ENHANCM    Allowed SAP enhancement technologies
"""

import argparse
import csv
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

IN_SCOPE_CHECKS = {
    "CL_YCM_CC_CHECK_API_USAGE",
    "CL_CI_TEST_CRITICAL_STATEMENTS",
    "CL_CI_TEST_ADMISSIBLE_ENHANCM",
}

PRIO_WEIGHT = {"1": 10, "2": 5, "3": 1}
PRIO_LABEL  = {"1": "Error (P1)", "2": "Warning (P2)", "3": "Info (P3)"}
LEVEL_LABEL = {"1": "Level D", "2": "Level C", "3": "Level B"}
LEVEL_COLOR = {"1": "#bb0000", "2": "#e76500", "3": "#0070f2"}

# Human-readable labels for ATC message codes shown in the Level D investigation panel.
MSG_LABEL = {
    "ENHINVALD":  "Enhancement not allowed",
    "UPDATE":     "Direct table write (INSERT/UPDATE/DELETE)",
    "SELECT":     "Direct table read (SELECT)",
    "DB_TAB_CDS": "Direct table access via CDS",
    "TC_CLA":     "Table cluster access",
    "CLSSIC":     "Classic API — should not be used",
    "INTRNL":     "Internal object — not released for customer use",
    "SBMT_PROG":  "SUBMIT program",
    "0010":       "Not allowed in ABAP for Cloud Development",
}

# Object types that can be set to ABAP Cloud Language Version (Level A capable).
# These are repository object types that the ABAP development environment allows
# to run under the restricted "ABAP for Cloud Development" language version.
# All other types (PROG, SSFO, SFPF, VIEW, WAPA, ENHO, FUGS, FUGX, …) are capped
# at Level B* — their technical debt score can reach 0 but they cannot be placed
# under ABAP Cloud Language Version technically.
#
# Two sets are defined per object-set mode (see --object-set):
#   *_RISE  — the default, aligned with the RISE with SAP Methodology Dashboard
#             (SAP Note 3761018). This drives every KPI and MUST stay RISE-aligned.
#   *_BROAD — an opt-in alternative that additionally counts structural
#             DDIC types (TABL, DTEL) and enhancement spot elements (ENHS, ENHX).
#             NOT aligned with the RISE Dashboard — emitted with a warning + banner.
LEVEL_A_CAPABLE_RISE = {
    "BDEF",  # behavior definition (RAP-native, designed for ABAP Cloud Development)
    "CLAS",  # ABAP class
    "INTF",  # ABAP interface
    "FUNC",  # function module (when counted individually, see FUGR/FUNC logic)
    "FUGR",  # function group (only when all sub-objects are FUNC; kept for pkg-level)
    "DDLS",  # CDS view / data definition
    "DTEL",  # data element (not a focus type but can carry ABAP Cloud Language Version)
    # Note: TABL is not a focus type (excluded from KPIs per RISE Dashboard).
    # Note: DOMA is a non-focus type (excluded from KPIs) — not listed here
}

LEVEL_A_CAPABLE_BROAD = {
    "CLAS",  # ABAP class
    "INTF",  # ABAP interface
    "FUNC",  # function module
    "FUGR",  # function group
    "DDLS",  # CDS view / data definition
    "TABL",  # database table / structure
    "DTEL",  # data element
}

# "Focus object types" — the curated set of logic-bearing object types used for all
# KPI calculations (Technical Debt Score, Clean Core Level distribution, etc.).
# Defined by SAP Note 3761018 (Version 3, released 02.09.2026) as the 10 official
# focus object types for the RISE with SAP Methodology Dashboard.
# Non-logic-bearing types (DTEL, DOMA, TABL, TTYP, …) are tracked but excluded from KPIs.
FOCUS_OBJECT_TYPES_RISE = {
    "BDEF",  # behavior definition (added per SAP Note 3761018)
    "CLAS",  # ABAP class
    "INTF",  # ABAP interface
    "FUNC",  # function module (individually counted, see FUGR/FUNC logic)
    "FUGR",  # function group
    "FUGX",  # function group with customer include (customer part)
    "PROG",  # program / include
    "DDLS",  # CDS view / data definition
    "ENHO",  # enhancement implementation
    "SXCI",  # business add-in implementation (added per SAP Note 3761018)
}

# Broad exploratory set — NOT RISE-aligned (not a strict superset). Adds DDIC types and
# enhancement spot elements; drops BDEF/SXCI. Selected only with --object-set broad.
FOCUS_OBJECT_TYPES_BROAD = {
    "CLAS",  # ABAP class
    "INTF",  # ABAP interface
    "FUNC",  # function module
    "FUGR",  # function group
    "FUGX",  # function group extension
    "PROG",  # program / include
    "DDLS",  # CDS view / data definition
    "TABL",  # database table / structure
    "DTEL",  # data element
    "ENHO",  # enhancement implementation
    "ENHS",  # enhancement spot
    "ENHX",  # enhancement spot extension element
}

# Active sets — default to RISE. main() reassigns these to the BROAD variants when
# --object-set broad is passed, BEFORE aggregate() runs. All code references the
# active names below, so the toggle needs no further plumbing.
LEVEL_A_CAPABLE_TYPES = LEVEL_A_CAPABLE_RISE
FOCUS_OBJECT_TYPES = FOCUS_OBJECT_TYPES_RISE

DATA_DIR = Path(__file__).parent / "data"


# ---------------------------------------------------------------------------
# Cloudification Repository loader
# ---------------------------------------------------------------------------

def load_cr_lookup() -> tuple[dict, dict, dict]:
    """
    Returns:
      released_lookup  keyed by (obj_type, obj_name) -> True
      classic_lookup   keyed by (obj_type, obj_name) -> True
      cr_detail        keyed by (obj_type, obj_name) -> full CR entry dict
    """
    released_lookup = {}
    classic_lookup  = {}
    cr_detail       = {}

    release_file = DATA_DIR / "objectReleaseInfo_PCELatest.json"
    class_file   = DATA_DIR / "objectClassifications_SAP.json"

    if release_file.exists():
        data = json.loads(release_file.read_text(encoding="utf-8"))
        for item in data.get("objectReleaseInfo", []):
            key = (item.get("objectType", ""), item.get("objectKey", ""))
            cr_detail[key] = item
            if item.get("state") == "released":
                released_lookup[key] = True

    if class_file.exists():
        data = json.loads(class_file.read_text(encoding="utf-8"))
        for item in data.get("objectClassifications", []):
            key = (item.get("objectType", ""), item.get("objectKey", ""))
            if key not in cr_detail:
                cr_detail[key] = item
            if item.get("state") == "classicAPI":
                classic_lookup[key] = True

    return released_lookup, classic_lookup, cr_detail


def load_cr_metadata() -> dict:
    meta_file = DATA_DIR / "cr_metadata.json"
    if meta_file.exists():
        return json.loads(meta_file.read_text(encoding="utf-8"))
    return {}


# ---------------------------------------------------------------------------
# Production Usage Data (AGSCCL_OBJECT) — optional enrichment (--usage)
# ---------------------------------------------------------------------------
# Enrichment only: usage data NEVER changes the Technical Debt Score or the
# Clean Core level distribution. It adds execution-frequency context to objects.

# Mapping from usage-file OBJ_TYPE to dashboard effective type.
_USAGE_TYPE_MAP = {
    "FUNC": "FUNC",    # LIMU function module -> promoted FUNC in dashboard
    "PROG": "PROG",    # R3TR program
    "CLAS": "CLAS",    # R3TR class
    "FUGR": "FUGR",    # R3TR function group
}

# Types that CCLM tracks execution for (directly executable ABAP objects).
_TRACKABLE_TYPES = {"FUNC", "PROG", "CLAS", "FUGR"}


def parse_usage_data(usage_path: str) -> dict:
    """
    Parse an AGSCCL_OBJECT export (XLSX inside a ZIP, bare XLSX, or pre-converted CSV).

    Returns a dict keyed by (obj_name, eff_type) -> {
        "exec_freq": float,       # 0.0–1.0 ratio of days used
        "last_used": str or "",   # ISO date string
        "code_origin": str,       # CUST / PART / SAP
    }
    For CLAS objects, METH sub-object usage is aggregated into the parent class.
    """
    usage_file = Path(usage_path)

    suffix = usage_file.suffix.lower()
    if suffix == ".csv":
        return _parse_usage_csv(usage_file)
    if suffix not in {".zip", ".xlsx"}:
        print(f"  Warning: unsupported usage file format: {usage_file.suffix}", file=sys.stderr)
        return {}

    # Usage exports may contain customer data. Keep extraction/conversion in one
    # private temporary directory and remove it on success or failure.
    with tempfile.TemporaryDirectory(prefix="usage_") as directory:
        xlsx_path = usage_file
        if suffix == ".zip":
            with zipfile.ZipFile(usage_file) as zf:
                xlsx_names = [n for n in zf.namelist() if n.lower().endswith(".xlsx")]
                if not xlsx_names:
                    print(f"  Warning: no XLSX found in {usage_file.name}", file=sys.stderr)
                    return {}
                xlsx_path = Path(directory) / Path(xlsx_names[0]).name
                xlsx_path.write_bytes(zf.read(xlsx_names[0]))
        csv_path = Path(directory) / "usage.csv"
        try:
            subprocess.run(
                ["xlsx2csv", str(xlsx_path), str(csv_path)],
                check=True, capture_output=True, timeout=600
            )
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            csv_path = _xlsx_to_csv_openpyxl(xlsx_path, csv_path)
            if csv_path is None:
                return {}

        return _parse_usage_csv(csv_path)


def _xlsx_to_csv_openpyxl(xlsx_path: Path, csv_path: Path):
    """Fallback XLSX->CSV conversion using openpyxl read-only mode."""
    try:
        from openpyxl import load_workbook
    except ImportError:
        print("  Warning: openpyxl not available for XLSX parsing", file=sys.stderr)
        return None

    wb = load_workbook(str(xlsx_path), read_only=True, data_only=True)
    try:
        ws = wb.active
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for row in ws.iter_rows(values_only=True):
                writer.writerow(row)
    finally:
        wb.close()
    return csv_path


def _parse_usage_csv(csv_path: Path) -> dict:
    """Parse the converted CSV and build the usage lookup dict."""
    lookup = {}
    meth_by_class = defaultdict(list)

    with open(csv_path, "r", encoding="utf-8-sig", errors="replace") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return {}
        required = {"OBJ_TYPE", "OBJ_NAME", "EXECFREQUENCY"}
        if not required.issubset(set(reader.fieldnames)):
            print(f"  Warning: usage CSV missing required columns: {required - set(reader.fieldnames)}",
                  file=sys.stderr)
            return {}

        for row in reader:
            obj_type = (row.get("OBJ_TYPE") or "").strip()
            obj_name = (row.get("OBJ_NAME") or "").strip()
            exec_freq_raw = row.get("EXECFREQUENCY", "")
            last_used_raw = (row.get("LAST_USED") or "").strip()
            code_origin = (row.get("CODE_ORIGIN") or "").strip()

            if not obj_name:
                continue
            try:
                exec_freq = float(exec_freq_raw) if exec_freq_raw else 0.0
            except (ValueError, TypeError):
                exec_freq = 0.0
            last_used = _normalize_date(last_used_raw)

            if obj_type == "METH":
                parts = obj_name.split()
                if parts:
                    meth_by_class[parts[0]].append((exec_freq, last_used))
                continue

            eff_type = _USAGE_TYPE_MAP.get(obj_type)
            if eff_type is None:
                continue

            key = (obj_name, eff_type)
            existing = lookup.get(key)
            if existing is None or exec_freq > existing["exec_freq"]:
                lookup[key] = {
                    "exec_freq": exec_freq,
                    "last_used": last_used,
                    "code_origin": code_origin,
                }

    for class_name, meth_data in meth_by_class.items():
        key = (class_name, "CLAS")
        max_freq = max((freq for freq, _ in meth_data), default=0.0)
        latest_used = max((lu for _, lu in meth_data if lu), default="")
        existing = lookup.get(key)
        if existing is None:
            lookup[key] = {"exec_freq": max_freq, "last_used": latest_used, "code_origin": ""}
        else:
            if max_freq > existing["exec_freq"]:
                existing["exec_freq"] = max_freq
            if latest_used > existing["last_used"]:
                existing["last_used"] = latest_used

    return lookup


def _normalize_date(raw: str) -> str:
    """Convert various date formats to YYYY-MM-DD or empty string."""
    if not raw or raw.lower() in ("nat", "none", ""):
        return ""
    raw = raw.strip()
    if len(raw) == 8 and raw[2] == "-" and raw[5] == "-":
        try:
            m, d, y = raw.split("-")
            year = int(y)
            if year < 100:
                year += 2000
            return f"{year:04d}-{m}-{d}"
        except (ValueError, IndexError):
            pass
    if len(raw) == 10 and raw[4] == "-" and raw[7] == "-":
        return raw
    return raw


def _usage_label(freq: float, last_used: str = "") -> str:
    """Convert exec frequency ratio to a human-readable usage band label."""
    if freq <= 0:
        return "None" if last_used else "Unknown"
    elif freq < 0.01:
        return "Rare"
    elif freq < 0.05:
        return "Low"
    elif freq < 0.20:
        return "Medium"
    elif freq < 0.60:
        return "High"
    else:
        return "Daily"


def _usage_color(band: str) -> str:
    """Return a CSS color for the usage band label."""
    return {
        "Daily":   "#bb0000",
        "High":    "#d04a02",
        "Medium":  "#e76500",
        "Low":     "#0070f2",
        "Rare":    "#5b738b",
        "None":    "#6a6d70",
        "Unknown": "#6a6d70",
        "N/A":     "#d9d9d9",
        "N/T":     "#d9d9d9",
    }.get(band, "#d9d9d9")


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def parse_zip(zip_path: str):
    """
    Returns:
      settings  - dict of run metadata from atc_settings.xml
      findings  - list of dicts, one per in-scope finding
      excluded  - count of out-of-scope findings
      incl_xref - dict of shared ABAP includes (2+ parents) for Fix-Once Leverage
    """
    settings = {}
    findings = []
    excluded = 0
    # Track includes across ALL findings (incl. out-of-scope) for Fix-Once Leverage.
    _incl_to_parents  = defaultdict(set)   # sub_name -> set of (obj_type, obj_name)
    _incl_to_packages = defaultdict(set)   # sub_name -> set of package names
    _incl_findings    = defaultdict(list)  # sub_name -> list of in-scope finding dicts

    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()

        # settings
        if "atc_settings.xml" in names:
            root = ET.fromstring(zf.read("atc_settings.xml").decode("utf-8"))
            s = root.find("atc_settings")
            if s is not None:
                for child in s:
                    settings[child.tag] = child.text or ""

        # findings files
        finding_files = sorted(n for n in names if n.startswith("atc_findings_") and n.endswith(".xml"))
        if not finding_files:
            raise ValueError(
                "No atc_findings_*.xml files found in the ZIP — this does not look like an "
                f"ATC findings export. ZIP contains: {names[:10]}"
            )
        for fname in finding_files:
            root = ET.fromstring(zf.read(fname).decode("utf-8"))
            for f in root.findall(".//finding"):
                check = (f.findtext("check_class") or "").upper()
                sub_type_raw = f.findtext("sub_type") or ""
                sub_name_raw = f.findtext("sub_name") or ""
                obj_type_raw = f.findtext("obj_type") or ""
                obj_name_raw = f.findtext("obj_name") or ""
                pkg_raw      = f.findtext("package_name") or ""

                # Track include cross-references for ALL findings (regardless of scope),
                # so Fix-Once Leverage sees every parent an include is reported under.
                if sub_type_raw == "INCL" and sub_name_raw:
                    _incl_to_parents[sub_name_raw].add((obj_type_raw, obj_name_raw))
                    _incl_to_packages[sub_name_raw].add(pkg_raw)

                if check not in IN_SCOPE_CHECKS:
                    excluded += 1
                    continue
                finding_dict = {
                    "priority":    f.findtext("priority") or "",
                    "obj_type":    obj_type_raw,
                    "obj_name":    obj_name_raw,
                    "sub_type":    sub_type_raw,
                    "sub_name":    sub_name_raw,
                    "package":     pkg_raw,
                    "ref_type":    f.findtext("ref_obj_type") or "",
                    "ref_name":    f.findtext("ref_obj_name") or "",
                    "check_class": check,
                    "msg_code":    f.findtext("message_code") or "",
                    "has_successor": (f.findtext("message_code") or "").endswith("_SUC"),
                }
                findings.append(finding_dict)

                # Track in-scope findings per include for the Fix-Once score math.
                if sub_type_raw == "INCL" and sub_name_raw:
                    _incl_findings[sub_name_raw].append(finding_dict)

    # Build include cross-reference: only shared includes (reported under 2+ parents).
    incl_xref = {}
    for incl_name, parents in _incl_to_parents.items():
        if len(parents) >= 2:
            # Deduplicate findings by (check_class, msg_code, ref_name, priority) so the
            # "unique" score reflects the include's real debt, not the per-parent copies.
            unique_issues = set()
            prio_counts = {"1": 0, "2": 0, "3": 0}
            for fd in _incl_findings.get(incl_name, []):
                issue_key = (fd["check_class"], fd["msg_code"], fd["ref_name"], fd["priority"])
                if issue_key not in unique_issues:
                    unique_issues.add(issue_key)
                    if fd["priority"] in prio_counts:
                        prio_counts[fd["priority"]] += 1

            n_parents = len(parents)
            unique_score = weighted_score(prio_counts["1"], prio_counts["2"], prio_counts["3"])
            inflated_score = unique_score * n_parents
            savings = inflated_score - unique_score

            incl_xref[incl_name] = {
                "name": incl_name,
                "parents": sorted(parents),
                "packages": sorted(_incl_to_packages.get(incl_name, set())),
                "n_parents": n_parents,
                "n_packages": len(_incl_to_packages.get(incl_name, set())),
                "total_findings": len(_incl_findings.get(incl_name, [])),
                "unique_findings": len(unique_issues),
                "p1": prio_counts["1"],
                "p2": prio_counts["2"],
                "p3": prio_counts["3"],
                "unique_score": unique_score,
                "inflated_score": inflated_score,
                "savings": savings,
                "savings_pct": round(savings / inflated_score * 100, 1) if inflated_score else 0.0,
            }

    return settings, findings, excluded, incl_xref


# ---------------------------------------------------------------------------
# Scoring & aggregation
# ---------------------------------------------------------------------------

def weighted_score(p1: int, p2: int, p3: int) -> int:
    return p1 * 10 + p2 * 5 + p3 * 1


def aggregate(findings: list, released_lookup: dict, classic_lookup: dict, cr_detail: dict):
    """
    Returns a big dict with all aggregated data needed for the dashboard.
    Only findings for FOCUS_OBJECT_TYPES are counted in KPIs (score, level distribution).
    Non-focus objects are tracked separately and reported in the run bar but not in any KPI.
    """
    # Message codes that indicate table write access (P1 Error)
    TABL_WRITE_CODES = {"UPDATE", "UPDATE_SUC"}
    # Message codes that indicate table read access (P2 Warning)
    TABL_READ_CODES  = {"SELECT", "SELECT_SUC", "DB_TAB_CDS", "DB_TAB_SUC"}

    # per-object counters (focus types only)
    obj_prio      = defaultdict(lambda: {"1": 0, "2": 0, "3": 0})
    obj_pkg       = {}
    obj_type      = {}
    obj_suc       = defaultdict(lambda: {"1": 0, "2": 0, "3": 0})  # _SUC findings per obj
    obj_pot_score = defaultdict(int)  # accumulates residual score after successor migration

    # non-focus objects: tracked for the run bar, excluded from all KPIs
    non_focus_objs  = {}   # (obj_name, eff_type) -> {"package": ..., "type": ...}
    non_focus_prio  = defaultdict(lambda: {"1": 0, "2": 0, "3": 0})

    # per-object successor detail: list of (ref_type, ref_name, access_mode, prio, cr_entry)
    obj_suc_detail = defaultdict(list)
    obj_p1_nonsuc_detail = defaultdict(list)   # P1 findings without successors, per (obj_name, eff_type)

    # per-package counters
    pkg_prio   = defaultdict(lambda: {"1": 0, "2": 0, "3": 0})
    pkg_suc    = defaultdict(lambda: {"1": 0, "2": 0, "3": 0})

    # referenced SAP objects (global) — keyed by (ref_name, access_mode) for TABL
    ref_impact  = defaultdict(int)
    ref_custom  = defaultdict(set)
    ref_type_map = {}               # display_ref_name -> ref_obj_type

    # referenced SAP objects that have a known successor (_SUC findings only)
    ref_suc_impact   = defaultdict(int)
    ref_suc_custom   = defaultdict(set)   # display_ref -> set of obj_names
    ref_suc_packages = defaultdict(set)   # display_ref -> set of package names
    ref_suc_count    = defaultdict(int)   # display_ref -> number of _SUC findings

    # per-package: ref_name -> score within package
    pkg_ref_impact = defaultdict(lambda: defaultdict(int))
    # per-package × per-ref detail so the client package filter can EXACTLY reduce
    # the referenced-SAP-object tables (re-sum + re-rank over matched packages, not a
    # row-hide). objs are sets for distinct-object counts; suc mirrors the "with
    # successor" table (impact, finding count, distinct objects).
    pkg_ref_objs       = defaultdict(lambda: defaultdict(set))
    pkg_ref_suc_impact = defaultdict(lambda: defaultdict(int))
    pkg_ref_suc_objs   = defaultdict(lambda: defaultdict(set))
    pkg_ref_suc_find   = defaultdict(lambda: defaultdict(int))
    pkg_pot_score  = defaultdict(int)  # accumulates residual score per package
    # headline-basis potential reduction per package (Σ = potential_reduction).
    # Distinct from (score - pkg_pot_score): DPRCTD_SUC findings feed pkg_pot_score
    # but not pkg_prio, so this reduction reproduces the headline potential exactly.
    pkg_pot_reduction = defaultdict(int)

    # successor potential score
    suc_potential_released = 0  # score reduction if successor is released (-> 0 pts)
    suc_potential_classic  = 0  # score reduction if successor is classic (-> 1 pt)
    suc_unknown_score      = 0  # score from _SUC findings where CR lookup gives no info

    for f in findings:
        raw_obj_type = f["obj_type"]
        raw_obj_name = f["obj_name"]
        sub_type     = f.get("sub_type", "")
        sub_name     = f.get("sub_name", "")

        # FUGR/FUNC remapping: when the ATC finding is on a function module
        # (sub_type == FUNC) inside a function group (obj_type == FUGR), count
        # it under the individual function module (sub_name) rather than the
        # function group. This matches the RISE Dashboard logic.
        # For other FUGR sub-objects (INCL, etc.) and exotic types (FUGX, FUGS),
        # keep the original function group as the object key.
        if raw_obj_type == "FUGR" and sub_type == "FUNC" and sub_name:
            obj_name  = sub_name
            eff_type  = "FUNC"
        else:
            obj_name  = raw_obj_name
            eff_type  = raw_obj_type

        # Use (name, type) as the composite key — same object name with different
        # obj_types in the ATC export are distinct objects (matches RISE Dashboard logic).
        obj = (obj_name, eff_type)

        pkg  = f["package"] or "UNKNOWN"
        prio  = f["priority"]
        ref   = f["ref_name"]
        rtype = f["ref_type"]
        msg   = f["msg_code"]

        # Object Type Harmonization: only "focus" (logic-bearing) object types count
        # toward KPIs. Non-focus types (VIEW, SSFO, SFPF, FUGS, DOMA, WAPA, …) are
        # tracked in a separate counter and shown in the run bar but excluded from all
        # score and level calculations. Aligns with RISE Dashboard (September 2026).
        if eff_type not in FOCUS_OBJECT_TYPES:
            if msg != "DPRCTD_SUC":
                non_focus_prio[obj][prio] += 1
            non_focus_objs[obj] = {"package": pkg, "type": eff_type}
            continue

        obj_pkg[obj]  = pkg
        obj_type[obj] = eff_type

        # DPRCTD_SUC findings are not counted in the Technical Debt Score — they
        # carry a known successor and are only tracked for potential score calculation.
        # All other findings (including other _SUC codes like SELECT_SUC, TC_CLA_SUC)
        # are counted normally. This matches RISE Dashboard behaviour.
        if msg != "DPRCTD_SUC":
            obj_prio[obj][prio] += 1
            pkg_prio[pkg][prio] += 1

        pts = PRIO_WEIGHT.get(prio, 0)

        # Determine access mode for TABL references
        if rtype == "TABL":
            if msg in TABL_WRITE_CODES or (f["has_successor"] and msg.replace("_SUC","") in {"UPDATE"}):
                access_mode = "Write"
            elif msg in TABL_READ_CODES or (f["has_successor"] and msg.replace("_SUC","") in {"SELECT","DB_TAB"}):
                access_mode = "Read"
            else:
                access_mode = "Read"  # default for TABL
            display_ref = f"{ref} (TABL, {access_mode})"
        else:
            access_mode = ""
            display_ref = ref

        if ref:
            ref_impact[display_ref] += pts
            ref_custom[display_ref].add(obj)
            pkg_ref_impact[pkg][display_ref] += pts
            pkg_ref_objs[pkg][display_ref].add(obj)
            if display_ref not in ref_type_map:
                ref_type_map[display_ref] = rtype
            if f["has_successor"]:
                ref_suc_impact[display_ref] += pts
                ref_suc_custom[display_ref].add(obj)
                ref_suc_packages[display_ref].add(pkg)
                ref_suc_count[display_ref] += 1
                pkg_ref_suc_impact[pkg][display_ref] += pts
                pkg_ref_suc_objs[pkg][display_ref].add(obj)
                pkg_ref_suc_find[pkg][display_ref] += 1

        if f["has_successor"]:
            obj_suc[obj][prio] += 1
            pkg_suc[pkg][prio] += 1
            cr_key = (rtype, ref)
            cr_entry = cr_detail.get(cr_key, {})
            if cr_key in released_lookup:
                suc_potential_released += pts
                residual = 0
            elif cr_key in classic_lookup:
                suc_potential_classic += max(0, pts - 1)
                residual = 1
            else:
                suc_potential_classic += max(0, pts - 1)
                residual = 1

            # headline-basis reduction for this finding (Σ over pkg = potential_reduction)
            pkg_pot_reduction[pkg] += (pts - residual)

            # TABL write with CDS successor → flag as insufficient for write operations
            is_tabl_write = (rtype == "TABL" and access_mode == "Write")
            suc_class = cr_entry.get("successorClassification", "")
            successors = cr_entry.get("successors", [])
            suc_concept = cr_entry.get("successorConceptName", "")
            # CDS successors cover read but not write
            suc_is_cds_only = any(
                s.get("objectType", "") in ("CDS_STOB", "DDLS") for s in successors
            ) and not any(
                s.get("objectType", "") not in ("CDS_STOB", "DDLS") for s in successors
            )
            write_warning = is_tabl_write and (suc_is_cds_only or suc_class == "concept")

            obj_pot_score[obj] += residual
            pkg_pot_score[pkg] += residual

            # Store detail for show-more panel
            obj_suc_detail[obj].append({
                "ref_type":    rtype,
                "ref_name":    ref,
                "access_mode": access_mode,
                "display_ref": display_ref,
                "prio":        prio,
                "msg":         msg,
                "suc_class":   suc_class,
                "successors":  successors,
                "suc_concept": suc_concept,
                "write_warning": write_warning,
                "cr_state":    cr_entry.get("state", ""),
            })
        else:
            obj_pot_score[obj] += pts
            pkg_pot_score[pkg] += pts
            if prio == "1":
                obj_p1_nonsuc_detail[obj].append({
                    "ref_name":    ref,
                    "ref_type":    rtype,
                    "access_mode": access_mode,
                    "display_ref": display_ref,
                    "msg":         msg,
                })

    # totals
    total_p1 = sum(c["1"] for c in obj_prio.values())
    total_p2 = sum(c["2"] for c in obj_prio.values())
    total_p3 = sum(c["3"] for c in obj_prio.values())
    total_score = weighted_score(total_p1, total_p2, total_p3)

    potential_reduction = suc_potential_released + suc_potential_classic
    potential_score = total_score - potential_reduction

    # object-level derived data
    objects = []
    for obj, prios in obj_prio.items():
        obj_name, otype = obj
        p1, p2, p3 = int(prios["1"]), int(prios["2"]), int(prios["3"])
        sc  = weighted_score(p1, p2, p3)
        pot = obj_pot_score[obj]
        worst = "1" if p1 > 0 else ("2" if p2 > 0 else "3")
        objects.append({
            "name":        obj_name,
            "type":        otype,
            "package":     obj_pkg.get(obj, ""),
            "p1": p1, "p2": p2, "p3": p3,
            "score":       sc,
            "pot_score":   pot,
            "reduction":   sc - pot,
            "red_pct":     round((sc - pot) / sc * 100, 1) if sc else 0.0,
            "level":       worst,
            "can_reach_a": otype in LEVEL_A_CAPABLE_TYPES,
            "suc_p1": int(obj_suc[obj]["1"]),
            "suc_p2": int(obj_suc[obj]["2"]),
            "suc_p3": int(obj_suc[obj]["3"]),
        })

    # package-level derived data
    packages = []
    for pkg, prios in pkg_prio.items():
        p1, p2, p3 = int(prios["1"]), int(prios["2"]), int(prios["3"])
        sc  = weighted_score(p1, p2, p3)
        pot = pkg_pot_score[pkg]
        worst = "1" if p1 > 0 else ("2" if p2 > 0 else "3")
        # keep ALL refs per package; the dashboard reveals N of them via a dropdown (incl. "Max")
        top3_refs = sorted(pkg_ref_impact[pkg].items(), key=lambda x: x[1], reverse=True)
        suc = pkg_suc[pkg]
        packages.append({
            "name":      pkg,
            "p1": p1, "p2": p2, "p3": p3,
            "suc_p1": int(suc["1"]), "suc_p2": int(suc["2"]), "suc_p3": int(suc["3"]),
            "score":     sc,
            "pot_score": pot,
            "reduction": sc - pot,
            "pot_reduction": int(pkg_pot_reduction[pkg]),  # headline-basis (Σ = potential_reduction)
            "red_pct":   round((sc - pot) / sc * 100, 1) if sc else 0.0,
            "level":     worst,
            "obj_count": sum(1 for o in objects if o["package"] == pkg),
            "top3_refs": top3_refs,
        })

    # level distribution (object-level, worst-finding logic)
    level_dist = Counter(o["level"] for o in objects)

    def _dedup_suc_detail(dets: list) -> list:
        """Collapse multiple findings for the same (ref_name, access_mode) into one entry,
        keeping the highest-priority finding and merging occurrence counts."""
        seen = {}
        for d in dets:
            key = (d["ref_name"], d["access_mode"])
            if key not in seen:
                seen[key] = {**d, "count": 1}
            else:
                seen[key]["count"] += 1
                if int(d["prio"]) < int(seen[key]["prio"]):
                    seen[key]["prio"] = d["prio"]
                    seen[key]["msg"]  = d["msg"]
        return sorted(seen.values(), key=lambda x: int(x["prio"]))

    def _dedup_p1_nonsuc(dets: list) -> list:
        """Collapse multiple P1 non-successor findings for the same (ref_name, access_mode)."""
        seen = {}
        for d in dets:
            key = (d["ref_name"], d["access_mode"])
            if key not in seen:
                seen[key] = {**d, "count": 1}
            else:
                seen[key]["count"] += 1
        return sorted(seen.values(), key=lambda x: (x["ref_name"] or x["msg"] or ""))

    # level-upgrade objects: objects that can improve their clean core level
    # by migrating successor-available findings
    def _worst(p1, p2, p3):
        if p1 > 0: return "1"
        if p2 > 0: return "2"
        if p3 > 0: return "3"
        return None  # fully clean

    level_upgrades = []
    for o in objects:
        rem_p1 = o["p1"] - o["suc_p1"]
        rem_p2 = o["p2"] - o["suc_p2"]
        rem_p3 = o["p3"] - o["suc_p3"]
        pot_level = _worst(rem_p1, rem_p2, rem_p3)
        cur_level = o["level"]
        # improvement = pot_level is better (higher key value = better) or fully clean
        cur_rank = {"1": 3, "2": 2, "3": 1}[cur_level]
        pot_rank = {"1": 3, "2": 2, "3": 1}.get(pot_level, 0)  # None -> 0 (clean)
        if pot_rank < cur_rank:
            level_upgrades.append({**o,
                "pot_level": pot_level,
                "rem_p1": rem_p1, "rem_p2": rem_p2, "rem_p3": rem_p3,
            })

    # sort: biggest level jump first, then by current score descending
    level_upgrades.sort(key=lambda x: (
        {"1":3,"2":2,"3":1}[x["level"]] - {"1":3,"2":2,"3":1}.get(x["pot_level"], 0),
        -x["score"]
    ), reverse=True)

    # package-level upgrade candidates: packages whose level could improve
    # if all successor-available findings across all their objects were migrated
    pkg_level_upgrades = []
    for p in packages:
        rem_p1 = p["p1"] - p["suc_p1"]
        rem_p2 = p["p2"] - p["suc_p2"]
        rem_p3 = p["p3"] - p["suc_p3"]
        pot_level = _worst(rem_p1, rem_p2, rem_p3)
        cur_level = p["level"]
        cur_rank = {"1": 3, "2": 2, "3": 1}[cur_level]
        pot_rank = {"1": 3, "2": 2, "3": 1}.get(pot_level, 0)
        if pot_rank < cur_rank:
            pkg_level_upgrades.append({**p,
                "pot_level": pot_level,
                "rem_p1": rem_p1, "rem_p2": rem_p2, "rem_p3": rem_p3,
            })
    pkg_level_upgrades.sort(key=lambda x: (
        {"1":3,"2":2,"3":1}[x["level"]] - {"1":3,"2":2,"3":1}.get(x["pot_level"], 0),
        -x["score"]
    ), reverse=True)

    # ── Per-package breakdown for the referenced-SAP-object tables ─────────────
    # Assign each package a stable index; each ref carries its per-package
    # contributions so the client filter can re-sum + re-rank impact for a matched
    # package subset EXACTLY (not a row-hide). Σ over all packages reproduces the
    # server totals (asserted in tests). Sizes are sparse (one entry per pkg×ref pair).
    _ref_pkg_names = sorted(set(pkg_ref_impact) | set(pkg_ref_suc_impact))
    _ref_pkg_idx   = {p: i for i, p in enumerate(_ref_pkg_names)}
    _ref_contrib   = defaultdict(list)   # ref -> [[pkgIdx, pts, nobj], ...]
    for _p, _refs in pkg_ref_impact.items():
        _pi = _ref_pkg_idx[_p]
        for _r, _pts in _refs.items():
            _ref_contrib[_r].append([_pi, _pts, len(pkg_ref_objs[_p][_r])])
    _suc_contrib = defaultdict(list)     # ref -> [[pkgIdx, pts, nfind, nobj], ...]
    for _p, _refs in pkg_ref_suc_impact.items():
        _pi = _ref_pkg_idx[_p]
        for _r, _pts in _refs.items():
            _suc_contrib[_r].append(
                [_pi, _pts, pkg_ref_suc_find[_p][_r], len(pkg_ref_suc_objs[_p][_r])])

    return {
        "total_findings":      len(findings),
        "total_p1": total_p1, "total_p2": total_p2, "total_p3": total_p3,
        "total_score":         total_score,
        "potential_score":     potential_score,
        "potential_reduction": potential_reduction,
        "suc_findings":        sum(1 for f in findings if f["has_successor"]),
        "level_dist":          level_dist,
        # raw in-scope finding count per package (incl. every counted finding) —
        # used by the client-side package filter to recompute the findings tile.
        "pkg_raw_findings":    Counter(f["package"] or "UNKNOWN" for f in findings),
        # successor-finding count per package over ALL findings (incl. non-focus types),
        # so Σ over packages == suc_findings — keeps the filtered "Findings with
        # Successor" numerator consistent with the pkg_raw_findings denominator.
        "pkg_suc_findings":    Counter(f["package"] or "UNKNOWN" for f in findings if f["has_successor"]),
        # Includes packages containing only DPRCTD_SUC (no scored objects).
        "pkg_pot_reduction":   dict(pkg_pot_reduction),
        "objects":             sorted(objects, key=lambda x: x["score"], reverse=True),
        "packages":            sorted(packages, key=lambda x: x["score"], reverse=True),
        "ref_impact":          sorted(ref_impact.items(), key=lambda x: x[1], reverse=True),
        "ref_custom_count":    {r: len(s) for r, s in ref_custom.items()},
        "ref_type_map":        ref_type_map,
        "ref_suc_impact":      sorted(ref_suc_impact.items(), key=lambda x: x[1], reverse=True),
        "ref_suc_custom_count":  {r: len(s) for r, s in ref_suc_custom.items()},
        "ref_suc_pkg_count":     {r: len(s) for r, s in ref_suc_packages.items()},
        "ref_suc_finding_count": dict(ref_suc_count),
        # per-package × per-ref contributions for the client filter (exact reduction)
        "ref_pkg_names":   _ref_pkg_names,
        "ref_impact_pkg":  [{"n": r, "c": c} for r, c in _ref_contrib.items()],
        "ref_suc_pkg":     [{"n": r, "c": c} for r, c in _suc_contrib.items()],
        "level_upgrades":      level_upgrades,
        "pkg_level_upgrades":  pkg_level_upgrades,
        # key: (obj_name, obj_type) — HTML lookup uses both name and type
        "obj_suc_detail":      {obj: _dedup_suc_detail(dets) for obj, dets in obj_suc_detail.items()},
        "obj_p1_nonsuc_detail": {obj: _dedup_p1_nonsuc(dets) for obj, dets in obj_p1_nonsuc_detail.items()},
        # non-focus objects: tracked but excluded from all KPIs (Object Type Harmonization)
        "non_focus_obj_count": len(non_focus_objs),
        "non_focus_type_counts": dict(Counter(v["type"] for v in non_focus_objs.values())),
        "non_focus_score":     sum(
            int(non_focus_prio[k]["1"]) * 10 +
            int(non_focus_prio[k]["2"]) * 5 +
            int(non_focus_prio[k]["3"]) * 1
            for k in non_focus_objs
        ),
    }


# ---------------------------------------------------------------------------
# HTML generation
# ---------------------------------------------------------------------------

def pct(part: int, total: int) -> str:
    if total == 0:
        return "0.0"
    return f"{part / total * 100:.1f}"


def fmt_score(n: int) -> str:
    return f"{n:,}"


def level_badge(level_key: str) -> str:
    color = LEVEL_COLOR.get(level_key, "#888")
    label = LEVEL_LABEL.get(level_key, "?")
    return f'<span class="badge" style="background:{color}">{label}</span>'


def info_page_html(agg: dict, cr_meta: dict) -> str:
    """Build the methodology / help page content (custom CSS style, no UI5 web components)."""
    cr_files  = cr_meta.get("files", {})
    cr_ri     = cr_files.get("objectReleaseInfo_PCELatest.json", {})
    cr_date   = cr_ri.get("commit_date", "unknown")
    cr_msg    = cr_ri.get("commit_message", "")

    ex_obj   = "ZCL_IM_PP_MB_DOCUMENT_BADI"
    ex_p1, ex_p2, ex_p3 = 2, 3, 3
    ex_score = ex_p1*10 + ex_p2*5 + ex_p3*1
    ex_pot_reduction = 4
    ex_pot_score = ex_score - ex_pot_reduction

    total_objs  = len(agg["objects"])
    total_score = agg["total_score"]
    non_focus_obj_count = agg.get("non_focus_obj_count", 0)
    non_focus_score     = agg.get("non_focus_score", 0)

    return f"""
  <div id="page-info" class="tab-page" style="display:none;">
  <main class="page">

    <div class="section-title">About This Dashboard</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        This dashboard analyses the results of an <strong>SAP ABAP Test Cockpit (ATC)</strong>
        clean core check run. It calculates the Clean Core KPIs defined in the
        <em>SAP Clean Core Measurement Framework</em> — specifically the
        <strong>Technical Debt Score</strong> and <strong>Clean Core Level Distribution</strong>
        — and shows how they break down by object, package, and referenced SAP object.
      </p>
      <p style="color:var(--sap-text-secondary); font-size:0.8125rem;">
        Reference: <em>Clean Core Measurement Framework: KPIs (2025)</em>,
        SAP Digital Asset Management.
      </p>
    </div>

    <div class="section-title">1 · What Is Included in This Analysis</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        Only findings from the following three ATC check classes are included in all
        score and level calculations. These are the checks defined as relevant for
        the Technical Debt Score KPI:
      </p>
      <table style="max-width:700px; margin-bottom:1rem;">
        <thead><tr><th>Check Class</th><th>Check Name</th></tr></thead>
        <tbody>
          <tr><td class="mono">CL_YCM_CC_CHECK_API_USAGE</td><td>Usage of APIs</td></tr>
          <tr><td class="mono">CL_CI_TEST_CRITICAL_STATEMENTS</td><td>Critical Statements</td></tr>
          <tr><td class="mono">CL_CI_TEST_ADMISSIBLE_ENHANCM</td><td>Allowed SAP Enhancement Technologies</td></tr>
        </tbody>
      </table>

      <p style="font-weight:700; margin-bottom:0.5rem;">Object Type Harmonization — Focus Object Types</p>
      <p style="margin-bottom:0.75rem;">
        In addition to the check class filter, this dashboard applies an
        <strong>Object Type Harmonization</strong> that restricts KPI calculations
        to a curated set of <strong>logic-bearing ("focus") object types</strong>.
        The default <code>rise</code> set follows
        <a href="https://me.sap.com/notes/3761018" target="_blank">SAP Note 3761018</a>.
        The optional <code>broad</code> set is exploratory and NOT RISE-aligned.
        Active focus types: <strong>{", ".join(sorted(FOCUS_OBJECT_TYPES))}</strong>.
      </p>
      <table style="max-width:700px; margin-bottom:1rem;">
        <thead><tr><th>Focus Object Types (included in KPIs)</th><th>Non-Focus Types (tracked, excluded from KPIs)</th></tr></thead>
        <tbody>
          <tr>
            <td style="vertical-align:top;">
              {" · ".join(f"<code>{t}</code>" for t in sorted(FOCUS_OBJECT_TYPES))}
            </td>
            <td style="vertical-align:top;">
              {" · ".join(f"<code>{t}</code>" for t in sorted({"BDEF", "SXCI", "TABL", "DTEL", "ENHS", "ENHX", "VIEW", "SSFO", "SFPF", "FUGS", "DOMA", "WAPA"} - FOCUS_OBJECT_TYPES))} · and others
            </td>
          </tr>
        </tbody>
      </table>
      <div class="notice" style="margin:0 0 0.75rem 0;">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>Only objects with at least one in-scope finding of a focus object type appear in KPIs.</strong>
          Non-focus objects with findings are shown in the run bar (count and score) but do not
          contribute to the Technical Debt Score, level distribution, or any other KPI tile.
          This run has <strong>{non_focus_obj_count:,} non-focus objects</strong>
          with a combined score of <strong>{fmt_score(non_focus_score)}</strong> (not counted).
        </span>
      </div>
      <div class="notice" style="margin:0;">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>Only focus-type objects with at least one in-scope finding appear in this analysis.</strong>
          Focus objects with no findings are not present in the ATC export and therefore cannot be
          assessed here. They are <em>not</em> labelled "Level A" — that classification requires
          a confirmed absence of findings from a complete ATC run. This analysis covers
          <strong><span id="method-focus-objs">{total_objs:,}</span> focus objects</strong> with findings.
        </span>
      </div>
    </div>

    <div class="section-title">2 · Technical Debt Score — Formula &amp; Calculation</div>
    <div class="card">
      <p style="margin-bottom:1rem;">
        The Technical Debt Score translates the number and severity of ATC findings into
        a single numeric value. ATC reports three priority levels, each mapped to a weight:
      </p>
      <table style="max-width:500px; margin-bottom:1.25rem;">
        <thead>
          <tr><th>ATC Priority</th><th>Severity</th><th>Weight</th><th>Clean Core Level</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><span class="badge" style="background:var(--sap-error)">P1 Error</span></td>
            <td>Error — must not be used</td>
            <td class="num bold" style="color:var(--sap-error)">× 10</td>
            <td><span class="badge" style="background:var(--sap-error)">Level D</span></td>
          </tr>
          <tr>
            <td><span class="badge" style="background:var(--sap-warning)">P2 Warning</span></td>
            <td>Warning — should be avoided</td>
            <td class="num bold" style="color:var(--sap-warning)">× 5</td>
            <td><span class="badge" style="background:var(--sap-warning)">Level C</span></td>
          </tr>
          <tr>
            <td><span class="badge" style="background:var(--sap-info)">P3 Info</span></td>
            <td>Information — classic / acceptable</td>
            <td class="num bold" style="color:var(--sap-info)">× 1</td>
            <td><span class="badge" style="background:var(--sap-info)">Level B</span></td>
          </tr>
        </tbody>
      </table>
      <div class="notice" style="background:#f0f8ff; border-color:#b0cce8; color:#1a3a5a; margin-bottom:1rem;">
        <span class="notice-icon">𝑓</span>
        <span><strong>Score = (P1 × 10) + (P2 × 5) + (P3 × 1)</strong></span>
      </div>
      <div class="notice" style="background:#f5f5f5; border-color:#ccc; margin-bottom:1rem;">
        <span class="notice-icon">ℹ</span>
        <span>
          <strong><code>DPRCTD_SUC</code> findings are excluded from the Technical Debt Score.</strong>
          These findings carry the message code <code>DPRCTD_SUC</code> (deprecated object with a
          known successor) and are <em>not</em> counted as P1/P2/P3 in the score — they are tracked
          separately and feed only into the <strong>Potential Score</strong> calculation (Section 7).
          All other <code>_SUC</code> message codes (<code>SELECT_SUC</code>, <code>TC_CLA_SUC</code>,
          etc.) <em>are</em> counted normally. This matches the RISE Dashboard counting logic.
        </span>
      </div>
      <p style="margin-bottom:0.75rem; font-weight:700;">Real example: <code>{ex_obj}</code></p>
      <table style="max-width:450px; margin-bottom:0.75rem;">
        <thead><tr><th>Priority</th><th class="num">Findings</th><th class="num">Weight</th><th class="num">Points</th></tr></thead>
        <tbody>
          <tr>
            <td><span class="badge" style="background:var(--sap-error)">P1 Error</span></td>
            <td class="num">{ex_p1}</td><td class="num">× 10</td>
            <td class="num bold" style="color:var(--sap-error)">{ex_p1*10}</td>
          </tr>
          <tr>
            <td><span class="badge" style="background:var(--sap-warning)">P2 Warning</span></td>
            <td class="num">{ex_p2}</td><td class="num">× 5</td>
            <td class="num bold" style="color:var(--sap-warning)">{ex_p2*5}</td>
          </tr>
          <tr>
            <td><span class="badge" style="background:var(--sap-info)">P3 Info</span></td>
            <td class="num">{ex_p3}</td><td class="num">× 1</td>
            <td class="num bold" style="color:var(--sap-info)">{ex_p3*1}</td>
          </tr>
          <tr style="border-top:2px solid var(--sap-accent);">
            <td colspan="3" class="bold">Technical Debt Score</td>
            <td class="num bold">{ex_score}</td>
          </tr>
        </tbody>
      </table>
      <p style="font-size:0.8125rem; color:var(--sap-text-secondary);">
        Total for this run: <strong><span id="method-run-score">{fmt_score(total_score)}</span> points</strong> across all <span id="method-run-objs">{total_objs:,}</span> objects with findings.
      </p>
    </div>

    <div class="section-title">3 · Clean Core Level — Worst-Finding Logic</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        Each custom code object is assigned a single Clean Core Level based on its
        <strong>worst (highest-priority) finding</strong>. One P1 Error finding is enough to
        classify the entire object as Level D.
      </p>
      <table style="max-width:480px; margin-bottom:1rem;">
        <thead><tr><th>Worst Finding</th><th>Object Level</th></tr></thead>
        <tbody>
          <tr><td>At least one P1 Error</td><td><span class="badge" style="background:var(--sap-error)">Level D</span></td></tr>
          <tr><td>No P1, but at least one P2 Warning</td><td><span class="badge" style="background:var(--sap-warning)">Level C</span></td></tr>
          <tr><td>Only P3 Info findings</td><td><span class="badge" style="background:var(--sap-info)">Level B</span></td></tr>
          <tr><td>No in-scope findings (not in export)</td><td style="color:var(--sap-text-secondary); font-style:italic;">Not assessed here — may be Level A</td></tr>
        </tbody>
      </table>
    </div>

    <div class="section-title">4 · Table Access Mode — Read vs. Write</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        When the referenced SAP object is a database table (<code>TABL</code>), the dashboard
        distinguishes between <strong>read</strong> and <strong>write</strong> access based on the ATC message code:
      </p>
      <table style="max-width:620px; margin-bottom:1rem;">
        <thead><tr><th>Message codes</th><th>Access mode</th><th>Priority</th><th>Displayed as</th></tr></thead>
        <tbody>
          <tr>
            <td><code>SELECT</code>, <code>SELECT_SUC</code>, <code>DB_TAB_CDS</code></td>
            <td>Read (SELECT)</td>
            <td><span class="badge" style="background:var(--sap-warning)">P2 Warning</span></td>
            <td><code>MARA (TABL, Read)</code></td>
          </tr>
          <tr>
            <td><code>UPDATE</code>, <code>UPDATE_SUC</code></td>
            <td>Write (INSERT/UPDATE/DELETE)</td>
            <td><span class="badge" style="background:var(--sap-error)">P1 Error</span></td>
            <td><code>MARA (TABL, Write)</code></td>
          </tr>
        </tbody>
      </table>
      <div class="notice">
        <span class="notice-icon">⚠</span>
        <span>In the <strong>Pkg Upgrades</strong> and <strong>Obj Upgrades</strong> tabs, write-access findings with a CDS successor
        are flagged with a warning. These findings may overstate the potential score reduction —
        verify whether an actual write successor exists before planning the migration.</span>
      </div>
    </div>

    <div class="section-title">5 · Package-Level Aggregation</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        Package scores are the <strong>sum of all object scores within the package</strong>.
        The package level follows the same worst-finding logic.
      </p>
      <p style="font-size:0.8125rem; color:var(--sap-text-secondary);">
        The "Top Referenced SAP objects" column shows which SAP objects generate the
        most technical debt score <em>within that package</em>. Use the "Refs/pkg" dropdown
        above the table to show between 3 and 25 objects per package.
      </p>
    </div>

    <div class="section-title">6 · Referenced SAP Object Impact</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        The <strong>impact score</strong> of a referenced SAP object is the sum of weighted
        points from all findings that reference it, across all custom objects:
      </p>
      <div class="notice" style="background:#f0f8ff; border-color:#b0cce8; color:#1a3a5a; margin-bottom:0.75rem;">
        <span class="notice-icon">𝑓</span>
        <span><code>Impact(ref) = Σ weight(priority) for every finding referencing ref</code></span>
      </div>
      <p style="font-size:0.8125rem; color:var(--sap-text-secondary); margin-bottom:1rem;">
        A high-impact referenced object is one where many custom objects use it heavily (P1/P2 findings).
      </p>

      <p style="font-weight:700; margin-bottom:0.5rem;">Top Referenced SAP Objects with Successor</p>
      <p style="margin-bottom:0.75rem;">
        A second view filters to only the findings that carry a <code>_SUC</code> message code —
        i.e. findings where the ATC check has identified a potential successor in the Cloudification
        Repository. The <strong>successor impact score</strong> is computed the same way as the
        overall impact score, but restricted to those <code>_SUC</code> findings only.
      </p>
      <p style="margin-bottom:0.75rem;">
        The purpose of this view is to answer: <em>for which SAP objects does a known successor
        exist, and how much technical debt could be eliminated if that successor turns out to be
        applicable?</em> It is a <strong>migration prioritisation tool</strong>: the objects ranked
        highest here are the ones worth investigating first — if the successor covers your use cases,
        migrating that one SAP object could remove the most debt across the widest set of custom objects.
      </p>
      <p style="margin-bottom:0.5rem;">
        The <strong>spread</strong> column shows how many custom objects and packages are affected
        by the successor-flagged findings for each SAP object. This is key for assessing migration
        effort: 100 findings in 4 objects within one package is far easier to coordinate than 100
        findings spread across 50 objects in 10 packages. The column is colour-coded:
      </p>
      <table style="max-width:580px; margin-bottom:1rem;">
        <thead><tr><th>Colour</th><th>Condition</th><th>Meaning</th></tr></thead>
        <tbody>
          <tr>
            <td><span class="badge" style="background:var(--sap-success)">Green</span></td>
            <td>≤ 5 objects, 1 package</td>
            <td>Highly concentrated — easy to scope and coordinate</td>
          </tr>
          <tr>
            <td><span class="badge" style="background:var(--sap-warning)">Amber</span></td>
            <td>≤ 10 objects, ≤ 2 packages</td>
            <td>Moderately concentrated</td>
          </tr>
          <tr>
            <td><span style="color:var(--sap-text-secondary);font-weight:700;">Grey</span></td>
            <td>More than 10 objects or 2+ packages</td>
            <td>Spread across many objects / packages — higher coordination effort</td>
          </tr>
        </tbody>
      </table>
      <div class="notice">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>A <code>_SUC</code> finding is not a confirmed replacement.</strong>
          The successor must be verified per use case — especially for table write access where
          CDS successors are read-only. See sections 4 and 8 for details on the write-access
          warning and level upgrade logic.
        </span>
      </div>
    </div>

    <div class="section-title">7 · Potential Score — Successor-Available Findings</div>
    <div class="card">
      <div class="notice" style="background:#fff8e1; border-color:#f0c040; margin-bottom:1rem;">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>The Potential Score is indicative — one option, not a must-do.</strong>
          It represents a theoretical minimum if all successor findings were migrated, but:
          <ul style="margin:0.4rem 0 0 1rem; padding:0;">
            <li>Successor migration is only one of several ways to reduce technical debt.</li>
            <li>It may not be the right starting point for every object or package.</li>
            <li><strong>Not every successor is a functional drop-in replacement</strong> — field coverage,
            write access, and business logic must be validated individually per use case.</li>
          </ul>
          Always consult the
          <a href="https://sap.github.io/abap-atc-cr-cv-s4hc" target="_blank">Cloudification Repository</a>
          for the specific successor object and verify scope before planning any migration.
        </span>
      </div>
      <p style="margin-bottom:0.75rem;">
        Findings with a <code>_SUC</code> suffix indicate the referenced SAP object has a known
        successor in the
        <a href="https://sap.github.io/abap-atc-cr-cv-s4hc" target="_blank">Cloudification Repository</a>.
        Successor classification determines the residual score after migration:
      </p>
      <table style="max-width:560px; margin-bottom:1.25rem;">
        <thead><tr><th>Successor classification</th><th class="num">Residual score</th><th>Reasoning</th></tr></thead>
        <tbody>
          <tr>
            <td><strong>Released</strong> (officially released API)</td>
            <td class="num bold" style="color:var(--sap-success)">0 pts</td>
            <td>Fully clean — no debt after migration</td>
          </tr>
          <tr>
            <td><strong>Classic API</strong> (nominated, not yet released)</td>
            <td class="num bold" style="color:var(--sap-info)">1 pt</td>
            <td>Level B — still some debt, but acceptable</td>
          </tr>
          <tr>
            <td><strong>Unknown</strong> (not in CR data)</td>
            <td class="num bold" style="color:var(--sap-warning)">1 pt</td>
            <td>Conservative assumption: treated as Classic API</td>
          </tr>
        </tbody>
      </table>
      <p style="font-size:0.8125rem; color:var(--sap-text-secondary);">
        Example: <code>{ex_obj}</code> has 1 P2 successor finding (5 pts).
        After migration to Classic API: {ex_pot_score} pts (−{ex_pot_reduction} pts).
      </p>
    </div>

    <div class="section-title">8 · Level Upgrade Candidates</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        An object is a <strong>level upgrade candidate</strong> if migrating its
        successor-available findings would eliminate all findings of the worst priority level.
      </p>
      <table style="max-width:560px; margin-bottom:1rem;">
        <thead><tr><th>Transition</th><th>Condition</th></tr></thead>
        <tbody>
          <tr><td>Level D → Level C</td><td>All P1 findings have a <code>_SUC</code> code; P2/P3 remain</td></tr>
          <tr><td>Level D → Level B</td><td>All P1 and P2 findings have <code>_SUC</code>; only P3 remain</td></tr>
          <tr><td>Level D → Level A</td><td>All findings have <code>_SUC</code>; potentially none remain — <em>only for Level-A-capable types</em></td></tr>
          <tr><td>Level D → Level B*</td><td>All findings have <code>_SUC</code> but object type cannot use ABAP Cloud Language Version</td></tr>
        </tbody>
      </table>
      <div class="notice" style="background:#fff8e1; border-color:#f0c040; margin-bottom:0.75rem;">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>Not all object types can reach Level A.</strong>
          Level A requires the ABAP Cloud Language Version (<code>S_ABPLNGVS</code>), which is
          only supported for specific repository object types.
          <strong>Object types such as PROG (reports/includes) and ENHO</strong>
          and others <strong>cannot be placed under ABAP Cloud Language
          Version</strong> — their maximum achievable clean core level is <strong>Level B</strong>.
          Note: types such as SSFO, SFPF, VIEW, DOMA, and WAPA are excluded from KPIs entirely
          (non-focus types) and do not appear in upgrade candidate lists.
          <br/>
          <strong>Level B* in this dashboard</strong> means: successor migration could bring the
          technical debt score to 0 (no more P1/P2/P3 findings), but the object type still prevents
          Level A. The "B*" marker is informational — the Clean Core level framework only has A/B/C/D.
          <br/>
          Object types that <em>do</em> support ABAP Cloud Language Version include:
          {", ".join(sorted(LEVEL_A_CAPABLE_TYPES))}. For these, Level A is technically achievable
          after full successor migration — but always verify functional scope per use case.
        </span>
      </div>
      <div class="notice">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>Conservative interpretation required.</strong>
          A <code>_SUC</code> finding does not confirm the successor is a drop-in replacement.
          Always verify functional scope — especially for table write access where CDS successors are read-only.
        </span>
      </div>
    </div>

    <div class="section-title">9 · Cloudification Repository Data</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        SAP maintains a public <strong>Cloudification Repository (CR)</strong> at
        <a href="https://github.com/SAP/abap-atc-cr-cv-s4hc" target="_blank">github.com/SAP/abap-atc-cr-cv-s4hc</a>.
        This dashboard uses a bundled snapshot of two files:
      </p>
      <table style="max-width:680px; margin-bottom:1rem;">
        <thead><tr><th>File</th><th>Contents</th></tr></thead>
        <tbody>
          <tr>
            <td class="mono">objectReleaseInfo_PCELatest.json</td>
            <td>All <strong>released</strong> and deprecated SAP objects (~44,000)</td>
          </tr>
          <tr>
            <td class="mono">objectClassifications_SAP.json</td>
            <td>Objects classified as <strong>Classic API</strong> or noAPI (~8,500)</td>
          </tr>
        </tbody>
      </table>
      <div class="notice" style="background:#f0f8ff; border-color:#b0cce8; color:#1a3a5a;">
        <span class="notice-icon">ℹ</span>
        <span>
          <strong>Bundled CR version:</strong> commit date <strong>{cr_date}</strong> ({cr_msg}).<br/>
          Data is bundled with the skill and refreshed by maintainers — end users do not need
          to run updates or access the network for score calculation.
        </span>
      </div>
    </div>

    <div class="section-title">10 · Production Usage Data (Optional Enrichment)</div>
    <div class="card">
      <p style="margin-bottom:0.75rem;">
        When an <strong>AGSCCL_OBJECT</strong> export is supplied via the <code>--usage</code>
        argument, the dashboard enriches each object with production execution frequency data.
        This helps prioritize remediation of actively-used code over dormant objects.
      </p>

      <p style="font-weight:600; margin-bottom:0.5rem;">Data Source</p>
      <p style="margin-bottom:0.75rem;">
        The AGSCCL_OBJECT report is available in SAP Solution Manager or via the
        <em>Custom Code Lifecycle Management (CCLM)</em> workstream. It records per-object
        execution statistics over the monitoring period.
        The key field is <code>EXECFREQUENCY</code> — a ratio between 0.0 and 1.0 representing
        the fraction of days the object was executed since CCLM tracking began.
      </p>

      <p style="font-weight:600; margin-bottom:0.5rem;">Usage Bands</p>
      <p style="margin-bottom:0.5rem;">
        The raw frequency ratio is mapped to human-readable bands displayed as colored dots
        next to object names:
      </p>
      <table style="max-width:700px; margin-bottom:1rem;">
        <thead><tr><th>Dot</th><th>Band</th><th>Frequency Range</th><th>Meaning</th></tr></thead>
        <tbody>
          <tr>
            <td><span class="usage-dot" style="background:#bb0000;"></span></td>
            <td><strong>Daily</strong></td>
            <td>≥ 0.60</td>
            <td>Executed most business days (220+ days/year)</td>
          </tr>
          <tr>
            <td><span class="usage-dot" style="background:#d04a02;"></span></td>
            <td><strong>High</strong></td>
            <td>0.20 – 0.60</td>
            <td>Executed frequently (73 – 219 days/year)</td>
          </tr>
          <tr>
            <td><span class="usage-dot" style="background:#e76500;"></span></td>
            <td><strong>Medium</strong></td>
            <td>0.05 – 0.20</td>
            <td>Periodic execution (18 – 73 days/year)</td>
          </tr>
          <tr>
            <td><span class="usage-dot" style="background:#0070f2;"></span></td>
            <td><strong>Low</strong></td>
            <td>0.01 – 0.05</td>
            <td>Infrequent execution (4 – 18 days/year)</td>
          </tr>
          <tr>
            <td><span class="usage-dot" style="background:#5b738b;"></span></td>
            <td><strong>Rare</strong></td>
            <td>&gt; 0 and &lt; 0.01</td>
            <td>Near-zero execution (&lt; 4 days/year)</td>
          </tr>
          <tr>
            <td><span class="usage-dot" style="background:#6a6d70;"></span></td>
            <td><strong>None</strong></td>
            <td>0.0 + has Last Used date</td>
            <td>Confirmed dormant since CCLM activation</td>
          </tr>
          <tr>
            <td><span class="usage-dot usage-unknown"></span></td>
            <td><strong>Unknown</strong></td>
            <td>0.0 + blank Last Used</td>
            <td>Ambiguous — never executed or last used before CCLM activation</td>
          </tr>
          <tr>
            <td><span class="usage-dot" style="background:#d9d9d9;"></span></td>
            <td><strong>N/A</strong></td>
            <td>—</td>
            <td>Trackable type (FUNC/PROG/CLAS/FUGR) but not found in usage file</td>
          </tr>
          <tr>
            <td><span class="usage-dot usage-nt"></span></td>
            <td><strong>N/T</strong></td>
            <td>—</td>
            <td>Not Tracked — object type not monitored by CCLM (e.g., TABL, ENHO, WDYN, INTF)</td>
          </tr>
        </tbody>
      </table>

      <p style="font-weight:600; margin-bottom:0.5rem;">Join Logic</p>
      <p style="margin-bottom:0.75rem;">
        Objects are matched between the ATC findings and the usage file by object name and type:
      </p>
      <table style="max-width:680px; margin-bottom:1rem;">
        <thead><tr><th>ATC Object Type</th><th>Usage File Match</th><th>Notes</th></tr></thead>
        <tbody>
          <tr><td>FUNC</td><td>OBJ_TYPE = FUNC (LIMU)</td><td>Function module name direct match</td></tr>
          <tr><td>PROG</td><td>OBJ_TYPE = PROG (R3TR)</td><td>Program name direct match</td></tr>
          <tr><td>CLAS</td><td>OBJ_TYPE = CLAS (R3TR) + METH (LIMU)</td><td>Class-level frequency = max(class freq, max method freq)</td></tr>
          <tr><td>FUGR</td><td>OBJ_TYPE = FUGR (R3TR)</td><td>Function group name direct match; includes subroutine execution (see below)</td></tr>
        </tbody>
      </table>

      <p style="font-weight:600; margin-bottom:0.5rem;">Important Caveats</p>
      <div class="notice" style="margin-bottom:0.75rem; background:#fffbe6; border-color:#e6c200; color:#5a4e00;">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>CCLM Activation Date:</strong> CCLM aggregation was activated at a customer-specific
          date (often around October 2020). A blank "Last Used" date may mean the object was <em>never</em>
          executed, <strong>or</strong> its most recent execution was <em>before</em> CCLM tracking started.
          Objects in the <strong>Unknown</strong> band fall into this ambiguous category.
        </span>
      </div>
      <div class="notice" style="margin-bottom:0.75rem; background:#fffbe6; border-color:#e6c200; color:#5a4e00;">
        <span class="notice-icon">⚠</span>
        <span>
          <strong>Non-Executable Objects:</strong> Only directly-executable ABAP objects are tracked
          by CCLM. Include programs, workflow templates, and table definitions cannot be individually
          executed, so their "Last Used" date will always be blank. However, this does <em>not</em> affect
          the dashboard — ATC findings on includes are attributed to their parent program or function group,
          which <em>is</em> directly executable and trackable.
        </span>
      </div>
      <div class="notice" style="margin-bottom:0.75rem; background:#f0f8ff; border-color:#b0cce8; color:#1a3a5a;">
        <span class="notice-icon">ℹ</span>
        <span>
          <strong>Subroutine Attribution:</strong> Execution of subroutines inside function group includes
          (e.g., public/private headers, FG includes) is attributed to the parent function group (FUGR)
          in the usage data. Similarly, method-level usage is aggregated to the parent class (CLAS).
          This means FUGR and CLAS usage figures reflect the full execution of their sub-objects.
        </span>
      </div>
      <div class="notice" style="margin-bottom:0.75rem; background:#f0f8ff; border-color:#b0cce8; color:#1a3a5a;">
        <span class="notice-icon">ℹ</span>
        <span>
          <strong>Non-Production Objects:</strong> Some custom objects are designed exclusively for
          development or QA systems (e.g., test data generators, transport utilities). These will appear
          as "never used" in production data even if they are actively used in non-production.
          Consider this when evaluating objects in the <strong>Unknown</strong> or <strong>None</strong> bands.
        </span>
      </div>

      <p style="font-weight:600; margin-bottom:0.5rem;">KPI: Production Usage</p>
      <p style="margin-bottom:0.75rem;">
        The "Production Usage" KPI card on the Dashboard tab shows:
      </p>
      <ul style="margin-bottom:0.75rem; padding-left:1.5rem;">
        <li><strong>Actively used %</strong> — percentage of matched objects with exec frequency &gt; 0</li>
        <li><strong>Matched</strong> — how many ATC objects were found in the usage data</li>
        <li><strong>Score in active</strong> — total technical debt score concentrated in actively-used objects (indicates risk in running code)</li>
      </ul>

      <p style="font-weight:600; margin-bottom:0.5rem;">Excel Export</p>
      <p style="margin-bottom:0.75rem;">
        When exporting tables that contain usage dots, the object name is prefixed with the
        usage band in brackets (e.g., <code>[Daily] ZEMCA_MDSI_ORDER_CREATE_V9</code>,
        <code>[Unknown] ZOLD_LEGACY_REPORT</code>).
        This allows filtering and sorting by usage in Excel. The All Data tab additionally
        exports dedicated "Usage" and "Last Used" columns.
      </p>

      <div class="notice" style="margin:0; background:#f0f8ff; border-color:#b0cce8; color:#1a3a5a;">
        <span class="notice-icon">ℹ</span>
        <span>
          <strong>Without usage data:</strong> When no <code>--usage</code> file is supplied,
          the dashboard renders identically to previous versions — no dots, no Usage columns,
          no Production Usage KPI card.
        </span>
      </div>
    </div>

  </main>
  </div>
"""


def generate_html(settings: dict, agg: dict, cr_meta: dict,
                  excluded: int, top_n: int, zip_name: str) -> str:

    run_title   = settings.get("run_title", zip_name)
    system      = settings.get("scheduled_sys", "—")
    run_ts_raw  = settings.get("scheduled_on_ts", "")
    check_var   = settings.get("check_variant", "—")
    run_series  = settings.get("run_series", "—")

    if len(run_ts_raw) >= 8:
        run_date = f"{run_ts_raw[:4]}-{run_ts_raw[4:6]}-{run_ts_raw[6:8]}"
        if len(run_ts_raw) >= 14:
            run_date += f" {run_ts_raw[8:10]}:{run_ts_raw[10:12]}:{run_ts_raw[12:14]}"
    else:
        run_date = run_ts_raw or "—"

    cr_files  = cr_meta.get("files", {})
    cr_ri     = cr_files.get("objectReleaseInfo_PCELatest.json", {})
    cr_date   = cr_ri.get("commit_date", "unknown")
    cr_msg    = cr_ri.get("commit_message", "")
    cr_bundled = cr_meta.get("bundled_on", "unknown")

    total_score     = agg["total_score"]
    potential_score = agg["potential_score"]
    reduction       = agg["potential_reduction"]
    reduction_pct   = pct(reduction, total_score)
    suc_count       = agg["suc_findings"]
    total_findings  = agg["total_findings"]

    non_focus_obj_count   = agg.get("non_focus_obj_count", 0)
    non_focus_type_counts = agg.get("non_focus_type_counts", {})
    non_focus_score       = agg.get("non_focus_score", 0)
    # Build a compact label like "106 (VIEW×60, SSFO×32, …)"
    _nf_parts = ", ".join(f"{t}×{c}" for t, c in sorted(non_focus_type_counts.items(), key=lambda x: -x[1]))
    non_focus_label = f"{non_focus_obj_count:,} ({_nf_parts})" if _nf_parts else str(non_focus_obj_count)
    object_set_banner = ""
    if agg.get("object_set") == "broad":
        object_set_banner = (
            '<div class="object-set-banner">⚠ Broad object-type set — '
            '<strong>NOT aligned with the RISE with SAP Methodology Dashboard</strong>. '
            'Adds TABL, DTEL, ENHS, ENHX; drops BDEF, SXCI. '
            'Re-run without <code>--object-set broad</code> for RISE-aligned results.</div>'
        )

    level_dist = agg["level_dist"]
    total_objs = len(agg["objects"])

    # ── Auto-scaling by data size ─────────────────────────────────────────
    # The HTML size is driven primarily by the referenced-object "chips" per
    # package row (packages × refs = multiplicative growth). We cap chip
    # rendering and chart bars by data size so even a huge customer gets an
    # openable file. All table rows are fully rendered (visibility controlled
    # by the Show-N dropdown defaulting to 10).
    n_findings = agg["total_findings"]
    n_objects  = len(agg["objects"])
    max_pkg_refs = max((len(p["top3_refs"]) for p in agg["packages"]), default=0)

    if n_findings <= 80_000 and n_objects <= 8_000:
        SIZE_TIER = "standard"
        DASH_MAX, CHART_MAX, CHIP_CAP = 500, 100, 500
    elif n_findings <= 200_000 and n_objects <= 15_000:
        SIZE_TIER = "large"
        DASH_MAX, CHART_MAX, CHIP_CAP = 500, 100, 300
    elif n_findings <= 400_000 and n_objects <= 30_000:
        SIZE_TIER = "very large"
        DASH_MAX, CHART_MAX, CHIP_CAP = 300, 75, 150
    else:
        SIZE_TIER = "huge"
        DASH_MAX, CHART_MAX, CHIP_CAP = 250, 50, 100

    # Never cap below what the data actually has (avoids a pointless "500 of 30").
    CHIP_CAP = min(CHIP_CAP, max_pkg_refs) if max_pkg_refs else CHIP_CAP

    print(f"  Size tier         : {SIZE_TIER} "
          f"(findings={n_findings:,}, objects={n_objects:,}, max refs/pkg={max_pkg_refs:,})",
          file=sys.stderr)
    print(f"  Render caps       : dashboard rows=all, chart bars={CHART_MAX}, "
          f"refs/pkg={CHIP_CAP}", file=sys.stderr)

    # Dashboard tables render ALL rows into the HTML; a per-table dropdown
    # controls visibility client-side (defaulting to 10 shown).
    top_pkgs = agg["packages"]
    top_objs_score = agg["objects"]
    top_objs_d = sorted(agg["objects"], key=lambda x: x["p1"], reverse=True)
    top_refs = agg["ref_impact"]
    top_refs_suc = agg["ref_suc_impact"]

    # Row-count dropdown steps offered to the user.
    ROW_STEPS = (10, 25, 50, 100, 250, 500, 1000)

    # "Save to Excel" button — exports the currently-visible rows of one table.
    def export_button(table_id: str) -> str:
        fname = table_id.replace("uptbl-", "upgrade-").replace("tbl-", "") + ".xlsx"
        return (
            f'<button type="button" class="excel-btn" '
            f"onclick=\"exportTableToExcel('{table_id}', '{fname}')\" "
            f'title="Save the currently shown rows to Excel">'
            f'⬇ Excel</button>'
        )

    # Dropdown control that lets the user grow a dashboard list client-side.
    def rowcount_control(table_id: str, total: int, steps=None) -> str:
        steps = steps if steps is not None else ROW_STEPS
        opts = []
        for n in steps:
            if n <= total:
                sel = " selected" if n == 10 else ""
                opts.append(f'<option value="{n}"{sel}>{n}</option>')
        # always offer the exact total if it isn't already an option
        if total not in steps:
            sel = " selected" if total <= 10 else ""
            opts.append(f'<option value="{total}"{sel}>All {total:,}</option>')
        opts_html = "".join(opts)
        return (
            f'<span class="rowcount-ctl">Show '
            f'<select class="rowcount-select" data-table="{table_id}" '
            f'onchange="applyRowCount(this.value, this.dataset.table)">{opts_html}</select>'
            f' of <span class="rowcount-total" data-table="{table_id}">{total:,}</span></span>{export_button(table_id)}'
        )

    # --- Build table rows ---

    def upgrade_count_control(target_id: str, total: int, apply_fn: str, exportable: bool = True) -> str:
        """Dropdown for the upgrade tabs: steps of 10 up to 1000, capped at total,
        defaulting to 'All' so the true count is visible (nothing looks truncated)."""
        opts = []
        for n in range(10, 1001, 10):
            if n < total:
                opts.append(f'<option value="{n}">{n}</option>')
        opts.append(f'<option value="{total}" selected>All {total:,}</option>')
        opts_html = "".join(opts)
        return (
            f'<span class="rowcount-ctl">Show '
            f'<select class="rowcount-select" data-target="{target_id}" '
            f'onchange="{apply_fn}(this.value, this.dataset.target)">{opts_html}</select>'
            f'</span>{export_button(target_id) if exportable else ""}'
        )

    def _usage_kpi_card(a: dict) -> str:
        """Render the Production Usage KPI card (only when usage data is available)."""
        if not a.get("usage_available"):
            return ""
        matched = a.get("usage_matched", 0)
        active = a.get("usage_active", 0)
        unknown = a.get("usage_unknown", 0)
        total_objs = len(a.get("objects", []))
        match_pct = f"{matched / total_objs * 100:.0f}" if total_objs else "0"
        active_pct = f"{active / matched * 100:.0f}" if matched else "0"
        # Calculate score in actively-used objects
        active_score = sum(o["score"] for o in a["objects"] if o.get("exec_freq") and o["exec_freq"] > 0)
        active_score_pct = f"{active_score / a['total_score'] * 100:.0f}" if a["total_score"] else "0"
        unknown_note = f" &middot; Unknown: {unknown:,}" if unknown else ""
        return f"""
    <div class="kpi-card" style="border-top: 4px solid #0070f2;">
      <div class="kpi-label">Production Usage
        <span class="kpi-info" title="Objects matched to AGSCCL_OBJECT production usage data. 'Actively Used' means exec frequency > 0 (executed at least once since CCLM activation). 'Unknown' objects have ambiguous usage status (may predate CCLM tracking).">&#9432;</span>
      </div>
      <div class="kpi-value" style="color:#0070f2;" id="kpi-usage-pct">{active_pct}%</div>
      <div class="kpi-sub"><span id="kpi-usage-active">{active:,}</span> of <span id="kpi-usage-matched">{matched:,}</span> matched objects actively used
        <br/><span style="font-size:0.7rem; color:var(--sap-text-secondary);">
          Matched: <span id="kpi-usage-matched2">{matched:,}</span> / <span id="kpi-usage-total">{total_objs:,}</span> (<span id="kpi-usage-matchpct">{match_pct}</span>%){unknown_note}
          <br/>Score in active: <span id="kpi-usage-score">{fmt_score(active_score)}</span> (<span id="kpi-usage-scorepct">{active_score_pct}</span>% of total)</span>
      </div>
    </div>"""

    def _usage_sort_control(a: dict) -> str:
        """Render a sort-by dropdown for the All Objects table (includes Usage option when available)."""
        if not a.get("usage_available"):
            return ""
        return (
            '<span class="rowcount-ctl">Sort '
            '<select class="rowcount-select" onchange="sortAlldataObj(this.value)">'
            '<option value="score" selected>by Score</option>'
            '<option value="usage_desc">by Usage (high first)</option>'
            '<option value="usage_asc">by Usage (low first)</option>'
            '<option value="last_used">by Last Used</option>'
            '</select></span>'
        )

    def _usage_legend(a: dict) -> str:
        """Render a compact legend explaining the usage dot colors."""
        if not a.get("usage_available"):
            return ""
        return """<div class="usage-legend">
      <span class="usage-legend-title">Production Usage:</span>
      <span class="usage-legend-item"><span class="usage-dot" style="background:#bb0000;"></span>Daily</span>
      <span class="usage-legend-item"><span class="usage-dot" style="background:#d04a02;"></span>High</span>
      <span class="usage-legend-item"><span class="usage-dot" style="background:#e76500;"></span>Medium</span>
      <span class="usage-legend-item"><span class="usage-dot" style="background:#0070f2;"></span>Low</span>
      <span class="usage-legend-item"><span class="usage-dot" style="background:#5b738b;"></span>Rare</span>
      <span class="usage-legend-item"><span class="usage-dot" style="background:#6a6d70;"></span>None</span>
      <span class="usage-legend-item"><span class="usage-dot usage-unknown"></span>Unknown</span>
      <span class="usage-legend-item"><span class="usage-dot" style="background:#d9d9d9;"></span>N/A</span>
      <span class="usage-legend-item"><span class="usage-dot usage-nt"></span>N/T</span>
    </div>"""

    def _usage_flag(o: dict) -> str:
        """Return a small colored dot indicating production usage, or empty string.
        Includes a visually-hidden text label for Excel export."""
        if not agg.get("usage_available"):
            return ""
        band = o.get("usage_band", "")
        freq = o.get("exec_freq")

        if band == "N/T":
            # Non-trackable type — render a dash
            return '<span class="usage-dot usage-nt" title="Not Tracked — object type not monitored by CCLM"><span class="sr-only">[N/T] </span></span>'
        if band == "N/A":
            # Trackable but not found in usage file
            return '<span class="usage-dot" style="background:#d9d9d9;" title="N/A — not found in usage data"><span class="sr-only">[N/A] </span></span>'
        if band == "Unknown":
            # Ambiguous: freq=0 + no last_used → could be pre-CCLM
            return '<span class="usage-dot usage-unknown" title="Unknown — no execution recorded (may predate CCLM tracking)"><span class="sr-only">[Unknown] </span></span>'
        if band == "None":
            # Confirmed dormant: freq=0 but has a last_used date
            return '<span class="usage-dot" style="background:#6a6d70;" title="None — confirmed dormant since CCLM activation"><span class="sr-only">[None] </span></span>'
        # Active bands
        color = _usage_color(band)
        freq_str = f" (freq {freq:.4f})" if freq is not None else ""
        return f'<span class="usage-dot" style="background:{color};" title="{band} usage{freq_str}"><span class="sr-only">[{band}] </span></span>'

    def _row_style(i: int, default_show: int = 10) -> str:
        """Return inline style to hide rows beyond the default visible count."""
        return ' style="display:none"' if i > default_show else ''

    def obj_rows(obj_list: list, sort_col: str) -> str:
        rows = []
        for i, o in enumerate(obj_list, 1):
            sc = fmt_score(o["score"])
            badge = level_badge(o["level"])
            flag = _usage_flag(o)
            rows.append(
                f'<tr data-rowidx="{i}"{_row_style(i)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono">{flag}{o["name"]}</td>'
                f'<td>{o["type"]}</td>'
                f'<td class="mono">{o["package"]}</td>'
                f'<td class="num red">{o["p1"]}</td>'
                f'<td class="num orange">{o["p2"]}</td>'
                f'<td class="num blue">{o["p3"]}</td>'
                f'<td class="num bold">{sc}</td>'
                f'<td>{badge}</td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def obj_rows_full(obj_list: list) -> str:
        """All Data objects table — includes potential/reduction columns so this
        table is a complete superset of the (capped) Cleanup Potential tables.
        When usage data is available, adds Usage band and Last Used columns."""
        has_usage = agg.get("usage_available", False)
        rows = []
        for i, o in enumerate(obj_list, 1):
            badge = level_badge(o["level"])
            usage_cols = ""
            if has_usage:
                last = o.get("last_used", "")
                band = o.get("usage_band", "")
                color = _usage_color(band)
                if band in ("N/T", "N/A", "Unknown", "None"):
                    band_badge = f'<span class="usage-badge" style="color:{color}">{band}</span>'
                elif band:
                    band_badge = f'<span class="usage-badge" style="color:{color}">{band}</span>'
                else:
                    band_badge = ""
                usage_cols = (
                    f'<td class="num">{band_badge}</td>'
                    f'<td class="num" style="white-space:nowrap;font-size:0.75rem;">{last}</td>'
                )
            rows.append(
                f'<tr data-rowidx="{i}" data-usagefreq="{o.get("exec_freq") if o.get("exec_freq") is not None else -1}"{_row_style(i)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono">{o["name"]}</td>'
                f'<td>{o["type"]}</td>'
                f'<td class="mono">{o["package"]}</td>'
                f'<td class="num red">{o["p1"]}</td>'
                f'<td class="num orange">{o["p2"]}</td>'
                f'<td class="num blue">{o["p3"]}</td>'
                f'<td class="num bold">{fmt_score(o["score"])}</td>'
                f'<td class="num">{fmt_score(o["pot_score"])}</td>'
                f'<td class="num" style="color:var(--sap-success);font-weight:700;">{fmt_score(o["reduction"])}</td>'
                f'<td class="num">{o["red_pct"]:.1f}%</td>'
                f'<td>{badge}</td>'
                f'{usage_cols}'
                f'</tr>'
            )
        return "\n".join(rows)

    def pkg_rows(pkg_list: list, chip_cap: int = None, more_hint: str = "see All Data", default_refs: int = 5, default_rows: int = 10) -> str:
        cap = chip_cap if chip_cap is not None else CHIP_CAP
        rows = []
        for i, p in enumerate(pkg_list, 1):
            sc = fmt_score(p["score"])
            badge = level_badge(p["level"])
            refs_parts = []
            # `cap` bounds how many chips we render per row (packages × refs is the
            # fastest-growing part of the file). On the Dashboard tab this points the
            # overflow to the complete All Data table; on All Data itself it's uncapped.
            all_refs = p["top3_refs"]
            for ri, (r, s) in enumerate(all_refs[:cap]):
                # data-refidx lets the "SAP Objects" dropdown reveal/hide chips.
                # Chips beyond the default are hidden in the HTML so the page
                # renders correctly without waiting for JS.
                hide = ' style="display:none"' if ri >= default_refs else ''
                refs_parts.append(
                    f'<span class="ref-chip" data-refidx="{ri}"{hide}>{r} <em>({fmt_score(s)})</em></span>'
                )
            if len(all_refs) > cap and more_hint:
                refs_parts.append(
                    f'<span class="ref-more" title="{more_hint}">'
                    f'+{len(all_refs) - cap:,} more — {more_hint}</span>'
                )
            refs_html = "".join(refs_parts) if refs_parts else "—"
            rows.append(
                f'<tr data-rowidx="{i}"{_row_style(i, default_show=default_rows)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono bold">{p["name"]}</td>'
                f'<td class="num">{p["obj_count"]}</td>'
                f'<td class="num red">{p["p1"]}</td>'
                f'<td class="num orange">{p["p2"]}</td>'
                f'<td class="num blue">{p["p3"]}</td>'
                f'<td class="num bold">{sc}</td>'
                f'<td>{badge}</td>'
                f'<td class="refs">{refs_html}</td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def ref_rows(ref_list: list) -> str:
        rows = []
        max_score = ref_list[0][1] if ref_list else 1
        for i, (ref, sc) in enumerate(ref_list, 1):
            bar_w = int(sc / max_score * 100)
            custom_cnt = agg["ref_custom_count"].get(ref, 0)
            rows.append(
                f'<tr data-rowidx="{i}"{_row_style(i)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono">{ref}</td>'
                f'<td class="num">{custom_cnt}</td>'
                f'<td class="num bold">{fmt_score(sc)}</td>'
                f'<td><div class="mini-bar"><div class="mini-bar-fill" style="width:{bar_w}%"></div></div></td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def ref_suc_rows(ref_list: list) -> str:
        rows = []
        max_score = ref_list[0][1] if ref_list else 1
        for i, (ref, sc) in enumerate(ref_list, 1):
            bar_w       = int(sc / max_score * 100)
            obj_cnt     = agg["ref_suc_custom_count"].get(ref, 0)
            pkg_cnt     = agg["ref_suc_pkg_count"].get(ref, 0)
            finding_cnt = agg["ref_suc_finding_count"].get(ref, 0)
            # colour-code concentration: green = very concentrated, amber = moderate, grey = spread
            if obj_cnt <= 5 and pkg_cnt == 1:
                conc_color = "var(--sap-success)"
                conc_title = "Highly concentrated — few objects, single package"
            elif obj_cnt <= 10 and pkg_cnt <= 2:
                conc_color = "var(--sap-warning)"
                conc_title = "Moderately concentrated"
            else:
                conc_color = "var(--sap-text-secondary)"
                conc_title = "Spread across many objects / packages"
            conc_html = (
                f'<span title="{conc_title}" style="color:{conc_color};font-weight:700;">'
                f'{obj_cnt} obj / {pkg_cnt} pkg</span>'
            )
            rows.append(
                f'<tr data-rowidx="{i}"{_row_style(i)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono">{ref}</td>'
                f'<td class="num">{finding_cnt}</td>'
                f'<td class="num bold">{fmt_score(sc)}</td>'
                f'<td style="text-align:right;">{conc_html}</td>'
                f'<td><div class="mini-bar"><div class="mini-bar-fill" style="width:{bar_w}%;background:var(--sap-success)"></div></div></td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def successor_by_object_rows() -> str:
        """One row per (custom object, referenced SAP object that has a successor).
        Sorted by referenced object name so every caller of the same SAP object —
        e.g. one BAPI used across many packages — groups together. Shows the
        object's current Clean Core level and the level it would reach if ALL its
        successor-available findings were migrated (worst-finding logic)."""
        LEVEL_KEY = {"1": "D", "2": "C", "3": "B", None: "A"}

        # index object metadata (level + potential level after migrating successors).
        # Keyed by the composite (name, type) key — obj_suc_detail uses the same key.
        obj_meta = {}
        for o in agg["objects"]:
            rem_p1 = o["p1"] - o["suc_p1"]
            rem_p2 = o["p2"] - o["suc_p2"]
            rem_p3 = o["p3"] - o["suc_p3"]
            pot = "1" if rem_p1 > 0 else ("2" if rem_p2 > 0 else ("3" if rem_p3 > 0 else None))
            obj_meta[(o["name"], o["type"])] = {
                "type": o["type"], "package": o["package"],
                "level": o["level"], "pot_level": pot, "score": o["score"],
            }

        # flatten obj_suc_detail into rows
        flat = []
        for obj_key, dets in agg["obj_suc_detail"].items():
            obj_name = obj_key[0] if isinstance(obj_key, tuple) else obj_key
            meta = obj_meta.get(obj_key, {})
            for d in dets:
                # successor target string
                if d["successors"]:
                    suc_str = ", ".join(
                        f'{s.get("objectType","")} {s.get("objectKey","")}'.strip()
                        for s in d["successors"]
                    )
                elif d["suc_concept"]:
                    suc_str = f'(concept) {d["suc_concept"]}'
                else:
                    suc_str = "— (successor flagged by ATC, not detailed in CR)"
                flat.append({
                    "ref": d["display_ref"],
                    "ref_sort": d["ref_name"],
                    "successor": suc_str,
                    "cr_state": d["cr_state"] or "—",
                    "prio": d["prio"],
                    "obj": obj_name,
                    "type": meta.get("type", ""),
                    "package": meta.get("package", ""),
                    "level": meta.get("level"),
                    "pot_level": meta.get("pot_level"),
                    "write_warning": d["write_warning"],
                })

        # sort: referenced object name, then object level (worst first), then object name
        rank = {"1": 3, "2": 2, "3": 1, None: 0}
        flat.sort(key=lambda r: (r["ref_sort"], -rank.get(r["level"], 0), r["obj"]))

        rows = []
        for i, r in enumerate(flat, 1):
            cur = LEVEL_KEY.get(r["level"], "?")
            pot = LEVEL_KEY.get(r["pot_level"], "?")
            cur_badge = level_badge(r["level"]) if r["level"] else '<span class="badge" style="background:#107e3e">Level A</span>'
            if r["pot_level"] == r["level"]:
                # this particular object can't change level (other findings hold it)
                transition = f'{cur_badge} <span style="color:var(--sap-text-secondary);font-size:0.75rem;">(no level change — other findings remain)</span>'
            else:
                pot_badge = (level_badge(r["pot_level"]) if r["pot_level"]
                             else '<span class="badge" style="background:#107e3e">Level A</span>')
                transition = f'{cur_badge} <span class="level-arrow">→</span> {pot_badge}'
            warn = ' <span class="write-warn">⚠ write</span>' if r["write_warning"] else ""
            prio_color = "var(--sap-error)" if r["prio"] == "1" else "var(--sap-warning)" if r["prio"] == "2" else "var(--sap-info)"
            rows.append(
                f'<tr data-rowidx="{i}"{_row_style(i)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono">{r["ref"]}</td>'
                f'<td class="mono" style="color:var(--sap-success);">{r["successor"]}{warn}</td>'
                f'<td style="font-size:0.75rem;">{r["cr_state"]}</td>'
                f'<td><span class="badge" style="background:{prio_color};font-size:0.65rem;">P{r["prio"]}</span></td>'
                f'<td class="mono">{r["obj"]}</td>'
                f'<td>{r["type"]}</td>'
                f'<td class="mono">{r["package"]}</td>'
                f'<td>{transition}</td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def incl_xref_rows() -> str:
        """Render the Include Cross-Reference table rows."""
        xref = agg.get("incl_xref", {})
        if not xref:
            return '<tr><td colspan="9" style="text-align:center;color:var(--sap-text-secondary);">No shared includes found.</td></tr>'
        # Sort by savings descending
        sorted_incls = sorted(xref.values(), key=lambda x: x["savings"], reverse=True)
        rows = []
        max_savings = sorted_incls[0]["savings"] if sorted_incls else 1
        for i, inc in enumerate(sorted_incls, 1):
            bar_w = int(inc["savings"] / max_savings * 100) if max_savings else 0
            # Build expandable parents list
            parents_html_parts = []
            for ptype, pname in inc["parents"][:20]:
                parents_html_parts.append(f'<span class="ref-chip">{ptype} {pname}</span>')
            if len(inc["parents"]) > 20:
                parents_html_parts.append(f'<span class="ref-more">+{len(inc["parents"])-20} more</span>')
            parents_html = "".join(parents_html_parts)

            panel_id = f"incl-detail-{inc['name'].replace('/','_').replace(' ','_').replace('=','_')}"
            rows.append(
                f'<tr data-rowidx="{i}"{" style=\"display:none;cursor:pointer;\"" if i > 10 else " style=\"cursor:pointer;\""} onclick="toggleInclDetail(\'{panel_id}\')">'
                f'<td class="rank">{i}</td>'
                f'<td class="mono bold" style="color:var(--sap-link);">{inc["name"]}</td>'
                f'<td class="num">{inc["n_parents"]}</td>'
                f'<td class="num">{inc["n_packages"]}</td>'
                f'<td class="num">{inc["unique_findings"]}</td>'
                f'<td class="num">{fmt_score(inc["unique_score"])}</td>'
                f'<td class="num">{fmt_score(inc["inflated_score"])}</td>'
                f'<td class="num bold" style="color:var(--sap-success);">{fmt_score(inc["savings"])} ({inc["savings_pct"]:.0f}%)</td>'
                f'<td><div class="mini-bar"><div class="mini-bar-fill" style="width:{bar_w}%;background:var(--sap-success)"></div></div></td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def incl_xref_detail_rows() -> str:
        """Render detailed parent breakdown for top shared includes."""
        xref = agg.get("incl_xref", {})
        if not xref:
            return ""
        sorted_incls = sorted(xref.values(), key=lambda x: x["savings"], reverse=True)

        # Build object lookup for level info
        obj_level_lookup = {}
        for o in agg["objects"]:
            obj_level_lookup[(o["name"], o["type"])] = o

        panels = []
        for i, inc in enumerate(sorted_incls, 1):
            panel_rows = []
            for ptype, pname in inc["parents"]:
                obj_info = obj_level_lookup.get((pname, ptype), {})
                level = obj_info.get("level", "?")
                score = obj_info.get("score", 0)
                pkg = obj_info.get("package", "")
                level_html = level_badge(level) if level in ("1","2","3") else '<span style="color:var(--sap-text-secondary);">—</span>'
                panel_rows.append(
                    f'<tr>'
                    f'<td>{ptype}</td>'
                    f'<td class="mono">{pname}</td>'
                    f'<td class="mono">{pkg}</td>'
                    f'<td>{level_html}</td>'
                    f'<td class="num">{fmt_score(score)}</td>'
                    f'</tr>'
                )
            panel_id = f"incl-detail-{inc['name'].replace('/','_').replace(' ','_').replace('=','_')}"
            panels.append(
                f'<div class="incl-detail-panel" data-inclidx="{i}" id="{panel_id}" style="display:none;margin-bottom:1.5rem;">'
                f'<div style="font-weight:700;margin-bottom:0.5rem;">Parents of <code>{inc["name"]}</code> '
                f'({inc["n_parents"]} objects, {inc["unique_findings"]} unique issues, '
                f'fix-once savings: {fmt_score(inc["savings"])} pts)</div>'
                f'<table style="width:100%;">'
                f'<thead><tr><th>Type</th><th>Parent Object</th><th>Package</th><th>Level</th><th class="num">Total Score</th></tr></thead>'
                f'<tbody>{"".join(panel_rows)}</tbody>'
                f'</table></div>'
            )
        return "\n".join(panels)

    # level distribution cards
    def level_cards() -> str:
        cards = []
        for key, label in [
            ("1", "Level D — Error"),
            ("2", "Level C — Warning"),
            ("3", "Level B — Info"),
        ]:
            color = LEVEL_COLOR[key]
            cnt   = level_dist.get(key, 0)
            p     = pct(cnt, total_objs)
            note  = "P1 Error" if key == "1" else "P2 Warning" if key == "2" else "P3 Info"
            cards.append(
                f'<div class="level-card" style="border-top: 4px solid {color}">'
                f'<div class="level-label" style="color:{color}">{label}</div>'
                f'<div class="level-count" id="lvl-{key}-count">{cnt}</div>'
                f'<div class="level-pct">objects (<span id="lvl-{key}-pct">{p}</span>%)</div>'
                f'<div class="level-note">worst finding = {note}</div>'
                f'</div>'
            )
        cards.append(
            f'<div class="level-card info-card">'
            f'<div class="level-label" style="color:#5a5a5a">Objects in analysis</div>'
            f'<div class="level-count" id="lvl-total">{total_objs}</div>'
            f'<div class="level-pct">with at least one finding</div>'
            f'<div class="level-note">Level A = no finding — not in ATC export</div>'
            f'</div>'
        )
        return "\n".join(cards)


    def cleanup_bar(red_pct: float, score: int) -> str:
        if red_pct >= 40:
            color = "#107e3e"
            cls   = "high"
        elif red_pct >= 15:
            color = "#e76500"
            cls   = "medium"
        else:
            color = "#9e9e9e"
            cls   = "low"
        w = int(red_pct)
        return (
            f'<div class="cleanup-bar-wrap">'
            f'<div class="cleanup-bar-bg">'
            f'<div class="cleanup-bar-fill" style="width:{w}%;background:{color}"></div>'
            f'</div>'
            f'<span class="cleanup-pct {cls}">{red_pct:.1f}%</span>'
            f'</div>'
        )

    def size_tag(score: int) -> str:
        if score >= 10000:
            label, bg = "XL", "#ffe0b2"
        elif score >= 1000:
            label, bg = "L",  "#fff9c4"
        elif score >= 200:
            label, bg = "M",  "#e8f5e9"
        else:
            label, bg = "S",  "#f5f5f5"
        return f'<span class="size-tag" style="background:{bg}">{label}</span>'

    def pkg_cleanup_rows(pkg_list: list) -> str:
        max_score = max((p["score"] for p in pkg_list), default=1)
        rows = []
        for i, p in enumerate(pkg_list, 1):
            bar  = cleanup_bar(p["red_pct"], p["score"])
            sc_w = int(p["score"] / max_score * 100)
            sc_bar = (
                f'<div style="display:flex;align-items:center;gap:0.4rem;">'
                f'<div style="flex:1;height:6px;background:#e8edf5;border-radius:3px;min-width:60px;">'
                f'<div style="width:{sc_w}%;height:6px;background:#0070f2;border-radius:3px;"></div>'
                f'</div>'
                f'<span style="font-size:0.8rem;font-variant-numeric:tabular-nums;min-width:4rem;text-align:right;">{fmt_score(p["score"])}</span>'
                f'</div>'
            )
            rows.append(
                f'<tr data-rowidx="{i}"{_row_style(i)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono bold">{p["name"]}</td>'
                f'<td>{sc_bar}</td>'
                f'<td class="num">{fmt_score(p["pot_score"])}</td>'
                f'<td class="num" style="color:var(--sap-success);font-weight:700;">{fmt_score(p["reduction"])}</td>'
                f'<td>{bar}</td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def obj_cleanup_rows(obj_list: list) -> str:
        rows = []
        for i, o in enumerate(obj_list, 1):
            bar = cleanup_bar(o["red_pct"], o["score"])
            tag = size_tag(o["score"])
            flag = _usage_flag(o)
            rows.append(
                f'<tr data-rowidx="{i}"{_row_style(i)}>'
                f'<td class="rank">{i}</td>'
                f'<td class="mono">{flag}{o["name"]}</td>'
                f'<td class="mono">{o["package"]}</td>'
                f'<td>{tag} {fmt_score(o["score"])}</td>'
                f'<td class="num">{fmt_score(o["pot_score"])}</td>'
                f'<td class="num" style="color:var(--sap-success);font-weight:700;">−{fmt_score(o["reduction"])}</td>'
                f'<td>{bar}</td>'
                f'</tr>'
            )
        return "\n".join(rows)

    def level_upgrade_groups_html(upgrades: list) -> str:
        """Render upgrade objects grouped by transition type, sorted best-jump first."""
        LEVEL_NAME  = {"1": "Level D", "2": "Level C", "3": "Level B", None: "Level A (fully clean)"}
        LEVEL_COLOR_UP = {"1": "#bb0000", "2": "#e76500", "3": "#0070f2", None: "#107e3e"}
        SUC_CLASS_LABEL = {
            "oneObject":       "one successor object",
            "multipleObjects": "multiple successor objects",
            "concept":         "successor concept (no specific object yet)",
            "":                "no successor details in CR",
        }
        TRANSITION_ORDER = [("1",None),("1","2"),("1","3"),("2",None),("2","3"),("3",None)]

        from collections import defaultdict
        groups = defaultdict(list)
        for u in upgrades:
            groups[(u["level"], u["pot_level"])].append(u)

        uid_counter = [0]

        def make_detail_panel(obj_name: str, obj_type_str: str) -> str:
            details = agg["obj_suc_detail"].get((obj_name, obj_type_str), [])
            if not details:
                return ""
            uid_counter[0] += 1
            panel_id = f"suc-detail-{uid_counter[0]}"
            rows_html = []
            has_any_warning = False
            for d in details:
                if d["successors"]:
                    suc_targets = ", ".join(
                        f'<code>{s.get("objectType","")} {s.get("objectKey","")}</code>'
                        for s in d["successors"]
                    )
                    suc_desc = f'{SUC_CLASS_LABEL.get(d["suc_class"], d["suc_class"])}: {suc_targets}'
                elif d["suc_concept"]:
                    suc_desc = f'Successor concept: <em>{d["suc_concept"]}</em> (no specific object listed in CR yet)'
                else:
                    suc_desc = "Successor identified in ATC but not detailed in Cloudification Repository"

                prio_color = "var(--sap-error)" if d["prio"] == "1" else "var(--sap-warning)" if d["prio"] == "2" else "var(--sap-info)"
                prio_badge = f'<span class="badge" style="background:{prio_color};font-size:0.65rem;">P{d["prio"]}</span>'
                count_str  = f' ({d["count"]}×)' if d.get("count", 1) > 1 else ""

                warn_html = ""
                if d["write_warning"]:
                    has_any_warning = True
                    warn_html = '<span class="write-warn">⚠ Write access — CDS successor covers reads only. Verify whether a write successor exists before migrating.</span>'

                rows_html.append(
                    f'<div class="suc-row">'
                    f'<span class="suc-arrow">→</span>'
                    f'<div>'
                    f'<span class="suc-ref">{d["display_ref"]}</span>{count_str} {prio_badge}'
                    f'<div class="suc-meta">{suc_desc}{warn_html}</div>'
                    f'</div>'
                    f'</div>'
                )

            toggle_label = "Show successor details"
            if has_any_warning:
                toggle_label += ' ⚠'

            return (
                f'<button class="detail-toggle" onclick="toggleDetail(\'{panel_id}\')" id="btn-{panel_id}">{toggle_label}</button>'
                f'<div class="detail-panel" id="{panel_id}">'
                f'<strong style="font-size:0.75rem;color:var(--sap-text-secondary);">'
                f'Referenced objects with potential successor — verify scope before migrating</strong>'
                + "".join(rows_html)
                + f'</div>'
            )

        html_parts = []
        for cur, pot in TRANSITION_ORDER:
            objs = groups.get((cur, pot), [])
            if not objs:
                continue
            cur_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[cur]}">{LEVEL_NAME[cur]}</span>'

            # For "→ Level A" transitions, split by whether the object type can
            # technically be placed under ABAP Cloud Language Version.
            # Types that cannot (PROG, SSFO, VIEW, …) are capped at Level B* —
            # their technical debt score can reach 0 but Level A is not achievable.
            if pot is None:
                capable   = [o for o in objs if o.get("can_reach_a", True)]
                b_star    = [o for o in objs if not o.get("can_reach_a", True)]
                sublists  = []
                if capable:
                    sublists.append((None, capable, False))   # (pot_level, list, is_b_star)
                if b_star:
                    sublists.append(("3", b_star, True))      # pot_level "3" = Level B
            else:
                sublists = [(pot, objs, False)]

            for pot_level, subobjs, is_b_star in sublists:
                if is_b_star:
                    pot_badge  = (
                        f'<span class="badge" style="background:#0070f2">Level B</span>'
                        f'<sup style="font-size:0.6rem;color:var(--sap-text-secondary);margin-left:2px;" '
                        f'title="Score can reach 0, but ABAP Cloud Language Version is not technically applicable for this object type">*</sup>'
                    )
                    group_note = (
                        "— all findings reference objects with a potential successor. "
                        "<strong>These object types cannot use ABAP Cloud Language Version</strong> "
                        "(e.g. PROG, SSFO, VIEW) — the technical debt score can reach 0 but "
                        "the highest achievable clean core level is <strong>Level B</strong>."
                    )
                    tab_suffix = f"up-{cur}-bstar"
                else:
                    pot_badge  = f'<span class="badge" style="background:{LEVEL_COLOR_UP[pot_level]}">{LEVEL_NAME[pot_level]}</span>'
                    if pot_level is None:
                        group_note = (
                            "— all findings reference objects with a potential successor in the "
                            "Cloudification Repository. These object types support ABAP Cloud "
                            "Language Version — Level A is technically achievable after migration "
                            "(subject to functional verification)."
                        )
                    else:
                        group_note = "— all worst-priority findings reference objects with a potential successor"
                    tab_suffix = f"up-{cur}-{'none' if pot_level is None else pot_level}"

                rows = []
                for _row_i, o in enumerate(sorted(subobjs, key=lambda x: -x["score"]), 1):
                    suc_parts = []
                    if o["suc_p1"]: suc_parts.append(f'<span style="color:var(--sap-error)">{o["suc_p1"]} P1</span>')
                    if o["suc_p2"]: suc_parts.append(f'<span style="color:var(--sap-warning)">{o["suc_p2"]} P2</span>')
                    if o["suc_p3"]: suc_parts.append(f'<span style="color:var(--sap-info)">{o["suc_p3"]} P3</span>')
                    suc_str = " + ".join(suc_parts) + " with potential successor"

                    rem_parts = []
                    if o["rem_p1"]: rem_parts.append(f'<span style="color:var(--sap-error)">{o["rem_p1"]} P1</span>')
                    if o["rem_p2"]: rem_parts.append(f'<span style="color:var(--sap-warning)">{o["rem_p2"]} P2</span>')
                    if o["rem_p3"]: rem_parts.append(f'<span style="color:var(--sap-info)">{o["rem_p3"]} P3</span>')
                    rem_str = (", ".join(rem_parts) + " remaining") if rem_parts else \
                        '<span style="color:var(--sap-success);font-weight:700;">none — potentially fully clean</span>'

                    tag = size_tag(o["score"])
                    detail_html = make_detail_panel(o["name"], o["type"])
                    flag = _usage_flag(o)
                    rows.append(
                        f'<tr data-rowidx="{_row_i}">'
                        f'<td class="mono">{flag}{o["name"]}</td>'
                        f'<td>{o["type"]}</td>'
                        f'<td class="mono">{o["package"]}</td>'
                        f'<td>{tag} {fmt_score(o["score"])}</td>'
                        f'<td style="font-size:0.8rem;">{suc_str}<br/>{detail_html}</td>'
                        f'<td style="font-size:0.8rem;">{rem_str}</td>'
                        f'</tr>'
                    )

                html_parts.append((tab_suffix, cur_badge, pot_badge, len(subobjs), group_note, rows))

        return html_parts

    def upgrade_subtabs_html(groups: list) -> str:
        """Render transition groups as plain-JS sub-tabs — no anchoring needed."""
        if not groups:
            return '<p style="color:var(--sap-text-secondary);">No upgrade candidates found.</p>'

        tab_bar_items = []
        tab_panels    = []
        for i, (tab_key, cur_badge, pot_badge, count, group_note, rows) in enumerate(groups):
            active_cls = " active" if i == 0 else ""
            tab_bar_items.append(
                f'<button class="subtab-btn{active_cls}" id="btn-{tab_key}" '
                f'onclick="showUpgradeTab(\'{tab_key}\')">'
                f'{cur_badge} <span class="subtab-arrow">→</span> {pot_badge}'
                f'<span class="upgrade-count-badge">{count}</span>'
                f'</button>'
            )
            display = '' if i == 0 else 'display:none;'
            tbl_id = f"uptbl-{tab_key}"
            tab_panels.append(
                f'<div class="upgrade-subtab-panel" id="panel-{tab_key}" style="{display}">'
                f'<p style="font-size:0.8rem;color:var(--sap-text-secondary);margin-bottom:0.75rem;">{group_note}'
                f'<span style="float:right;">{upgrade_count_control(tbl_id, count, "applyUpgradeRowCount")}</span></p>'
                f'<div class="table-wrap"><table id="{tbl_id}" style="table-layout:fixed;width:100%;">'
                f'<colgroup>'
                f'<col style="width:24%"/>'
                f'<col style="width:6%"/>'
                f'<col style="width:16%"/>'
                f'<col style="width:8%"/>'
                f'<col style="width:24%"/>'
                f'<col style="width:22%"/>'
                f'</colgroup>'
                f'<thead><tr>'
                f'<th>Object</th><th>Type</th><th>Package</th>'
                f'<th>Score</th><th>Potential successor findings</th><th>Remaining after migration</th>'
                f'</tr></thead>'
                f'<tbody>{"".join(rows)}</tbody>'
                f'</table></div>'
                f'</div>'
            )

        all_keys = [tab_key for tab_key, *_ in groups]
        keys_js  = json.dumps(all_keys)
        return f"""
    <div class="subtab-label">Select a transition type:</div>
    <div class="subtab-bar">{"".join(tab_bar_items)}</div>
    {"".join(tab_panels)}
    <script>
    var _upgradeTabKeys = {keys_js};
    function showUpgradeTab(key) {{
      _upgradeTabKeys.forEach(function(k) {{
        var panel = document.getElementById('panel-' + k);
        var btn   = document.getElementById('btn-' + k);
        if (panel) panel.style.display = (k === key) ? '' : 'none';
        if (btn) btn.classList.toggle('active', k === key);
      }});
    }}
    </script>"""

    def _upgrade_transition_rows(upgrades: list) -> list:
        """Shared row model for the obj-upgrade summary: one entry per rendered row.

        Returns [(tab_key, cur, pot_level, is_b_star, subobjs), ...] in display order.
        Both the HTML renderer and the per-package reduction payload consume this so
        the two can never drift out of sync.
        """
        TRANSITION_ORDER = [("1",None),("1","2"),("1","3"),("2",None),("2","3"),("3",None)]
        from collections import defaultdict
        groups = defaultdict(list)
        for u in upgrades:
            groups[(u["level"], u["pot_level"])].append(u)

        result = []
        for cur, pot in TRANSITION_ORDER:
            objs = groups.get((cur, pot), [])
            if not objs:
                continue
            if pot is None:
                capable = [o for o in objs if o.get("can_reach_a", True)]
                b_star  = [o for o in objs if not o.get("can_reach_a", True)]
                sublists = []
                if capable:
                    sublists.append((None, capable, False))
                if b_star:
                    sublists.append(("3", b_star, True))
            else:
                sublists = [(pot, objs, False)]
            for pot_level, subobjs, is_b_star in sublists:
                tab_key = (f"up-{cur}-bstar" if is_b_star
                           else f"up-{cur}-{'none' if pot_level is None else pot_level}")
                result.append((tab_key, cur, pot_level, is_b_star, subobjs))
        return result

    def upgrade_summary_html(upgrades: list) -> str:
        """Compact summary table: one row per transition, switches to that sub-tab on click."""
        LEVEL_NAME  = {"1": "Level D", "2": "Level C", "3": "Level B", None: "Level A"}
        LEVEL_COLOR_UP = {"1": "#bb0000", "2": "#e76500", "3": "#0070f2", None: "#107e3e"}

        rows = []
        for tab_key, cur, pot_level, is_b_star, subobjs in _upgrade_transition_rows(upgrades):
            cur_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[cur]}">{LEVEL_NAME[cur]}</span>'
            if is_b_star:
                pot_badge = (
                    f'<span class="badge" style="background:#0070f2">Level B</span>'
                    f'<sup style="font-size:0.6rem;color:var(--sap-text-secondary);margin-left:2px;" '
                    f'title="Score can reach 0, but Level A is not technically applicable for these object types">*</sup>'
                )
            else:
                pot_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[pot_level]}">{LEVEL_NAME[pot_level]}</span>'

            total_score_sum = sum(o["score"] for o in subobjs)
            rows.append(
                f'<tr class="clickable-row" data-rowidx="{len(rows)+1}" data-upgkey="{tab_key}" onclick="goToTab(\'obj-upgrades\');setTimeout(function(){{showUpgradeTab(\'{tab_key}\')}},80);">'
                f'<td><span class="level-transition">{cur_badge} <span class="level-arrow">→</span> {pot_badge}</span></td>'
                f'<td class="num bold">{len(subobjs)}</td>'
                f'<td class="num">{fmt_score(total_score_sum)}</td>'
                f'<td style="color:var(--sap-accent);font-size:0.8rem;white-space:nowrap;">View details →</td>'
                f'</tr>'
            )

        return f"""
    <div class="table-wrap">
      <table id="tbl-obj-upgrade-summary">
        <thead>
          <tr>
            <th>Transition</th>
            <th class="num">Objects</th>
            <th class="num">Combined Score</th>
            <th></th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>"""

    def pkg_level_upgrade_html(upgrades: list) -> str:
        LEVEL_NAME     = {"1": "Level D", "2": "Level C", "3": "Level B", None: "Level A (fully clean)"}
        LEVEL_COLOR_UP = {"1": "#bb0000", "2": "#e76500", "3": "#0070f2", None: "#107e3e"}

        if not upgrades:
            return """
  <div class="section-title" style="border-bottom-color: var(--sap-success); font-size:0.9rem; margin-top:0.25rem;">
    Level Upgrade Candidates — Packages
  </div>
  <div class="card">
    <div class="notice" style="background:#f0faf0; border-color:#a0d8a0; margin-bottom:0;">
      <span class="notice-icon" style="color:var(--sap-success);">✓</span>
      <span>No package can improve its Clean Core Level based on available successors alone.
      Individual objects within packages may still be upgradeable — see the <strong>Obj Upgrades</strong> tab.</span>
    </div>
  </div>"""

        rows = []
        for p in upgrades:
            cur_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[p["level"]]}">{LEVEL_NAME[p["level"]]}</span>'
            pot_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[p["pot_level"]]}">{LEVEL_NAME[p["pot_level"]]}</span>'

            suc_parts = []
            if p["suc_p1"]: suc_parts.append(f'<span style="color:var(--sap-error)">{p["suc_p1"]} P1</span>')
            if p["suc_p2"]: suc_parts.append(f'<span style="color:var(--sap-warning)">{p["suc_p2"]} P2</span>')
            if p["suc_p3"]: suc_parts.append(f'<span style="color:var(--sap-info)">{p["suc_p3"]} P3</span>')
            suc_str = " + ".join(suc_parts)

            rem_parts = []
            if p["rem_p1"]: rem_parts.append(f'<span style="color:var(--sap-error)">{p["rem_p1"]} P1</span>')
            if p["rem_p2"]: rem_parts.append(f'<span style="color:var(--sap-warning)">{p["rem_p2"]} P2</span>')
            if p["rem_p3"]: rem_parts.append(f'<span style="color:var(--sap-info)">{p["rem_p3"]} P3</span>')
            rem_str = (", ".join(rem_parts) + " remaining") if rem_parts else \
                '<span style="color:var(--sap-success);font-weight:700;">none — potentially fully clean</span>'

            pkg_panel_id = f"pkg-panel-{p['name'].replace(' ', '_')}"
            rows.append(
                f'<tr class="clickable-row" data-rowidx="{len(rows)+1}" onclick="goToTab(\'pkg-upgrades\');setTimeout(function(){{showPkgPanel(\'{pkg_panel_id}\')}},80);">'
                f'<td class="mono bold">{p["name"]}</td>'
                f'<td class="num">{p["obj_count"]}</td>'
                f'<td><span class="level-transition">{cur_badge} <span class="level-arrow">→</span> {pot_badge}</span></td>'
                f'<td class="num bold">{fmt_score(p["score"])}</td>'
                f'<td style="font-size:0.8rem;">{suc_str}</td>'
                f'<td style="font-size:0.8rem;">{rem_str}</td>'
                f'<td style="color:var(--sap-accent);font-size:0.8rem;white-space:nowrap;">View details →</td>'
                f'</tr>'
            )

        return f"""
  <div class="section-title" style="border-bottom-color: var(--sap-success); font-size:0.9rem; margin-top:0.25rem;">
    Level Upgrade Candidates — Packages
    <span class="count-tag" id="upg-pkg-count-dash" style="background:var(--sap-success);">{len(upgrades)} packages</span>
    {upgrade_count_control("tbl-pkg-upgrade-summary", len(upgrades), "applyUpgradeRowCount")}
  </div>
  <div class="card">
    <div class="notice" style="margin-bottom:1rem; background:#f0faf0; border-color:#a0d8a0;">
      <span class="notice-icon" style="color:var(--sap-success);">✓</span>
      <span>
        These packages could improve their overall Clean Core Level if all successor-available
        findings across their objects were migrated. The package level is determined by its
        worst-level object — so a package is upgradeable only when <em>all</em> objects
        driving the worst priority level have successor-available findings.
        As always, verify each successor before planning the migration.
      </span>
    </div>
    <div class="table-wrap">
      <table id="tbl-pkg-upgrade-summary">
        <thead>
          <tr>
            <th>Package</th>
            <th class="num">Objects</th>
            <th>Potential Transition</th>
            <th class="num">Score</th>
            <th>Findings with Successor</th>
            <th>Remaining after Migration</th>
            <th></th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
  </div>"""

    def pkg_upgrade_detail_html(pkg_upgrades: list, agg: dict) -> str:
        """For each upgradeable package, list all its objects with upgrade info."""
        LEVEL_NAME     = {"1": "Level D", "2": "Level C", "3": "Level B", None: "Level A (fully clean)"}
        LEVEL_COLOR_UP = {"1": "#bb0000", "2": "#e76500", "3": "#0070f2", None: "#107e3e"}
        SUC_CLASS_LABEL = {
            "oneObject":       "one successor object",
            "multipleObjects": "multiple successor objects",
            "concept":         "successor concept (no specific object yet)",
            "":                "no successor details in CR",
        }

        if not pkg_upgrades:
            return '<p style="color:var(--sap-text-secondary);font-size:0.875rem;">No packages qualify for a level upgrade based on available successors.</p>'

        uid_counter = [0]

        def make_detail_panel(obj_name: str, obj_type_str: str) -> str:
            details = agg["obj_suc_detail"].get((obj_name, obj_type_str), [])
            if not details:
                return ""
            uid_counter[0] += 1
            panel_id = f"pkgd-{uid_counter[0]}"
            rows_html = []
            has_any_warning = False
            for d in details:
                if d["successors"]:
                    suc_targets = ", ".join(
                        f'<code>{s.get("objectType","")} {s.get("objectKey","")}</code>'
                        for s in d["successors"]
                    )
                    suc_desc = f'{SUC_CLASS_LABEL.get(d["suc_class"], d["suc_class"])}: {suc_targets}'
                elif d["suc_concept"]:
                    suc_desc = f'Successor concept: <em>{d["suc_concept"]}</em>'
                else:
                    suc_desc = "Successor identified in ATC but not detailed in CR"
                prio_color = "var(--sap-error)" if d["prio"] == "1" else "var(--sap-warning)" if d["prio"] == "2" else "var(--sap-info)"
                prio_badge = f'<span class="badge" style="background:{prio_color};font-size:0.65rem;">P{d["prio"]}</span>'
                count_str  = f' ({d["count"]}×)' if d.get("count", 1) > 1 else ""
                warn_html = ""
                if d["write_warning"]:
                    has_any_warning = True
                    warn_html = '<span class="write-warn">⚠ Write access — CDS successor covers reads only.</span>'
                rows_html.append(
                    f'<div class="suc-row">'
                    f'<span class="suc-arrow">→</span>'
                    f'<div><span class="suc-ref">{d["display_ref"]}</span>{count_str} {prio_badge}'
                    f'<div class="suc-meta">{suc_desc}{warn_html}</div></div></div>'
                )
            toggle_label = "Show successor details" + (" ⚠" if has_any_warning else "")
            return (
                f'<button class="detail-toggle" onclick="toggleDetail(\'{panel_id}\')" id="btn-{panel_id}">{toggle_label}</button>'
                f'<div class="detail-panel" id="{panel_id}">{"".join(rows_html)}</div>'
            )

        parts = []
        obj_by_pkg = defaultdict(list)
        for o in agg["objects"]:
            obj_by_pkg[o["package"]].append(o)

        for _pkg_idx, p in enumerate(pkg_upgrades, 1):
            cur_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[p["level"]]}">{LEVEL_NAME[p["level"]]}</span>'
            pot_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[p["pot_level"]]}">{LEVEL_NAME[p["pot_level"]]}</span>'
            all_pkg_objs = sorted(obj_by_pkg.get(p["name"], []), key=lambda x: x["score"], reverse=True)

            # Only show objects that are themselves upgrade candidates
            def _worst(a, b, c): return "1" if a > 0 else ("2" if b > 0 else ("3" if c > 0 else None))
            def _is_candidate(o):
                rem_p1 = o["p1"] - o["suc_p1"]
                rem_p2 = o["p2"] - o["suc_p2"]
                rem_p3 = o["p3"] - o["suc_p3"]
                return _worst(rem_p1, rem_p2, rem_p3) != o["level"]
            pkg_objs = [o for o in all_pkg_objs if _is_candidate(o)]

            obj_rows_html = []
            for o in pkg_objs:
                o_cur_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[o["level"]]}">{LEVEL_NAME[o["level"]]}</span>'
                rem_p1 = o["p1"] - o["suc_p1"]
                rem_p2 = o["p2"] - o["suc_p2"]
                rem_p3 = o["p3"] - o["suc_p3"]
                pot_lv = _worst(rem_p1, rem_p2, rem_p3)
                if pot_lv != o["level"]:
                    o_pot_badge = f'<span class="badge" style="background:{LEVEL_COLOR_UP[pot_lv]}">{LEVEL_NAME[pot_lv]}</span>'
                    transition  = f'<span class="level-transition">{o_cur_badge} <span class="level-arrow">→</span> {o_pot_badge}</span>'
                else:
                    transition = o_cur_badge
                detail = make_detail_panel(o["name"], o["type"])
                flag = _usage_flag(o)
                obj_rows_html.append(
                    f'<tr>'
                    f'<td class="mono">{flag}{o["name"]}</td>'
                    f'<td>{o["type"]}</td>'
                    f'<td class="num bold">{fmt_score(o["score"])}</td>'
                    f'<td>{transition}</td>'
                    f'<td style="font-size:0.8rem;">{detail}</td>'
                    f'</tr>'
                )

            pkg_panel_id = f"pkg-panel-{p['name'].replace(' ', '_')}"
            parts.append(f"""
    <div class="transition-group upgrade-pkg-panel" data-pkgidx="{_pkg_idx}" data-pkg="{p["name"]}" id="{pkg_panel_id}" style="margin-bottom:1.5rem;">
      <div class="transition-group-header">
        <span class="mono bold" style="font-size:0.85rem;">{p["name"]}</span>
        <span class="level-transition">{cur_badge} <span class="level-arrow">→</span> {pot_badge}</span>
        <span class="upgrade-count-badge">{p["obj_count"]} objects</span>
        <span style="color:var(--sap-text-secondary);font-size:0.75rem;">score: {fmt_score(p["score"])}</span>
      </div>
      <div class="table-wrap">
        <table style="table-layout:fixed;width:100%;">
          <colgroup>
            <col style="width:28%"/>
            <col style="width:6%"/>
            <col style="width:8%"/>
            <col style="width:20%"/>
            <col style="width:38%"/>
          </colgroup>
          <thead><tr>
            <th>Object</th><th>Type</th><th class="num">Score</th>
            <th>Level / Potential Transition</th><th>Successor Details</th>
          </tr></thead>
          <tbody>{"".join(obj_rows_html)}</tbody>
        </table>
      </div>
    </div>""")

        all_pkg_ids = json.dumps([f"pkg-panel-{p['name'].replace(' ', '_')}" for p in pkg_upgrades])
        show_fn = f"""<script>
    var _pkgPanelIds = {all_pkg_ids};
    function showPkgPanel(panelId) {{
      _pkgPanelIds.forEach(function(id) {{
        var el = document.getElementById(id);
        if (el) el.style.display = (id === panelId) ? '' : 'none';
      }});
      var backEl = document.getElementById('pkg-panel-back');
      if (backEl) backEl.style.display = '';
    }}
    function showAllPkgPanels() {{
      _applyUpgradePanelVisibility();
    }}
    </script>"""
        back_btn = '<div id="pkg-panel-back" style="display:none;margin-bottom:0.75rem;"><button class="back-btn" onclick="showAllPkgPanels()">← Show all packages</button></div>'
        return back_btn + "\n".join(parts) + show_fn

    level_upgrades = agg["level_upgrades"]
    # number of distinct transition rows in the Objects upgrade-summary table
    _obj_upgrade_transition_count = len({(u["level"], u["pot_level"]) for u in level_upgrades})

    # cleanup data: render all rows, revealed via dropdown (default 10).
    cleanup_pkgs_all = sorted(agg["packages"], key=lambda x: x["red_pct"], reverse=True)
    cleanup_pkgs = cleanup_pkgs_all
    pkg_level_upgrades = agg["pkg_level_upgrades"]

    # objects by absolute reduction (min score 50 to filter noise)
    cleanup_objs_abs_all = sorted(
        [o for o in agg["objects"] if o["score"] >= 50],
        key=lambda x: x["reduction"], reverse=True
    )
    cleanup_objs_abs = cleanup_objs_abs_all

    # objects by % reduction (min score 100 for meaningful % comparison)
    cleanup_objs_pct_all = sorted(
        [o for o in agg["objects"] if o["score"] >= 100],
        key=lambda x: x["red_pct"], reverse=True
    )
    cleanup_objs_pct = cleanup_objs_pct_all

    # Keep every package so a filter can chart packages beyond the unfiltered cap.
    # The dropdown still limits the number of displayed bars.
    chart_pkgs  = agg["packages"]
    pkg_labels  = json.dumps([p["name"] for p in chart_pkgs])
    pkg_scores  = json.dumps([p["score"] for p in chart_pkgs])
    pkg_p1      = json.dumps([p["p1"] * 10 for p in chart_pkgs])
    pkg_p2      = json.dumps([p["p2"] * 5  for p in chart_pkgs])
    pkg_p3      = json.dumps([p["p3"] * 1  for p in chart_pkgs])

    # Chart dropdown options adapt to CHART_MAX (only steps we actually plotted).
    _chart_cap = min(CHART_MAX, len(agg["packages"]))
    _chart_opts = []
    for n in (10, 25, 50, 75, 100):
        if n < _chart_cap:
            sel = " selected" if n == 10 else ""
            _chart_opts.append(f'<option value="{n}"{sel}>{n}</option>')
    _sel_all = " selected" if _chart_cap <= 10 else ""
    _chart_opts.append(f'<option value="{_chart_cap}"{_sel_all}>{_chart_cap}</option>')
    chart_count_options = "".join(_chart_opts)

    # Refs/pkg dropdown options adapt to CHIP_CAP (how many chips we render per row).
    _refpkg_opts = ['<option value="5" selected>5</option>']
    for n in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500):
        if n < CHIP_CAP:
            _refpkg_opts.append(f'<option value="{n}">{n}</option>')
    # "Max" reveals every rendered chip (CHIP_CAP); label shows the number.
    _refpkg_opts.append(f'<option value="{CHIP_CAP}">Max ({CHIP_CAP:,})</option>')
    refpkg_options = "".join(_refpkg_opts)

    # All Data → All Packages "SAP Objects" dropdown. This table renders ALL chips
    # (uncapped), so Max reaches the true maximum refs in any package.
    _adref_opts = ['<option value="5" selected>5</option>']
    for n in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 750, 1000):
        if n < max_pkg_refs:
            _adref_opts.append(f'<option value="{n}">{n}</option>')
    _adref_opts.append(f'<option value="{max_pkg_refs}">Max ({max_pkg_refs:,})</option>')
    alldata_refpkg_options = "".join(_adref_opts)

    # All Data "Show N" dropdowns. Default to "Max" (all rows) so these complete-view
    # tables stay fully visible for Ctrl+F; the user can shrink them for a quick look.
    def alldata_control(table_id: str, total: int) -> str:
        opts = []
        for n in (10, 20, 50, 100, 200, 500, 1000):
            if n < total:
                opts.append(f'<option value="{n}">{n}</option>')
        opts.append(f'<option value="{total}" selected>Max ({total:,})</option>')
        return (
            '<span class="rowcount-ctl">Show '
            f'<select class="rowcount-select" data-table="{table_id}" '
            'onchange="applyRowCount(this.value, this.dataset.table)">'
            + "".join(opts) +
            f'</select></span>{export_button(table_id)}'
        )

    alldata_pkg_control = alldata_control("tbl-alldata-pkg", len(agg["packages"]))
    alldata_obj_control = alldata_control("tbl-alldata-obj", len(agg["objects"]))
    alldata_ref_control = alldata_control("tbl-alldata-ref", len(agg["ref_impact"]))
    alldata_suc_control = alldata_control(
        "tbl-suc-by-obj", sum(len(v) for v in agg["obj_suc_detail"].values())
    )
    alldata_incl_control = alldata_control("tbl-incl-xref", len(agg.get("incl_xref", {})))

    # ── Level D Investigation ─────────────────────────────────────────────
    # Categorise every Level D object (p1 > 0) by the nature of its P1 findings:
    #   "with_suc"      — all P1 findings have a proper (non-read-only) successor
    #   "read_suc_only" — all P1 findings have a successor but it is a read-only
    #                     CDS view; the Level D comes from write access (UPDATE/
    #                     INSERT/DELETE on TABL) which the CDS successor does not cover
    #   "without_suc"   — at least one P1 finding has no known successor at all
    level_d_objs = [o for o in agg["objects"] if o["p1"] > 0]

    def _ld_cat(o):
        if o["p1"] > o["suc_p1"]:
            return "without_suc"
        obj_key = (o["name"], o["type"])
        p1_suc  = [d for d in agg["obj_suc_detail"].get(obj_key, []) if d["prio"] == "1"]
        if any(d.get("write_warning") for d in p1_suc):
            return "read_suc_only"
        return "with_suc"

    level_d_without_suc = sorted([o for o in level_d_objs if _ld_cat(o) == "without_suc"],    key=lambda x: (-x["p1"], -x["score"]))
    level_d_read_suc    = sorted([o for o in level_d_objs if _ld_cat(o) == "read_suc_only"],  key=lambda x: (-x["p1"], -x["score"]))
    level_d_with_suc    = sorted([o for o in level_d_objs if _ld_cat(o) == "with_suc"],       key=lambda x: (-x["p1"], -x["score"]))

    _ld_uid_ctr = [0]

    def level_d_p1_panel(obj_name_str: str, obj_type_str: str) -> str:
        """Expandable detail panel listing every P1 finding for a Level D object,
        split into those that have a successor and those that do not."""
        obj_key   = (obj_name_str, obj_type_str)
        suc_p1    = [d for d in agg["obj_suc_detail"].get(obj_key, []) if d["prio"] == "1"]
        nonsuc_p1 = agg.get("obj_p1_nonsuc_detail", {}).get(obj_key, [])
        if not suc_p1 and not nonsuc_p1:
            return '<span style="color:var(--sap-text-secondary);font-size:0.75rem;">—</span>'
        _ld_uid_ctr[0] += 1
        panel_id  = f"ldp-{_ld_uid_ctr[0]}"
        rows_html = []
        has_warn  = False
        _SUC_CLASS = {
            "oneObject":       "one successor object",
            "multipleObjects": "multiple successor objects",
            "concept":         "successor concept (no specific object yet)",
            "":                "no successor details in CR",
        }
        for d in suc_p1:
            if d["successors"]:
                suc_targets = ", ".join(
                    f'<code>{s.get("objectType","")}&nbsp;{s.get("objectKey","")}</code>'
                    for s in d["successors"]
                )
                suc_desc = f'{_SUC_CLASS.get(d["suc_class"], d["suc_class"])}: {suc_targets}'
            elif d["suc_concept"]:
                suc_desc = f'successor concept: <em>{d["suc_concept"]}</em>'
            else:
                suc_desc = "Successor flagged by ATC — not detailed in CR"
            count_str = f' ({d["count"]}×)' if d.get("count", 1) > 1 else ""
            warn_html = ""
            if d.get("write_warning"):
                has_warn = True
                warn_html = '<span class="write-warn">⚠ write access — CDS successor is read-only</span>'
            rows_html.append(
                f'<div class="suc-row">'
                f'<span style="color:var(--sap-error);font-weight:700;flex-shrink:0;margin-top:1px;">P1</span>'
                f'<div><span class="suc-ref">{d["display_ref"]}</span>{count_str}'
                f'<div class="suc-meta" style="color:var(--sap-success);">{suc_desc}{warn_html}</div>'
                f'</div></div>'
            )
        for d in nonsuc_p1:
            count_str = f' ({d["count"]}×)' if d.get("count", 1) > 1 else ""
            disp = d["display_ref"] or d["msg"] or "(—)"
            label = MSG_LABEL.get(d["msg"], "")
            label_html = (
                f'<div class="suc-meta">{label}'
                f' · <code style="color:var(--sap-text-secondary);font-size:0.72rem;">{d["msg"]}</code></div>'
            ) if label else (
                f'<div class="suc-meta">no successor identified'
                f' · <code>{d["msg"]}</code></div>'
            )
            rows_html.append(
                f'<div class="suc-row">'
                f'<span style="color:var(--sap-error);font-weight:700;flex-shrink:0;margin-top:1px;">P1</span>'
                f'<div><span class="suc-ref">{disp}</span>{count_str}'
                f'{label_html}'
                f'</div></div>'
            )
        lbl = "Show P1 findings" + (" ⚠" if has_warn else "")
        return (
            f'<button class="detail-toggle" onclick="toggleDetail(\'{panel_id}\')" '
            f'id="btn-{panel_id}">{lbl}</button>'
            f'<div class="detail-panel" id="{panel_id}">{"".join(rows_html)}</div>'
        )

    def level_d_rows_html(obj_list: list) -> str:
        rows = []
        for i, o in enumerate(obj_list, 1):
            panel = level_d_p1_panel(o["name"], o["type"])
            rows.append(
                f'<tr data-rowidx="{i}">'
                f'<td class="rank">{i}</td>'
                f'<td class="mono">{o["name"]}</td>'
                f'<td>{o["type"]}</td>'
                f'<td class="mono">{o["package"]}</td>'
                f'<td class="num red">{o["p1"]}</td>'
                f'<td class="num orange">{o["p2"]}</td>'
                f'<td class="num blue">{o["p3"]}</td>'
                f'<td class="num bold">{fmt_score(o["score"])}</td>'
                f'<td>{panel}</td>'
                f'</tr>'
            )
        return "\n".join(rows)

    # Full search index of every referenced SAP object (all of them, not just the
    # rendered top-N) so the Tab-1 search box can locate items past the render cap.
    _suc_names = {r for r, _ in agg["ref_suc_impact"]}
    ref_search_index = json.dumps([
        {"n": r, "rank": i + 1, "score": s, "suc": (r in _suc_names)}
        for i, (r, s) in enumerate(agg["ref_impact"])
    ])

    # ── Package-filter data ────────────────────────────────────────────────
    # A per-package rollup that reproduces every headline KPI *additively*, so the
    # client-side "Filter by Package" box can recompute the tiles, level cards and
    # chart for any wildcard subset without re-parsing findings. Every counted
    # finding increments both its object's and its package's counters, so summing
    # matched packages == the server total (verified against KPI_SERVER on load).
    _usage_on = agg.get("usage_available", False)
    _pkg_raw  = agg.get("pkg_raw_findings", {})
    _pkg_suc  = agg.get("pkg_suc_findings", {})
    # Per-package object-level histogram (worst-finding level) + usage rollup.
    _pkg_lvl = defaultdict(lambda: {"lD": 0, "lC": 0, "lB": 0, "mt": 0, "au": 0, "asc": 0})
    for _o in agg["objects"]:
        _b = _pkg_lvl[_o["package"] or "UNKNOWN"]
        _lv = _o["level"]
        if _lv == "1":   _b["lD"] += 1
        elif _lv == "2": _b["lC"] += 1
        else:            _b["lB"] += 1
        if _usage_on:
            _freq = _o.get("exec_freq")
            if _freq is not None:            # object matched to usage data
                _b["mt"] += 1
                if _freq > 0:
                    _b["au"]  += 1
                    _b["asc"] += _o["score"]
    _rollup_by_name = {}
    for _p in agg["packages"]:
        _nm = _p["name"]
        _b  = _pkg_lvl.get(_nm, {"lD": 0, "lC": 0, "lB": 0, "mt": 0, "au": 0, "asc": 0})
        _entry = {
            "n": _nm,
            "p1": _p["p1"], "p2": _p["p2"], "p3": _p["p3"],
            "sc": _p["score"], "pot": _p["score"] - _p.get("pot_reduction", 0),
            "obj": _p["obj_count"], "rf": _pkg_raw.get(_nm, 0),
            "suc": _pkg_suc.get(_nm, 0),
            "lD": _b["lD"], "lC": _b["lC"], "lB": _b["lB"],
        }
        if _usage_on:
            _entry["mt"] = _b["mt"]; _entry["au"] = _b["au"]; _entry["asc"] = _b["asc"]
        _rollup_by_name[_nm] = _entry
    # Packages that appear only in non-focus findings carry raw findings but no
    # focus metrics — add them (zero focus metrics) so Σrf == total_findings.
    for _nm, _rf in _pkg_raw.items():
        if _nm not in _rollup_by_name:
            _e = {"n": _nm, "p1": 0, "p2": 0, "p3": 0, "sc": 0,
                  "pot": -agg.get("pkg_pot_reduction", {}).get(_nm, 0),
                  "obj": 0, "rf": _rf, "suc": _pkg_suc.get(_nm, 0), "lD": 0, "lC": 0, "lB": 0}
            if _usage_on:
                _e["mt"] = 0; _e["au"] = 0; _e["asc"] = 0
            _rollup_by_name[_nm] = _e
    pkg_rollup_json = json.dumps(list(_rollup_by_name.values()), separators=(",", ":"))

    # Fix-Once cross-reference: which packages each shared include touches, so the
    # filter can approximate Fix-Once savings for the subset (see known limitation:
    # this is an intersect, not a true per-subset re-run).
    incl_xref_json = json.dumps([
        {"pk": x.get("packages", []), "sv": x.get("savings", 0), "np": x.get("n_parents", 0)}
        for x in agg.get("incl_xref", {}).values()
    ], separators=(",", ":"))

    # Per-package × per-ref contributions so the filter can EXACTLY reduce the
    # referenced-SAP-object tables (By Impact, With Successor, All-Data ref list):
    # re-sum each ref's impact over matched packages, re-rank, re-render.
    ref_pkg_json = json.dumps({
        "pkgs":   agg.get("ref_pkg_names", []),
        "impact": agg.get("ref_impact_pkg", []),
        "suc":    agg.get("ref_suc_pkg", []),
    }, separators=(",", ":"))

    # Per-(transition, package) counts+scores so the filter can EXACTLY reduce the
    # obj-upgrade transition summary (tbl-obj-upgrade-summary): each summary row's
    # object count and combined score are re-summed over matched packages, and rows
    # that fall to zero are hidden. Keyed by the row's tab_key (matches data-upgkey).
    from collections import defaultdict as _dd
    _upg_summary_pkg = {}
    for _tk, _cur, _pl, _bs, _subobjs in _upgrade_transition_rows(level_upgrades):
        _acc = _dd(lambda: [0, 0])
        for _o in _subobjs:
            _pk = _o["package"] or "UNKNOWN"
            _acc[_pk][0] += 1
            _acc[_pk][1] += _o["score"]
        _upg_summary_pkg[_tk] = [[_pk, _c, _s] for _pk, (_c, _s) in _acc.items()]
    upg_summary_json = json.dumps(_upg_summary_pkg, separators=(",", ":"))

    # Fix-Once shared-includes table (tbl-incl-xref): each row is a shared include whose
    # parents span multiple packages. Reduction = show only includes touching a matched
    # package (row-filter by package membership; savings themselves are cross-package —
    # see the Fix-Once known limitation). Package lists are serialized in the SAME
    # savings-descending order the rows are rendered in, so INCL_ROW_PKGS[rowidx-1] aligns.
    _incl_sorted = sorted(agg.get("incl_xref", {}).values(),
                          key=lambda x: x["savings"], reverse=True)
    incl_row_pkgs_json = json.dumps(
        [x.get("packages", []) for x in _incl_sorted], separators=(",", ":"))

    # Headline server numbers for an on-load console.assert self-check that proves
    # the rollup is complete and additive (empty-filter recompute must match these).
    kpi_server_json = json.dumps({
        "total_score":         agg["total_score"],
        "potential_score":     agg["potential_score"],
        "potential_reduction": agg["potential_reduction"],
        "total_findings":      agg["total_findings"],
        "suc_findings":        agg["suc_findings"],
        "total_objs":          len(agg["objects"]),
        "pkg_count":           len(agg["packages"]),
        "p1": agg["total_p1"], "p2": agg["total_p2"], "p3": agg["total_p3"],
        "fix_once_savings":    agg.get("fix_once_savings", 0),
        "usage_on":            _usage_on,
        "usage_matched":       agg.get("usage_matched", 0),
        "usage_active":        agg.get("usage_active", 0),
        "active_score":        sum(o["score"] for o in agg["objects"]
                                   if o.get("exec_freq") and o["exec_freq"] > 0),
    }, separators=(",", ":"))

    generated_on = date.today().isoformat()

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>ATC Clean Core Assessment — {run_title}</title>
<style>
/* SAP Horizon Design System — core tokens */
:root {{
  --sap-font: "72", "72full", Arial, Helvetica, sans-serif;
  --sap-shell-bg:       #1d2d3e;
  --sap-shell-text:     #ffffff;
  --sap-page-bg:        #f5f6f7;
  --sap-card-bg:        #ffffff;
  --sap-border:         #d9d9d9;
  --sap-accent:         #0070f2;
  --sap-accent-dark:    #0064d9;
  --sap-error:          #bb0000;
  --sap-warning:        #e76500;
  --sap-info:           #0070f2;
  --sap-success:        #107e3e;
  --sap-link:           #0064d9;
  --sap-text:           #1d2d3e;
  --sap-text-secondary: #6a6d70;
  --sap-radius:         0.5rem;
  --sap-shadow:         0 2px 8px rgba(0,0,0,0.10);
}}

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

body {{
  font-family: var(--sap-font);
  font-size: 14px;
  background: var(--sap-page-bg);
  color: var(--sap-text);
  line-height: 1.5;
}}
.tab-page {{ display: block; }}

.run-bar {{
  background: #fff;
  border-bottom: 1px solid var(--sap-border);
  padding: 0.75rem 2rem;
}}
.run-bar h1 {{
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--sap-text);
}}
.object-set-banner {{
  background: #fdecea; color: #8a1c0a; border: 1px solid #f5c6cb;
  padding: 0.75rem 2rem; font-size: 0.85rem;
}}
.run-meta {{
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
  margin-top: 0.4rem;
}}
.run-meta-item {{
  font-size: 0.8125rem;
  color: var(--sap-text-secondary);
}}
.run-meta-item strong {{
  color: var(--sap-text);
  font-weight: 600;
}}

.page {{
  max-width: 1400px;
  margin: 0 auto;
  padding: 1.5rem 2rem;
}}

.section-title {{
  font-size: 1rem;
  font-weight: 700;
  color: var(--sap-text);
  margin-bottom: 1rem;
  padding-bottom: 0.4rem;
  border-bottom: 2px solid var(--sap-accent);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}}
.section-title .count-tag {{
  font-size: 0.75rem;
  font-weight: 600;
  background: var(--sap-accent);
  color: #fff;
  border-radius: 999px;
  padding: 0.1rem 0.5rem;
}}
.rowcount-ctl {{
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--sap-text-secondary);
  margin-left: auto;
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
}}
.section-title .rowcount-ctl + .rowcount-ctl {{ margin-left: 1rem; }}
.rowcount-select {{
  font-family: inherit;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--sap-text);
  background: #fff;
  border: 1px solid var(--sap-border);
  border-radius: 4px;
  padding: 0.1rem 0.3rem;
  cursor: pointer;
}}
.excel-btn {{
  font-family: inherit;
  font-size: 0.75rem;
  font-weight: 600;
  color: #fff;
  background: #217346;  /* Excel green */
  border: 1px solid #1a5c37;
  border-radius: 4px;
  padding: 0.15rem 0.55rem;
  margin-left: 0.5rem;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s;
}}
.excel-btn:hover {{ background: #1a5c37; }}
.excel-btn:active {{ background: #14472a; }}
.ref-search {{
  display: flex;
  gap: 0.5rem;
  align-items: center;
}}
.ref-search-input {{
  flex: 1;
  font-family: inherit;
  font-size: 0.9rem;
  color: var(--sap-text);
  background: #fff;
  border: 1px solid var(--sap-border);
  border-radius: 6px;
  padding: 0.5rem 0.75rem;
}}
.ref-search-input:focus {{
  outline: none;
  border-color: var(--sap-accent);
  box-shadow: 0 0 0 2px rgba(0,112,242,0.15);
}}
.ref-search-clear {{
  font-family: inherit;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--sap-text-secondary);
  background: #f5f6f7;
  border: 1px solid var(--sap-border);
  border-radius: 6px;
  padding: 0.5rem 0.9rem;
  cursor: pointer;
}}
.ref-search-clear:hover {{ background: #ebedee; }}
.ref-search-status {{
  font-size: 0.8rem;
  color: var(--sap-text-secondary);
  margin-top: 0.6rem;
  min-height: 1.1rem;
}}
.ref-search-status b {{ color: var(--sap-text); }}
tr.ref-search-hit td {{ background: #fff6d6 !important; }}
/* Package filter box — obvious "filter on" accent when active. */
#pkg-filter-card {{ border-left: 4px solid transparent; transition: border-color .15s, background .15s; }}
body.pkg-filter-active #pkg-filter-card {{ border-left-color: var(--sap-accent); background: #f2f8ff; }}
.pkg-filter-hint {{ font-size: 0.72rem; color: var(--sap-text-secondary); margin-top: 0.4rem; }}
/* Exact-match toggle + Exclude-packages multiselect (below the filter input) */
.pkg-filter-controls {{ display: flex; align-items: center; gap: 1rem; margin-top: 0.5rem; flex-wrap: wrap; }}
.pkg-ctl-check {{ font-size: 0.8rem; color: var(--sap-text); display: inline-flex; align-items: center; gap: 0.35rem; cursor: pointer; user-select: none; }}
.pkg-ctl-check input {{ cursor: pointer; }}
.pkg-excl-wrap {{ position: relative; display: inline-block; }}
.pkg-excl-btn {{ font-size: 0.8rem; padding: 0.3rem 0.6rem; border: 1px solid var(--sap-border); border-radius: 4px; background: #fff; color: var(--sap-text); cursor: pointer; }}
.pkg-excl-btn:hover {{ border-color: var(--sap-accent); }}
.pkg-excl-badge {{ display: inline-block; min-width: 1.1rem; padding: 0 0.3rem; margin: 0 0.1rem; border-radius: 999px; background: var(--sap-accent); color: #fff; font-size: 0.7rem; line-height: 1.1rem; text-align: center; }}
.pkg-excl-panel {{ position: absolute; z-index: 50; top: calc(100% + 4px); left: 0; width: 320px; max-width: 90vw; background: #fff; border: 1px solid var(--sap-border); border-radius: 6px; box-shadow: 0 6px 20px rgba(0,0,0,0.15); padding: 0.5rem; }}
.pkg-excl-search {{ width: 100%; box-sizing: border-box; padding: 0.35rem 0.5rem; font-size: 0.8rem; border: 1px solid var(--sap-border); border-radius: 4px; margin-bottom: 0.4rem; }}
.pkg-excl-list {{ max-height: 260px; overflow-y: auto; }}
.pkg-excl-item {{ display: flex; align-items: center; gap: 0.4rem; font-size: 0.8rem; padding: 0.15rem 0.25rem; cursor: pointer; border-radius: 3px; }}
.pkg-excl-item:hover {{ background: #f2f8ff; }}
.pkg-excl-item span {{ font-family: var(--mono, monospace); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.ref-search-status.pkg-nomatch b {{ color: var(--sap-error); }}
/* Global filter indicator banner — shown on every tab so a reduced subset is unmistakable. */
.pkg-filter-banner {{
  display: flex; align-items: center; gap: 0.6rem;
  margin: 0 0 1rem 0; padding: 0.6rem 1rem;
  background: #eaf3ff; border: 1px solid var(--sap-accent);
  border-left: 4px solid var(--sap-accent); border-radius: 6px;
  font-size: 0.85rem; color: var(--sap-text);
}}
.pkg-filter-banner.pkg-nomatch {{ background: #fdeeee; border-color: var(--sap-error); border-left-color: var(--sap-error); }}
.pkg-filter-banner .pfb-icon {{ font-size: 1rem; color: var(--sap-accent); }}
.pkg-filter-banner.pkg-nomatch .pfb-icon {{ color: var(--sap-error); }}
.pkg-filter-banner .pfb-text {{ flex: 1; }}
.pkg-filter-banner .pfb-text b {{ color: var(--sap-text); }}
.pkg-filter-banner .pfb-clear {{
  border: 1px solid var(--sap-accent); background: #fff; color: var(--sap-accent);
  border-radius: 4px; padding: 0.25rem 0.7rem; font-size: 0.78rem; cursor: pointer; white-space: nowrap;
}}
.pkg-filter-banner .pfb-clear:hover {{ background: var(--sap-accent); color: #fff; }}

.card {{
  background: var(--sap-card-bg);
  border: 1px solid var(--sap-border);
  border-radius: var(--sap-radius);
  box-shadow: var(--sap-shadow);
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
}}

.kpi-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
}}
.kpi-card {{
  background: var(--sap-card-bg);
  border: 1px solid var(--sap-border);
  border-radius: var(--sap-radius);
  box-shadow: var(--sap-shadow);
  padding: 1.25rem 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}}
.kpi-card.accent {{ border-top: 4px solid var(--sap-accent); }}
.kpi-card.success {{ border-top: 4px solid var(--sap-success); }}
.kpi-card.warning {{ border-top: 4px solid var(--sap-warning); }}
.kpi-label {{
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--sap-text-secondary);
}}
.kpi-value {{
  font-size: 2rem;
  font-weight: 700;
  color: var(--sap-text);
  line-height: 1.1;
}}
.kpi-sub {{
  font-size: 0.8125rem;
  color: var(--sap-text-secondary);
}}
.kpi-sub em {{ font-style: normal; color: var(--sap-success); font-weight: 600; }}
.kpi-info {{
  display: inline-block;
  margin-left: 0.35rem;
  font-size: 0.75rem;
  color: var(--sap-text-secondary);
  cursor: help;
  vertical-align: middle;
}}

.level-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
}}
.level-card {{
  background: var(--sap-card-bg);
  border: 1px solid var(--sap-border);
  border-radius: var(--sap-radius);
  box-shadow: var(--sap-shadow);
  padding: 1rem 1.25rem;
}}
.info-card {{ border-top: 4px solid #5a5a5a !important; }}
.level-label {{ font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 0.4rem; }}
.level-count {{ font-size: 1.75rem; font-weight: 700; color: var(--sap-text); }}
.level-pct {{ font-size: 0.8125rem; color: var(--sap-text-secondary); }}
.level-note {{ font-size: 0.75rem; color: var(--sap-text-secondary); margin-top: 0.4rem; font-style: italic; }}

.notice {{
  background: #fff8e5;
  border: 1px solid #f0c050;
  border-radius: var(--sap-radius);
  padding: 0.75rem 1rem;
  font-size: 0.8125rem;
  color: #5a4000;
  margin-bottom: 1.25rem;
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
}}
.notice-icon {{ font-size: 1rem; flex-shrink: 0; margin-top: 1px; }}

.table-wrap {{ overflow-x: auto; }}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8125rem;
}}
thead tr {{
  background: #f0f4ff;
  border-bottom: 2px solid var(--sap-accent);
}}
th {{
  padding: 0.55rem 0.75rem;
  text-align: left;
  font-weight: 700;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--sap-text-secondary);
  white-space: nowrap;
}}
td {{
  padding: 0.5rem 0.75rem;
  border-bottom: 1px solid #ececec;
  vertical-align: middle;
}}
tr:last-child td {{ border-bottom: none; }}
tr:hover td {{ background: #f8f9ff; }}
.clickable-row {{ cursor: pointer; }}
.clickable-row:hover td {{ background: #e8f0ff; }}
.rank {{ color: var(--sap-text-secondary); font-size: 0.75rem; font-weight: 600; width: 2rem; }}
.mono {{ font-family: "Courier New", monospace; font-size: 0.8rem; word-break: break-word; }}
.bold {{ font-weight: 700; }}
.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.red {{ color: var(--sap-error); font-weight: 700; }}
.orange {{ color: var(--sap-warning); font-weight: 700; }}
.blue {{ color: var(--sap-info); font-weight: 600; }}

.badge {{
  display: inline-block;
  color: #fff;
  font-size: 0.7rem;
  font-weight: 700;
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
  white-space: nowrap;
}}
.usage-badge {{
  display: inline-block;
  font-size: 0.7rem;
  font-weight: 600;
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
  white-space: nowrap;
}}
.usage-dot {{
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 0.35rem;
  vertical-align: middle;
}}
.usage-dot .sr-only {{
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  border: 0;
}}
.usage-dot.usage-unknown {{
  background: transparent !important;
  border: 2px solid #6a6d70;
  width: 8px;
  height: 8px;
  box-sizing: border-box;
}}
.usage-dot.usage-nt {{
  background: transparent !important;
  border: none;
  border-radius: 0;
  width: 8px;
  height: 8px;
  position: relative;
}}
.usage-dot.usage-nt::after {{
  content: "–";
  position: absolute;
  top: -3px;
  left: 0;
  font-size: 10px;
  color: #bbb;
  line-height: 1;
}}
.usage-legend {{
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.5rem 1rem;
  margin: 0.75rem 0;
  background: var(--sap-card-bg);
  border: 1px solid var(--sap-border);
  border-radius: var(--sap-radius);
  font-size: 0.75rem;
  color: var(--sap-text-secondary);
}}
.usage-legend-title {{
  font-weight: 600;
  color: var(--sap-text);
}}
.usage-legend-item {{
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
}}

.mini-bar {{
  height: 8px;
  background: #e8edf5;
  border-radius: 4px;
  min-width: 60px;
  max-width: 160px;
}}
.mini-bar-fill {{
  height: 8px;
  background: var(--sap-accent);
  border-radius: 4px;
}}

.refs {{ font-size: 0.75rem; }}
.ref-chip {{
  display: inline-block;
  background: #f0f4ff;
  border: 1px solid #c8d8f8;
  border-radius: 4px;
  padding: 0.1rem 0.4rem;
  margin: 1px;
  font-family: "Courier New", monospace;
  font-size: 0.75rem;
  white-space: nowrap;
}}
.ref-chip em {{ color: var(--sap-text-secondary); }}
.ref-more {{
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--sap-text-secondary);
  background: #eef0f2;
  border: 1px dashed var(--sap-border);
  border-radius: 4px;
  padding: 0.1rem 0.4rem;
  margin: 1px;
  white-space: nowrap;
}}

.chart-container {{
  position: relative;
  height: 300px;
  margin: 0.5rem 0;
}}

.potential-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}}
.potential-item {{
  background: #f5fbf5;
  border: 1px solid #b0e0b0;
  border-radius: var(--sap-radius);
  padding: 1rem 1.25rem;
}}
.potential-label {{ font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: var(--sap-success); margin-bottom: 0.25rem; }}
.potential-value {{ font-size: 1.5rem; font-weight: 700; color: var(--sap-success); }}
.potential-sub {{ font-size: 0.8125rem; color: var(--sap-text-secondary); margin-top: 0.2rem; }}

.footer {{
  border-top: 1px solid var(--sap-border);
  margin-top: 2rem;
  padding: 1rem 2rem;
  font-size: 0.75rem;
  color: var(--sap-text-secondary);
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
  justify-content: space-between;
}}

.detail-toggle {{
  cursor: pointer;
  color: var(--sap-accent);
  font-size: 0.75rem;
  font-weight: 600;
  border: none;
  background: none;
  padding: 0;
  font-family: var(--sap-font);
  text-decoration: underline;
  white-space: nowrap;
}}
.detail-toggle:hover {{ color: var(--sap-accent-dark); }}
.detail-panel {{
  display: none;
  background: #f8f9ff;
  border: 1px solid #d0daf5;
  border-radius: 4px;
  padding: 0.6rem 0.75rem;
  margin-top: 0.4rem;
  font-size: 0.8rem;
}}
.detail-panel.open {{ display: block; }}
.incl-detail-panel {{
  display: none;
  background: #f0f8ff;
  border: 1px solid #b0cce8;
  border-radius: 6px;
  padding: 0.75rem 1rem;
  margin: 0.25rem 0 0.5rem 0;
}}
.incl-detail-panel table {{
  width: 100%;
  font-size: 0.8rem;
  border-collapse: collapse;
}}
.incl-detail-panel th {{
  text-align: left;
  font-weight: 700;
  padding: 0.25rem 0.5rem;
  border-bottom: 1px solid #d0daf5;
  font-size: 0.75rem;
  color: var(--sap-text-secondary);
}}
.incl-detail-panel td {{
  padding: 0.2rem 0.5rem;
  border-bottom: 1px solid #edf0f5;
}}
.suc-row {{
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  padding: 0.25rem 0;
  border-bottom: 1px solid #e5eaf5;
}}
.suc-row:last-child {{ border-bottom: none; }}
.suc-arrow {{
  color: var(--sap-success);
  font-weight: 700;
  flex-shrink: 0;
  margin-top: 1px;
}}
.suc-ref {{
  font-family: monospace;
  font-size: 0.8rem;
  flex-shrink: 0;
}}
.suc-meta {{
  font-size: 0.75rem;
  color: var(--sap-text-secondary);
  flex: 1;
}}
.write-warn {{
  display: inline-block;
  background: #fff3cd;
  border: 1px solid #f0c040;
  border-radius: 3px;
  padding: 0.1rem 0.4rem;
  font-size: 0.7rem;
  font-weight: 700;
  color: #7a5000;
  margin-left: 0.4rem;
}}

.level-transition {{
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  white-space: nowrap;
}}
.level-arrow {{
  font-size: 0.9rem;
  color: var(--sap-success);
  font-weight: 700;
}}
.transition-group {{
  margin-bottom: 1.25rem;
}}
.transition-group-header {{
  font-size: 0.8rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--sap-text-secondary);
  padding: 0.4rem 0.75rem;
  background: #f7f7f7;
  border-radius: 4px;
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.6rem;
}}
.upgrade-count-badge {{
  background: var(--sap-success);
  color: #fff;
  font-size: 0.7rem;
  font-weight: 700;
  border-radius: 999px;
  padding: 0.1rem 0.45rem;
}}

.cleanup-bar-wrap {{
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-width: 160px;
}}
.cleanup-bar-bg {{
  flex: 1;
  height: 10px;
  background: #e8edf5;
  border-radius: 5px;
  overflow: hidden;
  min-width: 80px;
}}
.cleanup-bar-fill {{
  height: 10px;
  border-radius: 5px;
  transition: width 0.3s;
}}
.cleanup-pct {{
  font-size: 0.8125rem;
  font-weight: 700;
  min-width: 3rem;
  text-align: right;
}}
.cleanup-pct.high   {{ color: var(--sap-success); }}
.cleanup-pct.medium {{ color: var(--sap-warning); }}
.cleanup-pct.low    {{ color: var(--sap-text-secondary); }}
.size-tag {{
  display: inline-block;
  font-size: 0.7rem;
  font-weight: 600;
  padding: 0.1rem 0.4rem;
  border-radius: 999px;
  background: #f0f0f0;
  color: #555;
  white-space: nowrap;
}}

.subtab-bar {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1.25rem;
  padding-bottom: 0.25rem;
}}
.subtab-label {{
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--sap-text-secondary);
  margin-bottom: 0.5rem;
}}
.subtab-btn {{
  background: #fff;
  border: 1px solid var(--sap-border);
  border-radius: 8px;
  padding: 0.5rem 0.85rem;
  font-family: var(--sap-font);
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--sap-text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.35rem;
  white-space: nowrap;
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
  transition: all 0.12s ease;
}}
.subtab-btn:hover {{
  background: #f0faf0;
  border-color: var(--sap-success);
}}
.subtab-btn.active {{
  background: var(--sap-success);
  border-color: var(--sap-success);
  color: #fff;
  box-shadow: 0 2px 6px rgba(16,126,62,0.35);
}}
.subtab-btn .subtab-arrow {{ opacity: 0.7; font-weight: 700; }}
.subtab-btn.active .upgrade-count-badge {{
  background: rgba(255,255,255,0.25);
  color: #fff;
}}
.subtab-btn.active .badge {{
  box-shadow: 0 0 0 1.5px rgba(255,255,255,0.6);
}}

.back-btn {{
  cursor: pointer;
  background: none;
  border: 1px solid var(--sap-accent);
  color: var(--sap-accent);
  font-family: var(--sap-font);
  font-size: 0.8125rem;
  font-weight: 600;
  padding: 0.35rem 0.9rem;
  border-radius: var(--sap-radius);
}}
.back-btn:hover {{ background: #f0f4ff; }}

@media (max-width: 700px) {{
  .page {{ padding: 1rem; }}
}}

/* ── Native tab bar (no external dependencies) ── */
.shell-bar {{
  background: var(--sap-shell-bg);
  color: var(--sap-shell-text);
  padding: 0.6rem 2rem;
  display: flex;
  align-items: center;
  gap: 1rem;
}}
.shell-bar-title {{
  font-size: 0.9rem;
  font-weight: 600;
  letter-spacing: 0.02em;
  opacity: 0.95;
}}
.shell-bar-sep {{
  opacity: 0.4;
}}
.shell-bar-sub {{
  font-size: 0.8rem;
  opacity: 0.75;
}}
.main-tab-bar {{
  background: #fff;
  border-bottom: 1px solid var(--sap-border);
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
}}
.main-tab-btn {{
  background: #fff;
  border: 1px solid var(--sap-border);
  border-radius: 8px;
  padding: 0.5rem 1.1rem;
  font-family: var(--sap-font);
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--sap-text-secondary);
  cursor: pointer;
  white-space: nowrap;
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
  transition: all 0.12s ease;
}}
.main-tab-btn:hover {{
  color: var(--sap-accent);
  background: #f0f4ff;
  border-color: var(--sap-accent);
}}
.main-tab-btn.active {{
  color: #fff;
  background: var(--sap-accent);
  border-color: var(--sap-accent);
  box-shadow: 0 2px 6px rgba(0,112,242,0.35);
}}
.tab-count {{
  display: inline-block;
  background: #e8edf5;
  color: var(--sap-text-secondary);
  font-size: 0.7rem;
  font-weight: 700;
  border-radius: 999px;
  padding: 0.05rem 0.45rem;
  margin-left: 0.3rem;
  vertical-align: middle;
}}
.main-tab-btn.active .tab-count {{
  background: rgba(255,255,255,0.25);
  color: #fff;
}}
</style>
<!-- Chart.js CDN — replace with local bundle for fully offline use -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<!-- SheetJS CDN — used by the "Save to Excel" buttons to write real .xlsx files -->
<script src="https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js"></script>
</head>
<body>

<div class="shell-bar">
  <span class="shell-bar-title">SAP</span>
  <span class="shell-bar-sep">|</span>
  <span class="shell-bar-sub">Clean Core Assessment · ATC Findings Dashboard</span>
</div>

<nav class="main-tab-bar" id="main-tabs">
  <button class="main-tab-btn active" data-tab="dashboard" onclick="goToTab('dashboard')">Dashboard</button>
  <button class="main-tab-btn" data-tab="pkg-upgrades" onclick="goToTab('pkg-upgrades')">Pkg Upgrades <span class="tab-count" id="tabcount-pkg-upgrades">{len(pkg_level_upgrades)}</span></button>
  <button class="main-tab-btn" data-tab="obj-upgrades" onclick="goToTab('obj-upgrades')">Obj Upgrades <span class="tab-count" id="tabcount-obj-upgrades">{len(level_upgrades)}</span></button>
  <button class="main-tab-btn" data-tab="level-d" onclick="goToTab('level-d')">Level D <span class="tab-count" id="tabcount-level-d">{len(level_d_objs):,}</span></button>
  <button class="main-tab-btn" data-tab="alldata" onclick="goToTab('alldata')">All Data</button>
  <button class="main-tab-btn" data-tab="info" onclick="goToTab('info')">Methodology &amp; Help</button>
</nav>

<!-- Run info bar -->
<div class="run-bar">
  <h1>{run_title}</h1>
  <div class="run-meta">
    <span class="run-meta-item"><strong>System:</strong> {system}</span>
    <span class="run-meta-item"><strong>Run date:</strong> {run_date}</span>
    <span class="run-meta-item"><strong>Check variant:</strong> {check_var}</span>
    <span class="run-meta-item"><strong>Run series:</strong> {run_series}</span>
    <span class="run-meta-item"><strong>In-scope findings:</strong> <span id="runbar-findings">{total_findings:,}</span></span>
    <span class="run-meta-item" title="Whole-export figure — out-of-scope findings are not part of any package, so this is not affected by the package filter."><strong>Excluded (out-of-scope checks):</strong> {excluded:,}</span>
    <span class="run-meta-item" title="Non-logic-bearing object types (VIEW, SSFO, SFPF, FUGS, DOMA, WAPA, …) are excluded from all KPIs per Object Type Harmonization. Score shown is what they would contribute if counted."><strong>Non-focus objects (excluded from KPIs):</strong> {non_focus_label} · score {fmt_score(non_focus_score)} not counted</span>
  </div>
</div>

{object_set_banner}
<!-- Global filter indicator: lives outside the page-* divs so it shows on EVERY tab
     (Dashboard, Pkg Upgrades, Obj Upgrades, All Data) whenever a package filter is active. -->
<div id="pkgFilterBanner" class="pkg-filter-banner" style="display:none;" role="status" aria-live="polite">
  <span class="pfb-icon">⧩</span>
  <span class="pfb-text" id="pkgFilterBannerText"></span>
  <button class="pfb-clear" onclick="clearPkgFilter()">Clear filter</button>
</div>

<!-- ── DASHBOARD PAGE ─────────────────────────────────────────────────── -->
<div id="page-dashboard" class="tab-page">
<main class="page">

  <!-- Notice -->
  <div class="notice">
    <span class="notice-icon">⚠</span>
    <span>
      This analysis covers only custom code objects with at least one in-scope ATC finding
      <strong>and</strong> of a <strong>logic-bearing ("focus") object type</strong>
      ({", ".join(sorted(FOCUS_OBJECT_TYPES))}).
      Objects without findings are <strong>not included</strong> — they cannot be classified as
      "Level A" based on this export alone.
      Non-logic-bearing types (VIEW, SSFO, SFPF, FUGS, DOMA, WAPA, …) are tracked but
      <strong>excluded from all KPIs</strong> — see the run bar above for their count.
      Aligns with the SAP RISE Dashboard Object Type Harmonization (September 2026).
      In-scope checks: <em>Usage of APIs</em>, <em>Critical Statements</em>,
      <em>Allowed Enhancement Technologies</em>.
    </span>
  </div>

  <!-- ── Section 1: KPI Summary ──────────────────────────────────────────── -->
  <div class="section-title">Technical Debt KPIs</div>

  <!-- Global package filter: wildcards (Z*S4*, *FI*), comma-separated. Filters
       every table/chart/upgrade view and recomputes the tiles below live. -->
  <div class="card" id="pkg-filter-card">
    <div class="ref-search-wrap">
      <input type="text" id="pkgFilter" class="ref-search-input"
             placeholder="Filter by package — wildcards ok (e.g. Z*S4*, *FI*, comma-separated)…"
             oninput="applyPkgFilter(this.value)" autocomplete="off"/>
      <button class="ref-search-clear" onclick="clearPkgFilter()">Clear</button>
    </div>
    <div class="pkg-filter-controls">
      <label class="pkg-ctl-check" title="When on, each term must equal a package name exactly — e.g. ZSCM matches only ZSCM, not ZSCM_CONF.">
        <input type="checkbox" id="pkgExact" onchange="_onExactToggle()"/> Exact match
      </label>
      <span id="pkgExclWrap" class="pkg-excl-wrap">
        <button type="button" class="pkg-excl-btn" onclick="_toggleExcludePanel(event)">
          Exclude packages <span id="pkgExclBadge" class="pkg-excl-badge" style="display:none;"></span> ▾
        </button>
        <div id="pkgExclPanel" class="pkg-excl-panel" style="display:none;">
          <input type="text" id="pkgExclSearch" class="pkg-excl-search" placeholder="Search packages…"
                 oninput="_filterExcludeList(this.value)" autocomplete="off"/>
          <div id="pkgExclList" class="pkg-excl-list"></div>
        </div>
      </span>
    </div>
    <div id="pkgFilterStatus" class="ref-search-status"></div>
    <div class="pkg-filter-hint">Filters every package/object table, the chart, both Upgrade tabs, and recomputes the KPI tiles &amp; level cards for the matching subset. Tick <em>Exact match</em> for whole-name matches, or use <em>Exclude packages</em> to drop specific packages.</div>
  </div>

  <div class="kpi-grid">
    <div class="kpi-card accent">
      <div class="kpi-label">Total Technical Debt Score</div>
      <div class="kpi-value" id="kpi-total-score">{fmt_score(total_score)}</div>
      <div class="kpi-sub"><span id="kpi-ts-p1">{fmt_score(agg["total_p1"])}</span> × 10 + <span id="kpi-ts-p2">{fmt_score(agg["total_p2"])}</span> × 5 + <span id="kpi-ts-p3">{fmt_score(agg["total_p3"])}</span> × 1</div>
    </div>
    <div class="kpi-card success">
      <div class="kpi-label">Potential Score
        <span class="kpi-info" title="One possible scenario: if all findings with a known successor were migrated. This is not a target or commitment — successor coverage must be verified per use case (not all fields/functionality may be available in the successor). See Methodology → Section 7 for details.">ⓘ</span>
      </div>
      <div class="kpi-value" id="kpi-pot-score">{fmt_score(potential_score)}</div>
      <div class="kpi-sub"><em>−<span id="kpi-reduction">{fmt_score(reduction)}</span> pts (<span id="kpi-reduction-pct">{reduction_pct}</span>%)</em> if <span id="kpi-suc-count">{suc_count:,}</span> successor findings resolved
        <br/><span style="font-size:0.7rem; color:var(--sap-text-secondary);">Indicative only — verify successor scope</span>
      </div>
    </div>
    <div class="kpi-card warning">
      <div class="kpi-label">Objects with Findings</div>
      <div class="kpi-value" id="kpi-total-objs">{total_objs:,}</div>
      <div class="kpi-sub">Across <span id="kpi-pkg-count">{len(agg["packages"]):,}</span> packages · <span id="kpi-total-findings">{total_findings:,}</span> total findings</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Priority Breakdown</div>
      <div class="kpi-value" style="font-size:1.2rem; display:flex; gap:1rem; align-items:baseline;">
        <span style="color:var(--sap-error)"><span id="kpi-pb-p1">{agg["total_p1"]:,}</span><small style="font-size:0.65rem;font-weight:400"> P1</small></span>
        <span style="color:var(--sap-warning)"><span id="kpi-pb-p2">{agg["total_p2"]:,}</span><small style="font-size:0.65rem;font-weight:400"> P2</small></span>
        <span style="color:var(--sap-info)"><span id="kpi-pb-p3">{agg["total_p3"]:,}</span><small style="font-size:0.65rem;font-weight:400"> P3</small></span>
      </div>
      <div class="kpi-sub">Error · Warning · Info</div>
    </div>
    <div class="kpi-card" style="border-top: 4px solid #107e3e;">
      <div class="kpi-label">Fix-Once Leverage
        <span class="kpi-info" title="Score inflation caused by shared includes (same code reported N times for N parent objects). Fixing the include once removes debt from all parents simultaneously. See Include Cross-Reference in All Data tab.">ⓘ</span>
      </div>
      <div class="kpi-value" style="color:#107e3e;" id="kpi-fixonce">{fmt_score(agg.get("fix_once_savings", 0))}</div>
      <div class="kpi-sub"><span id="kpi-incl">{len(agg.get("incl_xref", dict())):,}</span> shared includes across <span id="kpi-parents">{sum(x["n_parents"] for x in agg.get("incl_xref", dict()).values()):,}</span> parents
        <br/><span style="font-size:0.7rem; color:var(--sap-text-secondary);">Adjusted score: <span id="kpi-adjusted">{fmt_score(agg.get("adjusted_score", total_score))}</span></span>
      </div>
    </div>
    {_usage_kpi_card(agg)}
  </div>
  {_usage_legend(agg)}

  <!-- ── Section 2: Clean Core Level Distribution ─────────────────────────── -->
  <div class="section-title">Clean Core Level Distribution
    <span class="count-tag">per object, worst-finding logic</span>
  </div>

  <div class="level-grid">
    {level_cards()}
  </div>

  <!-- ── Section 3: Technical Debt by Package (chart) ──────────────────── -->
  <div class="section-title">Technical Debt Score by Package
    <span class="rowcount-ctl">Show
      <select class="rowcount-select" id="pkgChartCount"
              onchange="applyChartCount(this.value)">
        {chart_count_options}
      </select>
      of <span id="pkgchart-total">{len(agg["packages"]):,}</span> available
    </span>
  </div>

  <div class="card">
    <div class="chart-container">
      <canvas id="pkgChart"></canvas>
    </div>
  </div>

  <!-- ── Section 4: Package detail table ───────────────────────────────── -->
  <div class="section-title">Package Detail — Score, Level &amp; Top Referenced SAP Objects
    {rowcount_control("tbl-pkg", len(agg["packages"]))}
    <span class="rowcount-ctl">Refs/pkg
      <select class="rowcount-select" data-table="tbl-pkg"
              onchange="applyRefCount(this.value, this.dataset.table)">
        {refpkg_options}
      </select>
    </span>
  </div>

  <div class="card">
    <div class="table-wrap">
      <table id="tbl-pkg" data-refcount="5">
        <thead>
          <tr>
            <th>#</th>
            <th>Package</th>
            <th class="num">Objects</th>
            <th class="num" style="color:var(--sap-error)">P1 ×10</th>
            <th class="num" style="color:var(--sap-warning)">P2 ×5</th>
            <th class="num" style="color:var(--sap-info)">P3 ×1</th>
            <th class="num">Score</th>
            <th>Level</th>
            <th>Top Referenced SAP Objects (score within pkg)</th>
          </tr>
        </thead>
        <tbody>
          {pkg_rows(top_pkgs)}
        </tbody>
      </table>
    </div>
  </div>

  <!-- ── Section 5: Top objects by score ───────────────────────────────── -->
  <div class="section-title">Top Custom Code Objects by Technical Debt Score
    {rowcount_control("tbl-obj-score", len(agg["objects"]))}
  </div>

  <div class="card">
    <div class="table-wrap">
      <table id="tbl-obj-score">
        <thead>
          <tr>
            <th>#</th>
            <th>Object</th>
            <th>Type</th>
            <th>Package</th>
            <th class="num" style="color:var(--sap-error)">P1</th>
            <th class="num" style="color:var(--sap-warning)">P2</th>
            <th class="num" style="color:var(--sap-info)">P3</th>
            <th class="num">Score</th>
            <th>Level</th>
          </tr>
        </thead>
        <tbody>
          {obj_rows(top_objs_score, "score")}
        </tbody>
      </table>
    </div>
  </div>

  <!-- ── Section 6: Top objects by Level D (P1) ────────────────────────── -->
  <div class="section-title">Top Custom Code Objects by Level D Findings (P1 Errors)
    {rowcount_control("tbl-obj-d", sum(1 for o in agg["objects"] if o["p1"] > 0))}
  </div>

  <div class="card">
    <div class="table-wrap">
      <table id="tbl-obj-d">
        <thead>
          <tr>
            <th>#</th>
            <th>Object</th>
            <th>Type</th>
            <th>Package</th>
            <th class="num" style="color:var(--sap-error)">P1</th>
            <th class="num" style="color:var(--sap-warning)">P2</th>
            <th class="num" style="color:var(--sap-info)">P3</th>
            <th class="num">Score</th>
            <th>Level</th>
          </tr>
        </thead>
        <tbody>
          {obj_rows([o for o in top_objs_d if o["p1"] > 0], "p1")}
        </tbody>
      </table>
    </div>
  </div>

  <!-- ── Section 7: Top referenced SAP objects ─────────────────────────── -->
  <div class="section-title">Search Referenced SAP Objects</div>
  <div class="card">
    <div class="ref-search-wrap">
      <input type="text" id="refSearch" class="ref-search-input"
             placeholder="Search referenced SAP object (e.g. BAPI_PO_GETDETAIL)…"
             oninput="applyRefSearch(this.value)" autocomplete="off"/>
      <button class="ref-search-clear" onclick="clearRefSearch()">Clear</button>
    </div>
    <div id="refSearchStatus" class="ref-search-status"></div>
  </div>

  <div class="section-title">Top Referenced SAP Objects by Impact
    {rowcount_control("tbl-ref", len(agg["ref_impact"]))}
  </div>

  <div class="card">
    <div class="notice" style="margin-bottom:0.75rem;">
      <span class="notice-icon">ℹ</span>
      <span>Impact score = sum of weighted findings across all custom objects referencing this SAP object.
      "Custom objects" = number of distinct custom code objects that reference it.</span>
    </div>
    <div class="table-wrap">
      <table id="tbl-ref">
        <thead>
          <tr>
            <th>#</th>
            <th>Referenced SAP Object</th>
            <th class="num">Custom Objects</th>
            <th class="num">Impact Score</th>
            <th>Relative Impact</th>
          </tr>
        </thead>
        <tbody>
          {ref_rows(top_refs)}
        </tbody>
      </table>
    </div>
  </div>

  <!-- ── Section 7b: Top referenced SAP objects with successor ─────────── -->
  <div class="section-title">Top Referenced SAP Objects with Successor
    {rowcount_control("tbl-ref-suc", len(agg["ref_suc_impact"]))}
  </div>

  <div class="card">
    <div class="notice" style="background:#f0faf0; border-color:#a0d8a0; margin-bottom:0.75rem;">
      <span class="notice-icon" style="color:var(--sap-success);">✓</span>
      <span>
        These SAP objects are referenced by findings with a <code>_SUC</code> message code —
        meaning ATC has identified a potential successor. Use this list to prioritise:
        <em>where should we verify whether the successor is legitimately applicable in our scenarios?</em>
        A high score means migrating this one SAP object could eliminate the most technical debt.
        The <strong>spread</strong> column shows how many custom objects and packages are affected:
        fewer objects concentrated in fewer packages means the migration effort is easier to scope
        and coordinate. Colour coding:
        <strong style="color:var(--sap-success);">green</strong> = highly concentrated (≤5 objects, 1 package),
        <strong style="color:var(--sap-warning);">amber</strong> = moderate (≤10 objects, ≤2 packages),
        <span style="color:var(--sap-text-secondary);">grey</span> = spread across many objects/packages.
      </span>
    </div>
    <div class="table-wrap">
      <table id="tbl-ref-suc">
        <thead>
          <tr>
            <th>#</th>
            <th>Referenced SAP Object</th>
            <th class="num">Findings (_SUC)</th>
            <th class="num">Successor Impact Score</th>
            <th class="num">Spread (objects / packages)</th>
            <th>Relative successor impact</th>
          </tr>
        </thead>
        <tbody>
          {ref_suc_rows(top_refs_suc)}
        </tbody>
      </table>
    </div>
  </div>

  <!-- ── Section 8: Cleanup Potential ─────────────────────────────────── -->
  <div class="section-title">Cleanup Potential — Where Successor Migration Has Real Impact</div>

  <!-- ── Section 8a: Potential Score detail ────────────────────────────── -->
  <div class="section-title" style="font-size:0.9rem; margin-top:0.25rem;">
    Potential Score — Successor-Available Findings
  </div>

  <div class="card">
    <div class="notice" style="margin-bottom:1rem; background:#fff8e1; border-color:#f0c040;">
      <span class="notice-icon">⚠</span>
      <span>
        <strong>The Potential Score is one indicative scenario — not a target or forecast.</strong>
        It answers: <em>"What would the score be if every finding with a known successor were migrated?"</em>
        In practice, successor migration is just one of several options for reducing technical debt,
        and it may not always be the right starting point.
        <strong>Always verify successor scope before planning any migration:</strong> not all
        fields and functionality may be available in the successor object. In particular,
        CDS-based successors typically cover read access only — write scenarios require separate
        validation. See the
        <a href="https://sap.github.io/abap-atc-cr-cv-s4hc" target="_blank">Cloudification Repository</a>
        for successor details per object.
      </span>
    </div>
    <div class="notice" style="margin-bottom:1rem;">
      <span class="notice-icon">ℹ</span>
      <span>
        Findings with a <code>_SUC</code> message code indicate the referenced SAP object
        has a known successor. Successor classification is looked up in the bundled
        <a href="https://sap.github.io/abap-atc-cr-cv-s4hc" target="_blank">Cloudification Repository (CR)</a>
        data: <strong>Released</strong> successor → 0 pts; <strong>Classic API</strong>
        successor → 1 pt. Where no CR entry is found, Classic API is assumed (conservative).
      </span>
    </div>
    <div class="potential-grid">
      <div class="potential-item">
        <div class="potential-label">Findings with Successor</div>
        <div class="potential-value" id="pot-suc-count">{suc_count:,}</div>
        <div class="potential-sub">of <span id="pot-suc-of">{total_findings:,}</span> in-scope findings (<span id="pot-suc-pct">{pct(suc_count, total_findings)}</span>%)</div>
      </div>
      <div class="potential-item">
        <div class="potential-label">Score Reduction Possible</div>
        <div class="potential-value" id="pot-reduction">−{fmt_score(reduction)}</div>
        <div class="potential-sub"><span id="pot-reduction-pct">{reduction_pct}</span>% of current total score</div>
      </div>
      <div class="potential-item">
        <div class="potential-label">Potential Score</div>
        <div class="potential-value" id="pot-score">{fmt_score(potential_score)}</div>
        <div class="potential-sub">after full successor migration</div>
      </div>
    </div>
  </div>

  <!-- ── Section 8b: Package Level Upgrade Candidates ────────────────── -->
  {pkg_level_upgrade_html(pkg_level_upgrades)}

  <!-- ── Section 8c: Level Upgrade Candidates — Objects (summary) ─────── -->
  <div class="section-title" style="border-bottom-color: var(--sap-success); font-size:0.9rem; margin-top:0.25rem;">
    Level Upgrade Candidates — Objects
    <span class="count-tag" id="upg-obj-count-dash" style="background:var(--sap-success);">{len(level_upgrades)} objects</span>
    {upgrade_count_control("tbl-obj-upgrade-summary", _obj_upgrade_transition_count, "applyUpgradeRowCount")}
  </div>

  <div class="card">
    <div class="notice" style="margin-bottom:1rem; background:#f0faf0; border-color:#a0d8a0;">
      <span class="notice-icon" style="color:var(--sap-success);">✓</span>
      <span>
        Objects that can potentially improve their Clean Core Level by migrating
        successor-available findings. Click a transition row to open the full detail.
      </span>
    </div>
    {upgrade_summary_html(level_upgrades)}
  </div>

  <!-- ── Section 8d: Score reduction tables ───────────────────────────── -->
  <div class="card">
    <div class="notice" style="margin-bottom:1rem;">
      <span class="notice-icon">ℹ</span>
      <span>
        A high reduction % is only meaningful if the object or package also has significant
        technical debt to begin with. Size tags (XL / L / M / S) indicate the current score
        tier so you can spot high-impact targets vs. small wins.
        Color coding: <strong style="color:#107e3e">≥ 40% reduction</strong> (green),
        <strong style="color:#e76500">15–39%</strong> (amber),
        <span style="color:#9e9e9e">below 15%</span> (grey — low successor coverage).
        <br/>These lists render up to the dashboard row cap; use the dropdowns to grow them,
        or see <strong>All Data → All Objects</strong> (Potential / Reduction / Reduction % columns)
        for the complete, unfiltered ranking.
      </span>
    </div>

    <div class="section-title" style="font-size:0.875rem; margin-top:0.5rem;">
      By Package — Reduction % &amp; Absolute Gain
      {rowcount_control("tbl-cleanup-pkg", len(cleanup_pkgs_all))}
    </div>
    <div class="table-wrap" style="margin-bottom:1.5rem;">
      <table id="tbl-cleanup-pkg">
        <thead>
          <tr>
            <th>#</th>
            <th>Package</th>
            <th>Current Score</th>
            <th class="num">Potential Score</th>
            <th class="num">Absolute Reduction</th>
            <th>Reduction %</th>
          </tr>
        </thead>
        <tbody>
          {pkg_cleanup_rows(cleanup_pkgs)}
        </tbody>
      </table>
    </div>

    <div class="section-title" style="font-size:0.875rem; margin-top:0.5rem;">
      Top Objects by Absolute Score Reduction
      <span class="count-tag">min score 50</span>
      {rowcount_control("tbl-cleanup-abs", len(cleanup_objs_abs_all))}
    </div>
    <div class="table-wrap" style="margin-bottom:1.5rem;">
      <table id="tbl-cleanup-abs">
        <thead>
          <tr>
            <th>#</th>
            <th>Object</th>
            <th>Package</th>
            <th>Current Score</th>
            <th class="num">Potential Score</th>
            <th class="num">Reduction</th>
            <th>Reduction %</th>
          </tr>
        </thead>
        <tbody>
          {obj_cleanup_rows(cleanup_objs_abs)}
        </tbody>
      </table>
    </div>

    <div class="section-title" style="font-size:0.875rem; margin-top:0.5rem;">
      Top Objects by Relative Reduction %
      <span class="count-tag">min score 100</span>
      {rowcount_control("tbl-cleanup-pct", len(cleanup_objs_pct_all))}
    </div>
    <p style="font-size:0.8125rem; color:var(--sap-text-secondary); margin-bottom:0.75rem;">
      Objects where successor migration addresses the biggest <em>relative</em> share of debt.
      Minimum score of 100 applied to exclude objects too small to matter.
    </p>
    <div class="table-wrap">
      <table id="tbl-cleanup-pct">
        <thead>
          <tr>
            <th>#</th>
            <th>Object</th>
            <th>Package</th>
            <th>Current Score</th>
            <th class="num">Potential Score</th>
            <th class="num">Reduction</th>
            <th>Reduction %</th>
          </tr>
        </thead>
        <tbody>
          {obj_cleanup_rows(cleanup_objs_pct)}
        </tbody>
      </table>
    </div>
  </div>

</main>
</div>

<!-- ── PKG UPGRADES PAGE ──────────────────────────────────────────────── -->
<div id="page-pkg-upgrades" class="tab-page" style="display:none;">
<main class="page">

  <div style="margin-bottom:1rem;">
    <button class="back-btn" onclick="goToTab('dashboard')">← Back to Dashboard</button>
  </div>
  {_usage_legend(agg)}

  <div class="section-title" style="border-bottom-color: var(--sap-success);">
    Level Upgrade Candidates — By Package
    <span class="count-tag" id="upg-pkg-count-tab" style="background:var(--sap-success);">{len(pkg_level_upgrades)} packages</span>
    {upgrade_count_control("upgrade-pkg", len(pkg_level_upgrades), "applyUpgradePkgCount", exportable=False)}
  </div>
  <div class="card">
    <div class="notice" style="margin-bottom:1rem; background:#f0faf0; border-color:#a0d8a0;">
      <span class="notice-icon" style="color:var(--sap-success);">✓</span>
      <span>
        Packages whose overall Clean Core Level could improve. Only the objects within each
        package that are themselves upgrade candidates are shown. Expand successor details
        per object to see what the Cloudification Repository says about each referenced SAP object.
      </span>
    </div>
    {pkg_upgrade_detail_html(pkg_level_upgrades, agg)}
  </div>

</main>
</div>

<!-- ── OBJ UPGRADES PAGE ──────────────────────────────────────────────── -->
<div id="page-obj-upgrades" class="tab-page" style="display:none;">
<main class="page">

  <div style="margin-bottom:1rem;">
    <button class="back-btn" onclick="goToTab('dashboard')">← Back to Dashboard</button>
  </div>
  {_usage_legend(agg)}

  <div class="section-title" style="border-bottom-color: var(--sap-success);">
    Level Upgrade Candidates — By Transition Type
    <span class="count-tag" id="upg-obj-count-tab" style="background:var(--sap-success);">{len(level_upgrades)} objects</span>
  </div>
  <div class="card">
    <div class="notice" style="margin-bottom:1rem; background:#f0faf0; border-color:#a0d8a0;">
      <span class="notice-icon" style="color:var(--sap-success);">✓</span>
      <span>
        Select a transition type to see all objects of that type, across all packages.
        Expand "Show successor details" to see the Cloudification Repository information
        for each referenced SAP object.
        <strong>Important:</strong> always verify that the successor covers the same functional
        scope, especially for table write access where CDS successors are read-only.
        <br/><br/>
        <strong>Level B* transitions</strong> appear for object types that cannot use ABAP Cloud
        Language Version (e.g. PROG, SSFO, VIEW). For these, successor migration could eliminate
        all findings (score → 0) but the achievable clean core level is <strong>Level B</strong>,
        not Level A. See Methodology → Section 8 for the full list of object type constraints.
        <br/><br/>
        <strong>Why an object with a fixable P1 may still only reach Level C (not B):</strong>
        the Clean Core level follows <em>worst-finding</em> logic. Removing a P1 (Error) finding
        that has a successor drops an object out of Level D, but if it still has P2 (Warning)
        findings <em>without</em> a successor, those hold it at Level C. An object only reaches
        Level B when every P1 and P2 finding is resolved. See
        <strong>All Data → Successors by Object</strong> for the full per-object list of every
        successor and the level each migration would achieve.
      </span>
    </div>
    {upgrade_subtabs_html(level_upgrade_groups_html(level_upgrades))}
  </div>

</main>
</div>

<!-- ── LEVEL D INVESTIGATION PAGE ──────────────────────────────────────── -->
<div id="page-level-d" class="tab-page" style="display:none;">
<main class="page">

  <div style="margin-bottom:1rem;">
    <button class="back-btn" onclick="goToTab('dashboard')">← Back to Dashboard</button>
  </div>

  <div class="section-title" style="border-bottom-color: var(--sap-error);">
    Level D Investigation — Objects with P1 (Error) Findings
    <span class="count-tag" id="ld-count" style="background:var(--sap-error);">{len(level_d_objs):,} objects</span>
  </div>

  <!-- KPI summary row -->
  <div class="kpi-grid" style="margin-bottom:1.5rem;">
    <div class="kpi-card" style="border-top:4px solid var(--sap-error)">
      <div class="kpi-label">Without Successor</div>
      <div class="kpi-value" id="ld-kpi-without" style="color:var(--sap-error)">{len(level_d_without_suc):,}</div>
      <div class="kpi-sub">At least one P1 finding has no known successor — manual remediation required</div>
    </div>
    <div class="kpi-card" style="border-top:4px solid var(--sap-warning)">
      <div class="kpi-label">Read-Successor Only</div>
      <div class="kpi-value" id="ld-kpi-readsuc" style="color:var(--sap-warning)">{len(level_d_read_suc):,}</div>
      <div class="kpi-sub">All P1 findings have a successor, but it covers reads only — write access still causes Level D</div>
    </div>
    <div class="kpi-card" style="border-top:4px solid var(--sap-success)">
      <div class="kpi-label">With Successor</div>
      <div class="kpi-value" id="ld-kpi-withsuc" style="color:var(--sap-success)">{len(level_d_with_suc):,}</div>
      <div class="kpi-sub">All P1 findings have a proper successor — Level D can potentially be resolved via migration</div>
    </div>
  </div>

  <div class="card">
    <div class="notice" style="margin-bottom:1rem;">
      <span class="notice-icon">ℹ</span>
      <span>
        This tab shows all <strong>Level D objects</strong> — objects with at least one P1 (Error) finding
        from the in-scope check classes. They are grouped by whether a <strong>successor is available
        for the P1-causing finding</strong>:
        <ul style="margin:0.4rem 0 0 1.2rem;padding:0;">
          <li><strong style="color:var(--sap-success);">With Successor:</strong>
            all P1 findings reference SAP objects that have a proper successor in the
            Cloudification Repository. Migrating to the successor can eliminate the Level D classification
            (subject to functional verification per use case).</li>
          <li><strong style="color:var(--sap-warning);">Read-Successor Only:</strong>
            all P1 findings have a successor, but it is a <em>read-only CDS view</em>.
            These P1 findings come from <strong>write access</strong> on a database table
            (INSERT/UPDATE/DELETE) — which the CDS successor does not replace.
            The Level D persists until a write-capable successor is found or the write access is removed.</li>
          <li><strong style="color:var(--sap-error);">Without Successor:</strong>
            at least one P1 finding references a SAP object with no known successor.
            These are the hardest to fix — manual code remediation is required.</li>
        </ul>
        Expand <em>"Show P1 findings"</em> per object to see exactly which findings cause Level D
        and what successors (if any) exist. Use the <strong>Obj Upgrades</strong> tab for the full
        level-transition analysis across all priorities.
      </span>
    </div>

    <!-- Sub-tab bar -->
    <div class="subtab-label">Select a group:</div>
    <div class="subtab-bar">
      <button class="subtab-btn active" id="btn-ld-without"
              onclick="showLdTab('without')">
        <span class="badge" style="background:var(--sap-error)">Without Successor</span>
        <span class="upgrade-count-badge" id="ld-badge-without">{len(level_d_without_suc):,}</span>
      </button>
      <button class="subtab-btn" id="btn-ld-readsuc"
              onclick="showLdTab('readsuc')">
        <span class="badge" style="background:var(--sap-warning)">Read-Successor Only</span>
        <span class="upgrade-count-badge" id="ld-badge-readsuc">{len(level_d_read_suc):,}</span>
      </button>
      <button class="subtab-btn" id="btn-ld-withsuc"
              onclick="showLdTab('withsuc')">
        <span class="badge" style="background:var(--sap-success)">With Successor</span>
        <span class="upgrade-count-badge" id="ld-badge-withsuc">{len(level_d_with_suc):,}</span>
      </button>
    </div>

    <!-- Without Successor panel -->
    <div id="ld-panel-without" class="upgrade-subtab-panel">
      <p style="font-size:0.8rem;color:var(--sap-text-secondary);margin-bottom:0.75rem;">
        At least one P1 finding has no known successor — manual remediation is required to remove Level D.
        <span style="float:right;">{rowcount_control("tbl-ld-without", len(level_d_without_suc))}</span>
      </p>
      <div class="table-wrap">
        <table id="tbl-ld-without" style="table-layout:fixed;width:100%;">
          <colgroup>
            <col style="width:2rem"/><col style="width:25%"/><col style="width:5%"/><col style="width:18%"/>
            <col style="width:4%"/><col style="width:4%"/><col style="width:4%"/><col style="width:6%"/><col/>
          </colgroup>
          <thead><tr>
            <th>#</th><th>Object</th><th>Type</th><th>Package</th>
            <th class="num" style="color:var(--sap-error)">P1</th>
            <th class="num" style="color:var(--sap-warning)">P2</th>
            <th class="num" style="color:var(--sap-info)">P3</th>
            <th class="num">Score</th>
            <th>P1 Findings (causing Level D)</th>
          </tr></thead>
          <tbody>{level_d_rows_html(level_d_without_suc)}</tbody>
        </table>
      </div>
    </div>

    <!-- Read-Successor Only panel -->
    <div id="ld-panel-readsuc" class="upgrade-subtab-panel" style="display:none;">
      <p style="font-size:0.8rem;color:var(--sap-text-secondary);margin-bottom:0.75rem;">
        All P1 findings reference objects with a successor, but the successor is a <strong>read-only CDS view</strong>.
        The Level D is caused by <em>write access</em> (INSERT/UPDATE/DELETE on TABL) — which a CDS view does not replace.
        Level D persists until a write-capable successor is confirmed or write access is removed.
        <span style="float:right;">{rowcount_control("tbl-ld-readsuc", len(level_d_read_suc))}</span>
      </p>
      <div class="table-wrap">
        <table id="tbl-ld-readsuc" style="table-layout:fixed;width:100%;">
          <colgroup>
            <col style="width:2rem"/><col style="width:25%"/><col style="width:5%"/><col style="width:18%"/>
            <col style="width:4%"/><col style="width:4%"/><col style="width:4%"/><col style="width:6%"/><col/>
          </colgroup>
          <thead><tr>
            <th>#</th><th>Object</th><th>Type</th><th>Package</th>
            <th class="num" style="color:var(--sap-error)">P1</th>
            <th class="num" style="color:var(--sap-warning)">P2</th>
            <th class="num" style="color:var(--sap-info)">P3</th>
            <th class="num">Score</th>
            <th>P1 Findings (causing Level D)</th>
          </tr></thead>
          <tbody>{level_d_rows_html(level_d_read_suc)}</tbody>
        </table>
      </div>
    </div>

    <!-- With Successor panel -->
    <div id="ld-panel-withsuc" class="upgrade-subtab-panel" style="display:none;">
      <p style="font-size:0.8rem;color:var(--sap-text-secondary);margin-bottom:0.75rem;">
        All P1 findings have a proper successor. Migrating to the successor can potentially eliminate Level D.
        Verify successor scope per use case before planning migration.
        <span style="float:right;">{rowcount_control("tbl-ld-withsuc", len(level_d_with_suc))}</span>
      </p>
      <div class="table-wrap">
        <table id="tbl-ld-withsuc" style="table-layout:fixed;width:100%;">
          <colgroup>
            <col style="width:2rem"/><col style="width:25%"/><col style="width:5%"/><col style="width:18%"/>
            <col style="width:4%"/><col style="width:4%"/><col style="width:4%"/><col style="width:6%"/><col/>
          </colgroup>
          <thead><tr>
            <th>#</th><th>Object</th><th>Type</th><th>Package</th>
            <th class="num" style="color:var(--sap-error)">P1</th>
            <th class="num" style="color:var(--sap-warning)">P2</th>
            <th class="num" style="color:var(--sap-info)">P3</th>
            <th class="num">Score</th>
            <th>P1 Findings (causing Level D)</th>
          </tr></thead>
          <tbody>{level_d_rows_html(level_d_with_suc)}</tbody>
        </table>
      </div>
    </div>

  </div>

</main>
</div>
<script>
var _ldTabs = ['without', 'readsuc', 'withsuc'];
function showLdTab(key) {{
  _ldTabs.forEach(function(k) {{
    var panel = document.getElementById('ld-panel-' + k);
    var btn   = document.getElementById('btn-ld-' + k);
    if (panel) panel.style.display = (k === key) ? '' : 'none';
    if (btn) btn.classList.toggle('active', k === key);
  }});
}}
</script>

<!-- ── ALL DATA PAGE ──────────────────────────────────────────────────── -->
<div id="page-alldata" class="tab-page" style="display:none;">
<main class="page">

  <div style="margin-bottom:1rem;">
    <button class="back-btn" onclick="goToTab('dashboard')">← Back to Dashboard</button>
  </div>

  <div class="notice">
    <span class="notice-icon">ℹ</span>
    <span>Full untruncated data for all <span id="alldata-notice-obj">{len(agg["objects"]):,}</span> objects and <span id="alldata-notice-pkg">{len(agg["packages"]):,}</span> packages with in-scope findings.
    Use your browser's Ctrl+F to search within each table.</span>
  </div>

  <div class="section-title">All Packages — Full List
    <span class="count-tag" id="alldata-pkg-count">{len(agg["packages"]):,} packages</span>
    {alldata_pkg_control}
    <span class="rowcount-ctl">SAP Objects
      <select class="rowcount-select" data-table="tbl-alldata-pkg"
              onchange="applyRefCount(this.value, this.dataset.table)">
        {alldata_refpkg_options}
      </select>
    </span>
  </div>
  <div class="card">
    <div class="table-wrap">
      <table id="tbl-alldata-pkg">
        <thead>
          <tr>
            <th>#</th><th>Package</th><th class="num">Objects</th>
            <th class="num" style="color:var(--sap-error)">P1 ×10</th>
            <th class="num" style="color:var(--sap-warning)">P2 ×5</th>
            <th class="num" style="color:var(--sap-info)">P3 ×1</th>
            <th class="num">Score</th><th>Level</th>
            <th>Top Referenced SAP Objects (score within pkg)</th>
          </tr>
        </thead>
        <tbody>{pkg_rows(agg["packages"], chip_cap=max_pkg_refs, more_hint="", default_refs=5, default_rows=10)}</tbody>
      </table>
    </div>
  </div>

  <div class="section-title">All Objects — Full List
    <span class="count-tag" id="alldata-obj-count">{len(agg["objects"]):,} objects</span>
    {alldata_obj_control}
    {_usage_sort_control(agg)}
  </div>
  <div class="card">
    <div class="table-wrap">
      <table id="tbl-alldata-obj">
        <thead>
          <tr>
            <th>#</th><th>Object</th><th>Type</th><th>Package</th>
            <th class="num" style="color:var(--sap-error)">P1</th>
            <th class="num" style="color:var(--sap-warning)">P2</th>
            <th class="num" style="color:var(--sap-info)">P3</th>
            <th class="num">Score</th>
            <th class="num">Potential</th>
            <th class="num">Reduction</th>
            <th class="num">Reduction %</th>
            <th>Level</th>
            {'<th class="num">Usage</th><th class="num">Last Used</th>' if agg.get("usage_available") else ''}
          </tr>
        </thead>
        <tbody>{obj_rows_full(agg["objects"])}</tbody>
      </table>
    </div>
  </div>

  <div class="section-title">All Referenced SAP Objects — Full List
    <span class="count-tag" id="alldata-ref-count">{len(agg["ref_impact"]):,} objects</span>
    {alldata_ref_control}
  </div>
  <div class="card">
    <div class="table-wrap">
      <table id="tbl-alldata-ref">
        <thead>
          <tr>
            <th>#</th><th>Referenced SAP Object</th>
            <th class="num">Custom Objects</th>
            <th class="num">Impact Score</th>
            <th>Relative Impact</th>
          </tr>
        </thead>
        <tbody>{ref_rows(agg["ref_impact"])}</tbody>
      </table>
    </div>
  </div>

  <div class="section-title">Successors by Object — What Each Migration Would Move
    <span class="count-tag" id="suc-by-obj-count">{sum(len(v) for v in agg["obj_suc_detail"].values()):,} rows</span>
    {alldata_suc_control}
  </div>
  <div class="card">
    <div class="notice" style="margin-bottom:0.75rem;">
      <span class="notice-icon">ℹ</span>
      <span>
        One row per <strong>custom object × referenced SAP object that has a successor</strong>,
        sorted by the referenced SAP object so every caller of the same object groups together
        — useful when one API (e.g. a BAPI) is used across several packages. The
        <strong>Object Level</strong> column shows each object's current Clean Core level and the
        level it would reach if <em>all</em> its successor-available findings were migrated.
        A "no level change" note means that object keeps other findings (often P2s without a
        successor) that hold its level even after this migration — the level follows worst-finding
        logic. Use Ctrl+F or the search on the Dashboard tab to jump to a specific object.
      </span>
    </div>
    <div class="table-wrap">
      <table id="tbl-suc-by-obj">
        <thead>
          <tr>
            <th>#</th>
            <th>Referenced SAP Object</th>
            <th>Successor (per CR)</th>
            <th>CR State</th>
            <th>Prio</th>
            <th>Custom Object</th>
            <th>Type</th>
            <th>Package</th>
            <th>Object Level (current → potential)</th>
          </tr>
        </thead>
        <tbody>{successor_by_object_rows()}</tbody>
      </table>
    </div>
  </div>

  <div class="section-title">Include Cross-Reference — Shared Includes (Fix-Once Leverage)
    <span class="count-tag" id="incl-xref-count">{len(agg.get("incl_xref", dict())):,} shared includes</span>
    {alldata_incl_control}
  </div>
  <div class="card">
    <div class="notice" style="margin-bottom:0.75rem;">
      <span class="notice-icon">ℹ</span>
      <span>
        <strong>Shared includes</strong> are ABAP include programs (<code>INCLUDE &lt;name&gt;.</code>)
        used in multiple parent objects. ATC reports their findings once per parent, inflating
        the total score. Fixing the include <strong>once</strong> reduces debt across
        <strong>all parents simultaneously</strong>.
        <br/><br/>
        <strong>Fix-Once Savings = Inflated Score - Effective Score (1x)</strong>.
        This is a derived estimate, not a change to the official score. With a package filter,
        includes touching any matched package retain their full cross-package savings; this is
        an approximation, not a recalculation of savings within the subset.
        The Effective Score counts each issue only once; the Inflated Score is what the
        dashboard currently counts (duplicated across N parents). Click any include name to
        see its parent objects.
        <br/><br/>
        <strong>Total Fix-Once Savings: <span style="color:var(--sap-success);font-size:1.1rem;" id="incl-fixonce-savings">{fmt_score(agg.get("fix_once_savings", 0))}</span></strong>
        points (reducing Technical Debt Score from <span id="incl-total-score">{fmt_score(agg["total_score"])}</span> to an adjusted
        <span id="incl-adjusted-score">{fmt_score(agg.get("adjusted_score", agg["total_score"]))}</span>).
      </span>
    </div>
    <div style="margin-bottom:0.75rem; display:flex; gap:0.5rem; align-items:center;">
      <button type="button" class="excel-btn" id="btn-incl-expand-all" onclick="toggleAllInclDetails()" style="background:#0070f2;">Expand All Parents</button>
      <button type="button" class="excel-btn" onclick="exportInclXrefToExcel()" title="Export include cross-reference with all parent details to Excel">⬇ Excel (with Parents)</button>
    </div>
    <div class="table-wrap">
      <table id="tbl-incl-xref">
        <thead>
          <tr>
            <th>#</th>
            <th>Include Name</th>
            <th class="num">Parents</th>
            <th class="num">Packages</th>
            <th class="num">Unique Issues</th>
            <th class="num">Score (1x)</th>
            <th class="num">Inflated (Nx)</th>
            <th class="num">Fix-Once Savings</th>
            <th>Relative Savings</th>
          </tr>
        </thead>
        <tbody>{incl_xref_rows()}</tbody>
      </table>
    </div>
    <div style="margin-top:1rem;" id="incl-detail-container">
      {incl_xref_detail_rows()}
    </div>
  </div>

</main>
</div>

{info_page_html(agg, cr_meta)}

<div class="footer">
  <span>Generated: {generated_on} · Source: {zip_name}</span>
  <span>In-scope checks: Usage of APIs · Critical Statements · Allowed Enhancement Technologies</span>
  <span>Cloudification Repository: {cr_date} ({cr_msg}) · bundled {cr_bundled}</span>
</div>

<script>
// ── Tab management ────────────────────────────────────────────────────────
var TABS = ['dashboard', 'pkg-upgrades', 'obj-upgrades', 'level-d', 'alldata', 'info'];

function showTab(tabName) {{
  TABS.forEach(function(t) {{
    var el = document.getElementById('page-' + t);
    if (el) el.style.display = (t === tabName) ? '' : 'none';
  }});
}}

function goToTab(tabName) {{
  showTab(tabName);
  // Update active state on native tab buttons
  document.querySelectorAll('.main-tab-btn').forEach(function(btn) {{
    var isActive = btn.dataset.tab === tabName;
    btn.classList.toggle('active', isActive);
  }});
}}

// Default: show only dashboard on load
document.addEventListener('DOMContentLoaded', function() {{
  showTab('dashboard');
  // apply the default (10 rows) to every dashboard list
  document.querySelectorAll('.rowcount-select[data-table]').forEach(function(sel) {{
    if (sel.getAttribute('onchange').indexOf('applyRefCount') !== -1) {{
      applyRefCount(sel.value, sel.dataset.table);
    }} else {{
      applyRowCount(sel.value, sel.dataset.table);
    }}
  }});
  // Package-filter rollup completeness check (console only).
  _snapshotKpis();
  _snapshotRefTbls();
  try {{ _pkgFilterSelfCheck(); }} catch (e) {{ console.warn('pkg-filter self-check failed to run:', e); }}
}});

// Show only the first N rows of a dashboard table, hide the rest.
// Routes through _applyRowVisibility so an active package filter is respected
// (post-filter N: "Show 10" = the top 10 *matching* rows).
function applyRowCount(n, tableId) {{
  // tbl-incl-xref is reduced by package membership (not a package column), so while a
  // filter is active its Show-N must go through the membership-aware rebuild.
  if (tableId === 'tbl-incl-xref') {{ _rebuildInclXref(); return; }}
  _applyRowVisibility(tableId);
}}

// Sort the All Data objects table by usage frequency or score.
function sortAlldataObj(mode) {{
  var tbl = document.getElementById('tbl-alldata-obj');
  if (!tbl) return;
  var tbody = tbl.querySelector('tbody');
  var rows = Array.from(tbody.querySelectorAll('tr[data-rowidx]'));
  // Column layout: #(0), Object(1), Type(2), Package(3), P1(4), P2(5), P3(6),
  //   Score(7), Potential(8), Reduction(9), Reduction%(10), Level(11),
  //   Usage(12), LastUsed(13) — last two only when usage data present
  var scoreCol = 7;
  var usageCol = 12;
  var lastCol = 13;

  // Map usage band text to numeric rank for sorting
  function getUsageRank(tr) {{
    var freq = parseFloat(tr.dataset.usagefreq);
    return isNaN(freq) ? -1 : freq;
  }}

  rows.sort(function(a, b) {{
    if (mode === 'score') {{
      var av = parseInt(a.cells[scoreCol].textContent.replace(/,/g,'')) || 0;
      var bv = parseInt(b.cells[scoreCol].textContent.replace(/,/g,'')) || 0;
      return bv - av;
    }} else if (mode === 'usage_desc') {{
      var av = getUsageRank(a);
      var bv = getUsageRank(b);
      if (bv !== av) return bv - av;
      var as = parseInt(a.cells[scoreCol].textContent.replace(/,/g,'')) || 0;
      var bs = parseInt(b.cells[scoreCol].textContent.replace(/,/g,'')) || 0;
      return bs - as;
    }} else if (mode === 'usage_asc') {{
      var av = getUsageRank(a);
      var bv = getUsageRank(b);
      if (av < 0 && bv >= 0) return 1;
      if (bv < 0 && av >= 0) return -1;
      if (av !== bv) return av - bv;
      var as = parseInt(a.cells[scoreCol].textContent.replace(/,/g,'')) || 0;
      var bs = parseInt(b.cells[scoreCol].textContent.replace(/,/g,'')) || 0;
      return bs - as;
    }} else if (mode === 'last_used') {{
      var av = a.cells[lastCol] ? a.cells[lastCol].textContent.trim() || '0000-00-00' : '0000-00-00';
      var bv = b.cells[lastCol] ? b.cells[lastCol].textContent.trim() || '0000-00-00' : '0000-00-00';
      return bv.localeCompare(av);
    }}
    return 0;
  }});
  // Re-append in sorted order and re-number
  rows.forEach(function(row, i) {{
    row.dataset.rowidx = i + 1;
    row.cells[0].textContent = i + 1;
    tbody.appendChild(row);
  }});
  // Re-apply the show-N filter (and any active package filter)
  var sel = document.querySelector('select[data-table="tbl-alldata-obj"]');
  if (sel) _applyRowVisibility('tbl-alldata-obj');
}}

// Save the currently-VISIBLE rows of a table to a real Excel (.xlsx) file.
// Uses the SheetJS (XLSX) library loaded from CDN — needs internet at open time.
function _visibleCellText(cell) {{
  // Text of a cell, skipping any child elements hidden by a dropdown (display:none).
  var parts = [];
  cell.childNodes.forEach(function(node) {{
    if (node.nodeType === 3) {{                    // text node
      parts.push(node.textContent);
    }} else if (node.nodeType === 1) {{             // element
      if (node.offsetParent === null && node.style.display === 'none') return;
      parts.push(node.textContent);
    }}
  }});
  var txt = parts.join(' ').replace(/\\s+/g, ' ').trim();
  // Turn "1,234" style numbers back into real numbers for Excel.
  if (/^-?[\\d,]+(\\.\\d+)?%?$/.test(txt) && /\\d/.test(txt)) {{
    var num = parseFloat(txt.replace(/,/g, '').replace('%', ''));
    if (!isNaN(num) && txt.indexOf('%') === -1) return num;
  }}
  return txt;
}}

function exportTableToExcel(tableId, filename) {{
  var tbl = document.getElementById(tableId);
  if (!tbl) {{ alert('Table not found: ' + tableId); return; }}
  if (typeof XLSX === 'undefined') {{
    alert('The Excel library could not be loaded (no internet connection?). '
        + 'Please connect to the internet and reload the dashboard.');
    return;
  }}
  var aoa = [];
  // Header row.
  var head = [];
  tbl.querySelectorAll('thead th').forEach(function(th) {{
    head.push(th.textContent.replace(/\\s+/g, ' ').trim());
  }});
  aoa.push(head);
  // Only rows currently visible on screen (respects the Show-N dropdown).
  tbl.querySelectorAll('tbody tr').forEach(function(tr) {{
    if (tr.offsetParent === null || tr.style.display === 'none') return;
    var row = [];
    tr.querySelectorAll('td').forEach(function(td) {{ row.push(_visibleCellText(td)); }});
    if (row.length) aoa.push(row);
  }});

  var ws = XLSX.utils.aoa_to_sheet(aoa);
  var wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Export');

  // Build the .xlsx bytes, then let the user choose where to save.
  var wbout = XLSX.write(wb, {{bookType: 'xlsx', type: 'array'}});
  var blob = new Blob([wbout], {{
    type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
  }});
  saveBlob(blob, filename);
}}

// Save a Blob with the native file picker (Save-As dialog) where supported,
// otherwise fall back to a normal download.
function saveBlob(blob, filename) {{
  if (window.showSaveFilePicker) {{
    window.showSaveFilePicker({{
      suggestedName: filename,
      types: [{{
        description: 'Excel workbook',
        accept: {{'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx']}}
      }}]
    }}).then(function(handle) {{
      return handle.createWritable().then(function(w) {{
        return w.write(blob).then(function() {{ return w.close(); }});
      }});
    }}).catch(function(err) {{
      if (err && err.name !== 'AbortError') downloadBlob(blob, filename);
    }});
  }} else {{
    downloadBlob(blob, filename);
  }}
}}

function downloadBlob(blob, filename) {{
  var url = URL.createObjectURL(blob);
  var a = document.createElement('a');
  a.href = url; a.download = filename;
  document.body.appendChild(a); a.click();
  document.body.removeChild(a);
  setTimeout(function() {{ URL.revokeObjectURL(url); }}, 1000);
}}

// Show only the first N reference chips per package row.
function applyRefCount(n, tableId) {{
  n = parseInt(n, 10);
  var tbl = document.getElementById(tableId);
  if (!tbl) return;
  tbl.setAttribute('data-refcount', n);
  tbl.querySelectorAll('tbody .ref-chip[data-refidx]').forEach(function(chip) {{
    var idx = parseInt(chip.dataset.refidx, 10);
    chip.style.display = (idx < n) ? '' : 'none';
  }});
}}

// Reslice the Package chart to the first N packages.
// (applyChartCount is defined alongside the chart itself, near the bottom.)

// Upgrade tab — By Transition Type: show first N rows of one sub-tab table.
function applyUpgradeRowCount(n, tableId) {{
  _applyRowVisibility(tableId);
}}

// Upgrade tab — By Package: show first N package panels.
function applyUpgradePkgCount(n, _ignored) {{
  _applyUpgradePanelVisibility();
}}

// ── Filter by Package (wildcards; live recompute of tiles/chart/level cards) ──
var PKG_ROLLUP = {pkg_rollup_json};
var INCL_XREF  = {incl_xref_json};
var KPI_SERVER = {kpi_server_json};
var REF_PKG    = {ref_pkg_json};
var UPG_SUMMARY    = {upg_summary_json};      // tab_key -> [[pkgName, count, score], ...]
var INCL_ROW_PKGS  = {incl_row_pkgs_json};    // rowidx-1 -> [packages] (savings-desc order)
var USAGE_ON   = !!KPI_SERVER.usage_on;
var _pkgFilterActive = null;   // null = no filter; else array of RegExp
var _kpiSnapshot = null;       // cached server-rendered tile text (unfiltered view)
var _pkgDebounce = null;
var _pkgExactMode = false;     // true = each term must equal a package name exactly
var _pkgExclude = {{}};          // name -> true : packages the user ticked to exclude
var _pkgExcludeN = 0;          // count of excluded packages (cheap gate)
// A filter is "on" when there are include patterns OR any exclusions. Many views
// gate on this (relabels, rebuilds, snapshot/restore, banner) — not just the include box.
function _pkgFilterOn() {{ return !!_pkgFilterActive || _pkgExcludeN > 0; }}

// Package-cell column index per filterable table (uptbl-* handled in _pkgColIdx).
var PKG_COL_IDX = {{
  'tbl-pkg': 1, 'tbl-alldata-pkg': 1,
  'tbl-obj-score': 3, 'tbl-obj-d': 3, 'tbl-alldata-obj': 3,
  'tbl-cleanup-pkg': 1, 'tbl-cleanup-abs': 2, 'tbl-cleanup-pct': 2,
  'tbl-suc-by-obj': 7, 'tbl-pkg-upgrade-summary': 0,
  'tbl-ld-without': 3, 'tbl-ld-readsuc': 3, 'tbl-ld-withsuc': 3
}};
var PKG_TABLE_IDS = ['tbl-pkg','tbl-alldata-pkg','tbl-obj-score','tbl-obj-d',
  'tbl-alldata-obj','tbl-cleanup-pkg','tbl-cleanup-abs','tbl-cleanup-pct',
  'tbl-suc-by-obj','tbl-pkg-upgrade-summary',
  'tbl-ld-without','tbl-ld-readsuc','tbl-ld-withsuc'];

function _pkgColIdx(tableId) {{
  if (Object.prototype.hasOwnProperty.call(PKG_COL_IDX, tableId)) return PKG_COL_IDX[tableId];
  if (tableId.indexOf('uptbl-') === 0) return 2;
  return -1;   // not a package table -> Show-N only, no package filtering
}}

// One raw token -> RegExp. In exact mode every special (incl. '*' '?') is escaped
// and the pattern is anchored, so the term must equal a package name exactly.
// Otherwise '*'->'.*', '?'->'.'; anchored when it contains a wildcard, substring
// (contains) otherwise. Always case-insensitive.
function _pkgOnePattern(tok) {{
  if (_pkgExactMode) {{
    var escx = tok.replace(/[.+*?^$(){{}}|\\[\\]\\\\]/g, '\\\\$&');
    try {{ return new RegExp('^' + escx + '$', 'i'); }}
    catch (e) {{ return null; }}
  }}
  var hasWild = /[*?]/.test(tok);
  var esc = tok.replace(/[.+^$(){{}}|\\[\\]\\\\]/g, '\\\\$&');
  esc = esc.replace(/\\*/g, '.*').replace(/\\?/g, '.');
  try {{ return new RegExp(hasWild ? ('^' + esc + '$') : esc, 'i'); }}
  catch (e) {{ return null; }}
}}
function _pkgPatternToRegex(raw) {{
  var out = [];
  (raw || '').split(/[,\\s]+/).forEach(function(t) {{
    if (t) {{ var r = _pkgOnePattern(t); if (r) out.push(r); }}
  }});
  return out.length ? out : null;
}}
function _pkgMatch(name) {{
  var nm = (name == null ? '' : String(name)).trim() || 'UNKNOWN';
  if (_pkgExcludeN && _pkgExclude[nm]) return false;   // exclusion wins over everything
  if (!_pkgFilterActive) return true;                  // no include filter -> keep (unless excluded)
  for (var i = 0; i < _pkgFilterActive.length; i++) {{
    if (_pkgFilterActive[i].test(nm)) return true;
  }}
  return false;
}}

// Show-N limit for a table (row-count selects use data-table OR data-target).
function _showLimit(tableId) {{
  var sel = document.querySelector(
    '.rowcount-select[data-table="' + tableId + '"], .rowcount-select[data-target="' + tableId + '"]');
  if (!sel) return Infinity;
  var v = parseInt(sel.value, 10);
  return isNaN(v) ? Infinity : v;
}}

// Single authority for row visibility: package filter AND post-filter Show-N.
// With no filter active this degenerates to the original "first N rows" behavior.
function _applyRowVisibility(tableId) {{
  var tbl = document.getElementById(tableId);
  if (!tbl) return;
  var colIdx = _pkgColIdx(tableId);
  var lim = _showLimit(tableId);
  var shown = 0, matched = 0;
  tbl.querySelectorAll('tbody tr[data-rowidx]').forEach(function(tr) {{
    var ok = true;
    if (colIdx >= 0) {{
      var cell = tr.cells[colIdx];
      ok = _pkgMatch(cell ? cell.textContent : '');
    }}
    if (ok) matched++;
    if (ok && shown < lim) {{ tr.style.display = ''; shown++; }}
    else {{ tr.style.display = 'none'; }}
  }});
  _setRowTotal(tableId, matched);
  var ct = ROW_COUNT_TAG[tableId];
  if (ct) _setCountTag(ct[0], matched, ct[1]);
}}

// Package-upgrade panels (Pkg Upgrades tab): filter by data-pkg, post-filter N.
function _applyUpgradePanelVisibility() {{
  var lim = _showLimit('upgrade-pkg');
  var shown = 0;
  document.querySelectorAll('.upgrade-pkg-panel[data-pkgidx]').forEach(function(panel) {{
    var ok = _pkgMatch(panel.getAttribute('data-pkg') || '');
    if (ok && shown < lim) {{ panel.style.display = ''; shown++; }}
    else {{ panel.style.display = 'none'; }}
  }});
  var backEl = document.getElementById('pkg-panel-back');
  if (backEl) backEl.style.display = 'none';
}}

// ── Live KPI + level recompute for the matched subset ──────────────────────
function _fmtScore(n) {{ return Math.round(n).toLocaleString('en-US'); }}
function _int(n)      {{ return Math.round(n).toLocaleString('en-US'); }}
function _pct(part, total) {{ return total === 0 ? '0.0' : (part / total * 100).toFixed(1); }}
function _pct0(part, total) {{ return total === 0 ? '0' : String(Math.round(part / total * 100)); }}
function _setText(id, txt) {{ var el = document.getElementById(id); if (el) el.textContent = txt; }}
// "Show N of M" — update the M (row total) to the matched count while a filter is
// active, restoring the original server total when cleared. Original is snapshotted
// on first touch so restore is exact.
var _rowTotalOrig = {{}};
var _rowAllOrig = {{}};
function _setRowTotal(tableId, n) {{
  // Relabel the "All N" / "Max (N)" dropdown option so it reads the matched total
  // while a filter is active (avoids the contradictory "Show All 7,937 of 800").
  // The option's value is left untouched — "All" still means "show every matched row".
  var sel = document.querySelector(
    '.rowcount-select[data-table="' + tableId + '"], .rowcount-select[data-target="' + tableId + '"]');
  if (sel) {{
    for (var i = 0; i < sel.options.length; i++) {{
      var op = sel.options[i], m = /^(All |Max \\()/.exec(op.text);
      if (!m) continue;
      if (_rowAllOrig[tableId] == null) _rowAllOrig[tableId] = op.text;
      op.text = _pkgFilterOn()
        ? (m[1] === 'All ' ? 'All ' + _int(n) : 'Max (' + _int(n) + ')')
        : _rowAllOrig[tableId];
    }}
  }}
  var el = document.querySelector('.rowcount-total[data-table="' + tableId + '"]');
  if (!el) return;
  if (_rowTotalOrig[tableId] == null) _rowTotalOrig[tableId] = el.textContent;
  el.textContent = _pkgFilterOn() ? _int(n) : _rowTotalOrig[tableId];
}}
function _esc(s) {{ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }}

// Section-header count-tags (e.g. "9,173 rows", "141 packages"): show the matched
// count while a filter is active, restore the original server text when cleared.
// Original snapshotted on first touch so restore is exact. Suffix keeps the unit label.
var _countTagOrig = {{}};
function _setCountTag(id, n, suffix) {{
  var el = document.getElementById(id);
  if (!el) return;
  if (_countTagOrig[id] == null) _countTagOrig[id] = el.textContent;
  el.textContent = _pkgFilterOn() ? (_int(n) + suffix) : _countTagOrig[id];
}}
// Maps a package-filtered table to the section count-tag that should mirror its
// matched row count (used by _applyRowVisibility). [tagId, unit-suffix].
var ROW_COUNT_TAG = {{
  'tbl-alldata-pkg': ['alldata-pkg-count', ' packages'],
  'tbl-alldata-obj': ['alldata-obj-count', ' objects'],
  'tbl-suc-by-obj':  ['suc-by-obj-count', ' rows']
}};

var _KPI_IDS = ['kpi-total-score','kpi-ts-p1','kpi-ts-p2','kpi-ts-p3',
  'kpi-pot-score','kpi-reduction','kpi-reduction-pct','kpi-suc-count',
  'kpi-total-objs','kpi-pkg-count','kpi-total-findings',
  'kpi-pb-p1','kpi-pb-p2','kpi-pb-p3','kpi-fixonce','kpi-incl','kpi-parents',
  'kpi-adjusted','lvl-1-count','lvl-1-pct','lvl-2-count','lvl-2-pct',
  'lvl-3-count','lvl-3-pct','lvl-total','kpi-usage-pct','kpi-usage-active',
  'kpi-usage-matched','kpi-usage-matched2','kpi-usage-total','kpi-usage-matchpct',
  'kpi-usage-score','kpi-usage-scorepct',
  'pot-suc-count','pot-suc-of','pot-suc-pct','pot-reduction','pot-reduction-pct','pot-score',
  'incl-fixonce-savings','incl-total-score','incl-adjusted-score',
  'runbar-findings','alldata-notice-obj','alldata-notice-pkg',
  'pkgchart-total','method-focus-objs','method-run-objs','method-run-score'];

// Snapshot the server-rendered tile text once (before any filter), so clearing
// restores the exact headline values — avoids focus/non-focus & rounding drift
// on the unfiltered view.
function _snapshotKpis() {{
  if (_kpiSnapshot) return;
  _kpiSnapshot = {{}};
  _KPI_IDS.forEach(function(id) {{
    var el = document.getElementById(id);
    if (el) _kpiSnapshot[id] = el.textContent;
  }});
}}
function _restoreKpis() {{
  if (!_kpiSnapshot) return;
  Object.keys(_kpiSnapshot).forEach(function(id) {{ _setText(id, _kpiSnapshot[id]); }});
}}

function _recomputeKpis() {{
  var ts=0, pot=0, rf=0, obj=0, p1=0, p2=0, p3=0, suc=0, pkgN=0;
  var lD=0, lC=0, lB=0, mt=0, au=0, asc=0;
  var matched = {{}};
  PKG_ROLLUP.forEach(function(r) {{
    if (!_pkgMatch(r.n)) return;
    matched[r.n] = true;
    ts+=r.sc; pot+=r.pot; rf+=r.rf; obj+=r.obj;
    p1+=r.p1; p2+=r.p2; p3+=r.p3; suc+=r.suc;
    lD+=r.lD; lC+=r.lC; lB+=r.lB;
    if (r.obj > 0) pkgN++;
    if (USAGE_ON) {{ mt+=(r.mt||0); au+=(r.au||0); asc+=(r.asc||0); }}
  }});
  var reduction = ts - pot;
  _setText('kpi-total-score', _fmtScore(ts));
  _setText('kpi-ts-p1', _fmtScore(p1)); _setText('kpi-ts-p2', _fmtScore(p2)); _setText('kpi-ts-p3', _fmtScore(p3));
  _setText('kpi-pot-score', _fmtScore(pot));
  _setText('kpi-reduction', _fmtScore(reduction));
  _setText('kpi-reduction-pct', _pct(reduction, ts));
  _setText('kpi-suc-count', _int(suc));
  _setText('kpi-total-objs', _int(obj));
  _setText('kpi-pkg-count', _int(pkgN));
  _setText('kpi-total-findings', _int(rf));
  _setText('runbar-findings', _int(rf));
  _setText('alldata-notice-obj', _int(obj));
  _setText('alldata-notice-pkg', _int(pkgN));
  _setText('method-focus-objs', _int(obj));
  _setText('method-run-objs', _int(obj));
  _setText('method-run-score', _fmtScore(ts));
  // Section 8a "Potential Score — Successor-Available Findings" panel mirrors these.
  _setText('pot-suc-count', _int(suc));
  _setText('pot-suc-of', _int(rf));
  _setText('pot-suc-pct', _pct(suc, rf));
  _setText('pot-reduction', '−' + _fmtScore(reduction));
  _setText('pot-reduction-pct', _pct(reduction, ts));
  _setText('pot-score', _fmtScore(pot));
  _setText('kpi-pb-p1', _int(p1)); _setText('kpi-pb-p2', _int(p2)); _setText('kpi-pb-p3', _int(p3));
  _setText('lvl-1-count', _int(lD)); _setText('lvl-2-count', _int(lC)); _setText('lvl-3-count', _int(lB));
  _setText('lvl-1-pct', _pct(lD, obj)); _setText('lvl-2-pct', _pct(lC, obj)); _setText('lvl-3-pct', _pct(lB, obj));
  _setText('lvl-total', _int(obj));
  // Fix-Once: savings from shared includes touching ANY matched package
  // (intersect — an approximation, not a per-subset re-run; see code note).
  var fo=0, incl=0, parents=0;
  INCL_XREF.forEach(function(x) {{
    var hit = false;
    for (var i=0; i<x.pk.length; i++) {{ if (matched[x.pk[i]]) {{ hit = true; break; }} }}
    if (hit) {{ fo += x.sv; incl++; parents += x.np; }}
  }});
  _setText('kpi-fixonce', _fmtScore(fo));
  _setText('kpi-incl', _int(incl));
  _setText('kpi-parents', _int(parents));
  _setText('kpi-adjusted', _fmtScore(ts - fo));
  // Fix-Once section summary sentence mirrors the tile (same intersect basis).
  _setText('incl-fixonce-savings', _fmtScore(fo));
  _setText('incl-total-score', _fmtScore(ts));
  _setText('incl-adjusted-score', _fmtScore(ts - fo));
  if (USAGE_ON) {{
    _setText('kpi-usage-pct', _pct0(au, mt) + '%');
    _setText('kpi-usage-active', _int(au));
    _setText('kpi-usage-matched', _int(mt));
    _setText('kpi-usage-matched2', _int(mt));
    _setText('kpi-usage-total', _int(obj));
    _setText('kpi-usage-matchpct', _pct0(mt, obj));
    _setText('kpi-usage-score', _fmtScore(asc));
    _setText('kpi-usage-scorepct', _pct0(asc, ts));
  }}
  return {{pkgN: pkgN, obj: obj, ts: ts, rf: rf}};
}}

// On-load self-check: empty-filter (all packages) recompute must equal the server
// headline numbers — proves the rollup is complete and additive.
function _pkgFilterSelfCheck() {{
  var ts=0,pot=0,rf=0,obj=0,p1=0,p2=0,p3=0,lsum=0,mt=0,au=0,asc=0,fo=0,suc=0;
  PKG_ROLLUP.forEach(function(r) {{
    ts+=r.sc; pot+=r.pot; rf+=r.rf; obj+=r.obj; p1+=r.p1; p2+=r.p2; p3+=r.p3;
    lsum+=r.lD+r.lC+r.lB; suc+=r.suc;
    if (USAGE_ON) {{ mt+=(r.mt||0); au+=(r.au||0); asc+=(r.asc||0); }}
  }});
  INCL_XREF.forEach(function(x) {{ fo += x.sv; }});
  function ck(name, got, exp) {{
    console.assert(got === exp, 'pkg-filter rollup mismatch: ' + name + ' got ' + got + ' expected ' + exp);
  }}
  ck('total_score', ts, KPI_SERVER.total_score);
  ck('potential_score', pot, KPI_SERVER.potential_score);
  ck('total_findings', rf, KPI_SERVER.total_findings);
  ck('suc_findings', suc, KPI_SERVER.suc_findings);
  ck('total_objs', obj, KPI_SERVER.total_objs);
  ck('level_sum', lsum, KPI_SERVER.total_objs);
  ck('p1', p1, KPI_SERVER.p1); ck('p2', p2, KPI_SERVER.p2); ck('p3', p3, KPI_SERVER.p3);
  ck('fix_once', fo, KPI_SERVER.fix_once_savings);
  if (USAGE_ON) {{
    ck('usage_matched', mt, KPI_SERVER.usage_matched);
    ck('usage_active', au, KPI_SERVER.usage_active);
    ck('active_score', asc, KPI_SERVER.active_score);
  }}
}}

// ── Referenced-SAP-object tables: exact per-package reduction ───────────────
// tbl-ref / tbl-alldata-ref (By Impact) and tbl-ref-suc (With Successor) are keyed
// by the referenced SAP object, whose impact sums across many custom packages — so
// they can't be reduced by hiding rows. Instead we re-sum each ref's impact over the
// matched packages only (REF_PKG contributions), drop refs that fall to zero, re-rank
// by the filtered impact, and re-render the tbody. This is exact. The original tbody
// HTML is snapshotted once so Clear restores it 1:1 (no rounding/format drift).
var _refTblSnapshot = {{}};   // tableId -> original tbody innerHTML

function _snapshotRefTbl(id) {{
  if (_refTblSnapshot[id] != null) return;
  var tbl = document.getElementById(id);
  var tb  = tbl && tbl.querySelector('tbody');
  if (tb) _refTblSnapshot[id] = tb.innerHTML;
}}
function _snapshotRefTbls() {{ ['tbl-ref','tbl-ref-suc','tbl-alldata-ref'].forEach(_snapshotRefTbl); }}
function _restoreRefTbl(id) {{
  var snap = _refTblSnapshot[id];
  if (snap == null) return;
  var tbl = document.getElementById(id);
  var tb  = tbl && tbl.querySelector('tbody');
  if (tb) tb.innerHTML = snap;
}}
function _restoreRefTbls() {{ ['tbl-ref','tbl-ref-suc','tbl-alldata-ref'].forEach(_restoreRefTbl); }}

function _refBar(w, green) {{
  return '<td><div class="mini-bar"><div class="mini-bar-fill" style="width:' + w +
         '%' + (green ? ';background:var(--sap-success)' : '') + '"></div></div></td>';
}}

// Rebuild a By-Impact table (tbl-ref / tbl-alldata-ref) for the matched packages.
function _rebuildRefImpact(id) {{
  var tbl = document.getElementById(id);
  var tb  = tbl && tbl.querySelector('tbody');
  if (!tb) return;
  var rows = [];
  REF_PKG.impact.forEach(function(ref) {{
    var sc = 0, obj = 0;
    for (var i = 0; i < ref.c.length; i++) {{
      var c = ref.c[i];                       // [pkgIdx, pts, nobj]
      if (_pkgMatch(REF_PKG.pkgs[c[0]])) {{ sc += c[1]; obj += c[2]; }}
    }}
    if (sc > 0) rows.push([ref.n, sc, obj]);
  }});
  rows.sort(function(a, b) {{ return b[1] - a[1] || (a[0] < b[0] ? -1 : 1); }});
  var lim = _showLimit(id), maxsc = rows.length ? rows[0][1] : 1, html = '';
  for (var i = 0; i < rows.length; i++) {{
    var r = rows[i], idx = i + 1, bw = Math.floor(r[1] / maxsc * 100);
    html += '<tr data-rowidx="' + idx + '"' + (idx > lim ? ' style="display:none"' : '') + '>' +
      '<td class="rank">' + idx + '</td>' +
      '<td class="mono">' + _esc(r[0]) + '</td>' +
      '<td class="num">' + r[2] + '</td>' +
      '<td class="num bold">' + _fmtScore(r[1]) + '</td>' +
      _refBar(bw, false) + '</tr>';
  }}
  tb.innerHTML = html;
  _setRowTotal(id, rows.length);
  if (id === 'tbl-alldata-ref') _setCountTag('alldata-ref-count', rows.length, ' objects');
}}

// Rebuild the With-Successor table (tbl-ref-suc) for the matched packages.
function _rebuildRefSuc(id) {{
  var tbl = document.getElementById(id);
  var tb  = tbl && tbl.querySelector('tbody');
  if (!tb) return;
  var rows = [];
  REF_PKG.suc.forEach(function(ref) {{
    var sc = 0, find = 0, obj = 0, pkg = 0;
    for (var i = 0; i < ref.c.length; i++) {{
      var c = ref.c[i];                       // [pkgIdx, pts, nfind, nobj]
      if (_pkgMatch(REF_PKG.pkgs[c[0]])) {{ sc += c[1]; find += c[2]; obj += c[3]; pkg++; }}
    }}
    if (sc > 0) rows.push([ref.n, sc, find, obj, pkg]);
  }});
  rows.sort(function(a, b) {{ return b[1] - a[1] || (a[0] < b[0] ? -1 : 1); }});
  var lim = _showLimit(id), maxsc = rows.length ? rows[0][1] : 1, html = '';
  for (var i = 0; i < rows.length; i++) {{
    var r = rows[i], idx = i + 1, bw = Math.floor(r[1] / maxsc * 100);
    var obj = r[3], pkg = r[4], color, title;
    if (obj <= 5 && pkg === 1) {{ color = 'var(--sap-success)'; title = 'Highly concentrated — few objects, single package'; }}
    else if (obj <= 10 && pkg <= 2) {{ color = 'var(--sap-warning)'; title = 'Moderately concentrated'; }}
    else {{ color = 'var(--sap-text-secondary)'; title = 'Spread across many objects / packages'; }}
    var conc = '<span title="' + title + '" style="color:' + color + ';font-weight:700;">' +
               obj + ' obj / ' + pkg + ' pkg</span>';
    html += '<tr data-rowidx="' + idx + '"' + (idx > lim ? ' style="display:none"' : '') + '>' +
      '<td class="rank">' + idx + '</td>' +
      '<td class="mono">' + _esc(r[0]) + '</td>' +
      '<td class="num">' + r[2] + '</td>' +
      '<td class="num bold">' + _fmtScore(r[1]) + '</td>' +
      '<td style="text-align:right;">' + conc + '</td>' +
      _refBar(bw, true) + '</tr>';
  }}
  tb.innerHTML = html;
  _setRowTotal(id, rows.length);
}}
function _rebuildRefTbls() {{
  _rebuildRefImpact('tbl-ref');
  _rebuildRefImpact('tbl-alldata-ref');
  _rebuildRefSuc('tbl-ref-suc');
}}

// ── Obj-upgrade transition summary: exact per-package reduction ─────────────
// tbl-obj-upgrade-summary has one row per level transition; each row aggregates
// objects across many packages, so it can't be reduced by hiding on a package
// column. Instead re-sum each row's object count + combined score over the matched
// packages (UPG_SUMMARY[tab_key]), update the two number cells, and hide rows that
// fall to zero. The badge/onclick markup stays intact; Clear restores originals.
var _upgSnapshot = null;   // [{{key, cnt, score, display}}] captured pre-filter
function _rebuildUpgSummary() {{
  var tbl = document.getElementById('tbl-obj-upgrade-summary');
  var tb  = tbl && tbl.querySelector('tbody');
  if (!tb) return;
  var trs = tb.querySelectorAll('tr[data-upgkey]');
  if (_upgSnapshot == null) {{
    _upgSnapshot = [];
    trs.forEach(function(tr) {{
      _upgSnapshot.push({{ tr: tr,
        c1: tr.cells[1] ? tr.cells[1].innerHTML : '',
        c2: tr.cells[2] ? tr.cells[2].innerHTML : '',
        display: tr.style.display }});
    }});
  }}
  if (!_pkgFilterOn()) {{
    _upgSnapshot.forEach(function(s) {{
      if (s.tr.cells[1]) s.tr.cells[1].innerHTML = s.c1;
      if (s.tr.cells[2]) s.tr.cells[2].innerHTML = s.c2;
      s.tr.style.display = s.display;
    }});
    _setRowTotal('tbl-obj-upgrade-summary', 0);   // restore "All N" transition label
    return;
  }}
  var vis = 0;
  trs.forEach(function(tr) {{
    var key = tr.getAttribute('data-upgkey');
    var contribs = UPG_SUMMARY[key] || [];
    var cnt = 0, sc = 0;
    for (var i = 0; i < contribs.length; i++) {{
      if (_pkgMatch(contribs[i][0])) {{ cnt += contribs[i][1]; sc += contribs[i][2]; }}
    }}
    if (cnt === 0) {{ tr.style.display = 'none'; return; }}
    vis++;
    tr.style.display = '';
    if (tr.cells[1]) tr.cells[1].textContent = _int(cnt);
    if (tr.cells[2]) tr.cells[2].textContent = _fmtScore(sc);
  }});
  _setRowTotal('tbl-obj-upgrade-summary', vis);   // visible transition rows -> "All N"
}}

// ── Fix-Once shared-includes table: reduce by package membership ────────────
// tbl-incl-xref rows are shared includes whose savings are inherently cross-package,
// so we don't re-sum (that's the documented Fix-Once intersect limitation). We show
// only includes touching a matched package. INCL_ROW_PKGS[rowidx-1] holds each row's
// parent packages in the same savings-descending order the rows are rendered.
function _rebuildInclXref() {{
  var tbl = document.getElementById('tbl-incl-xref');
  var tb  = tbl && tbl.querySelector('tbody');
  if (!tb) return;
  var trs = tb.querySelectorAll('tr[data-rowidx]');
  var lim = _showLimit('tbl-incl-xref'), shown = 0;
  var visible = {{}};
  trs.forEach(function(tr) {{
    var idx = parseInt(tr.dataset.rowidx, 10);
    var pkgs = INCL_ROW_PKGS[idx - 1] || [];
    var match = !_pkgFilterOn();
    for (var i = 0; i < pkgs.length; i++) {{ if (_pkgMatch(pkgs[i])) {{ match = true; break; }} }}
    if (!match) {{ tr.style.display = 'none'; return; }}
    shown++;
    tr.style.display = (shown <= lim) ? '' : 'none';
    if (shown <= lim) visible[idx] = true;
  }});
  document.querySelectorAll('.incl-detail-panel').forEach(function(panel) {{
    if (!visible[panel.dataset.inclidx]) panel.style.display = 'none';
  }});
  _setCountTag('incl-xref-count', shown, ' shared includes');   // matched includes
  _setRowTotal('tbl-incl-xref', shown);                         // matched -> "Max (N)" label
}}

// Recompute the upgrade-candidate count badges (nav tab-counts, section count-tags,
// and per-transition sub-tab badges) for the matched subset. Fully recomputable from
// UPG_SUMMARY + the panel data-pkg attrs, so calling it with no filter restores totals.
function _recomputeUpgradeCounts() {{
  var objTotal = 0;
  Object.keys(UPG_SUMMARY).forEach(function(key) {{
    var c = 0, contribs = UPG_SUMMARY[key];
    for (var i = 0; i < contribs.length; i++) {{ if (_pkgMatch(contribs[i][0])) c += contribs[i][1]; }}
    objTotal += c;
    var btn = document.getElementById('btn-' + key);
    var badge = btn && btn.querySelector('.upgrade-count-badge');
    if (badge) badge.textContent = c;
  }});
  _setText('upg-obj-count-dash', _int(objTotal) + ' objects');
  _setText('upg-obj-count-tab',  _int(objTotal) + ' objects');
  _setText('tabcount-obj-upgrades', _int(objTotal));

  var pkgTotal = 0;
  document.querySelectorAll('.upgrade-pkg-panel[data-pkgidx]').forEach(function(p) {{
    if (_pkgMatch(p.getAttribute('data-pkg') || '')) pkgTotal++;
  }});
  _setText('upg-pkg-count-dash', _int(pkgTotal) + ' packages');
  _setText('upg-pkg-count-tab',  _int(pkgTotal) + ' packages');
  _setText('tabcount-pkg-upgrades', _int(pkgTotal));
  _setRowTotal('upgrade-pkg', pkgTotal);   // matched panels -> "All N" label (restores on clear)
}}

// Level D tab: recount matched objects per category (package col = 3) and update the
// 3 KPI cards, 3 sub-tab badges, the header count-tag and the main tab-count. With no
// filter active _pkgMatch() is true for all rows, so counts restore to server totals.
function _recomputeLevelDCounts() {{
  var cats = [['tbl-ld-without', 'ld-kpi-without', 'ld-badge-without'],
              ['tbl-ld-readsuc', 'ld-kpi-readsuc', 'ld-badge-readsuc'],
              ['tbl-ld-withsuc', 'ld-kpi-withsuc', 'ld-badge-withsuc']];
  var total = 0;
  cats.forEach(function(c) {{
    var tbl = document.getElementById(c[0]);
    var n = 0;
    if (tbl) {{
      tbl.querySelectorAll('tbody tr[data-rowidx]').forEach(function(tr) {{
        var cell = tr.cells[3];
        if (_pkgMatch(cell ? cell.textContent : '')) n++;
      }});
    }}
    total += n;
    _setText(c[1], _int(n));
    _setText(c[2], _int(n));
  }});
  _setText('tabcount-level-d', _int(total));
  _setText('ld-count', _int(total) + ' objects');
}}

// ── Orchestrator ───────────────────────────────────────────────────────────
function applyPkgFilter(raw) {{
  if (_pkgDebounce) clearTimeout(_pkgDebounce);
  _pkgDebounce = setTimeout(function() {{ _doPkgFilter(raw); }}, 150);
}}
function _doPkgFilter(raw) {{
  _snapshotKpis();
  _snapshotRefTbls();
  clearRefSearch();
  var trimmed = (raw || '').trim();
  _pkgFilterActive = trimmed ? _pkgPatternToRegex(trimmed) : null;
  document.body.classList.toggle('pkg-filter-active', _pkgFilterOn());

  PKG_TABLE_IDS.forEach(function(id) {{ _applyRowVisibility(id); }});
  document.querySelectorAll('table[id^="uptbl-"]').forEach(function(t) {{ _applyRowVisibility(t.id); }});
  _applyChartVisibility();
  _applyUpgradePanelVisibility();
  _rebuildUpgSummary();
  _rebuildInclXref();
  _recomputeUpgradeCounts();
  _recomputeLevelDCounts();

  var status = document.getElementById('pkgFilterStatus');
  if (!_pkgFilterOn()) {{
    _restoreKpis();
    _restoreRefTbls();
    _setRowTotal('tbl-ref', 0); _setRowTotal('tbl-ref-suc', 0);   // restore originals
    _setRowTotal('tbl-alldata-ref', 0);                           // restore "Max (N)" label
    _setCountTag('alldata-ref-count', 0, ' objects');             // restore original
    if (status) {{ status.className = 'ref-search-status'; status.innerHTML = ''; }}
    _setPkgBanner(null, null);
    return;
  }}
  _rebuildRefTbls();
  var sums = _recomputeKpis();
  if (status) {{
    if (sums.pkgN === 0) {{
      status.className = 'ref-search-status pkg-nomatch';
      status.innerHTML = trimmed
        ? ('No package matches “<b>' + _esc(trimmed) + '</b>”' + (_pkgExactMode ? ' (exact)' : '') + '.')
        : 'No packages remain after exclusions.';
    }} else {{
      status.className = 'ref-search-status';
      var head = trimmed
        ? ('Filter “<b>' + _esc(trimmed) + '</b>”' + (_pkgExactMode ? ' (exact)' : ''))
        : ('Excluding <b>' + _int(_pkgExcludeN) + '</b> package' + (_pkgExcludeN === 1 ? '' : 's'));
      var excl = (trimmed && _pkgExcludeN)
        ? (' · excluding <b>' + _int(_pkgExcludeN) + '</b>') : '';
      status.innerHTML = head + excl + ' — <b>' + _int(sums.pkgN) +
        '</b> of ' + _int(KPI_SERVER.pkg_count) + ' packages, <b>' + _int(sums.obj) +
        '</b> objects, score <b>' + _fmtScore(sums.ts) + '</b>, ' + _int(sums.rf) + ' findings.';
    }}
  }}
  _setPkgBanner(trimmed, sums);
}}
// Global cross-tab indicator: mirrors the Dashboard status line so users on Pkg
// Upgrades / Obj Upgrades / All Data can see the data is a filtered subset.
function _setPkgBanner(trimmed, sums) {{
  var banner = document.getElementById('pkgFilterBanner');
  var text   = document.getElementById('pkgFilterBannerText');
  if (!banner) return;
  if (!_pkgFilterOn()) {{ banner.style.display = 'none'; banner.classList.remove('pkg-nomatch'); return; }}
  banner.style.display = '';
  if (sums && sums.pkgN === 0) {{
    banner.classList.add('pkg-nomatch');
    if (text) text.innerHTML = trimmed
      ? ('Package filter active — no package matches “<b>' + _esc(trimmed) + '</b>”' + (_pkgExactMode ? ' (exact)' : '') + '. All views empty.')
      : 'Package filter active — no packages remain after exclusions. All views empty.';
  }} else {{
    banner.classList.remove('pkg-nomatch');
    var head = trimmed
      ? ('“<b>' + _esc(trimmed) + '</b>”' + (_pkgExactMode ? ' (exact)' : ''))
      : ('excluding <b>' + _int(_pkgExcludeN) + '</b> package' + (_pkgExcludeN === 1 ? '' : 's'));
    var excl = (trimmed && _pkgExcludeN) ? (' · excluding <b>' + _int(_pkgExcludeN) + '</b>') : '';
    if (text) text.innerHTML = 'Package filter active: ' + head + excl + ' — showing <b>' +
      _int(sums.pkgN) + '</b> of ' + _int(KPI_SERVER.pkg_count) + ' packages, <b>' +
      _int(sums.obj) + '</b> objects, score <b>' + _fmtScore(sums.ts) + '</b>. All tabs reflect this subset.';
  }}
}}
function clearPkgFilter() {{
  var box = document.getElementById('pkgFilter');
  if (box) box.value = '';
  if (_pkgDebounce) {{ clearTimeout(_pkgDebounce); _pkgDebounce = null; }}
  _pkgExactMode = false;
  var ex = document.getElementById('pkgExact'); if (ex) ex.checked = false;
  _pkgExclude = {{}}; _pkgExcludeN = 0;
  document.querySelectorAll('#pkgExclList input[type=checkbox]').forEach(function(cb) {{ cb.checked = false; }});
  _updateExcludeBadge();
  _doPkgFilter('');
}}

// ── Exact-match toggle + Exclude-packages multiselect ─────────────────────
function _onExactToggle() {{
  var ex = document.getElementById('pkgExact');
  _pkgExactMode = !!(ex && ex.checked);
  var box = document.getElementById('pkgFilter');
  _doPkgFilter(box ? box.value : '');
}}
var _pkgExcludeBuilt = false;
function _buildExcludeList() {{
  if (_pkgExcludeBuilt) return;
  var list = document.getElementById('pkgExclList');
  if (!list) return;
  var names = PKG_ROLLUP.map(function(r) {{ return r.n; }})
    .filter(function(n) {{ return n != null && n !== ''; }});
  names = names.filter(function(n, i) {{ return names.indexOf(n) === i; }});   // de-dupe
  names.sort(function(a, b) {{
    var ua = a.toUpperCase(), ub = b.toUpperCase();
    return ua < ub ? -1 : (ua > ub ? 1 : 0);
  }});
  var html = '';
  names.forEach(function(n) {{
    html += '<label class="pkg-excl-item"><input type="checkbox" value="' + _esc(n) +
      '" onchange="_onExcludeToggle(this)"> <span>' + _esc(n) + '</span></label>';
  }});
  list.innerHTML = html;
  _pkgExcludeBuilt = true;
}}
function _toggleExcludePanel(ev) {{
  if (ev) ev.stopPropagation();
  var panel = document.getElementById('pkgExclPanel');
  if (!panel) return;
  _buildExcludeList();
  var open = !(panel.style.display === 'block');
  panel.style.display = open ? 'block' : 'none';
  if (open) {{ var s = document.getElementById('pkgExclSearch'); if (s) s.focus(); }}
}}
function _onExcludeToggle(cb) {{
  var nm = cb.value;
  if (cb.checked) {{ if (!_pkgExclude[nm]) {{ _pkgExclude[nm] = true; _pkgExcludeN++; }} }}
  else {{ if (_pkgExclude[nm]) {{ delete _pkgExclude[nm]; _pkgExcludeN--; }} }}
  _updateExcludeBadge();
  var box = document.getElementById('pkgFilter');
  _doPkgFilter(box ? box.value : '');
}}
function _updateExcludeBadge() {{
  var b = document.getElementById('pkgExclBadge');
  if (!b) return;
  if (_pkgExcludeN > 0) {{ b.style.display = ''; b.textContent = _int(_pkgExcludeN); }}
  else {{ b.style.display = 'none'; b.textContent = ''; }}
}}
function _filterExcludeList(q) {{
  q = (q || '').trim().toUpperCase();
  document.querySelectorAll('#pkgExclList .pkg-excl-item').forEach(function(it) {{
    var cb = it.querySelector('input');
    var nm = (cb ? cb.value : '').toUpperCase();
    it.style.display = (!q || nm.indexOf(q) !== -1) ? '' : 'none';
  }});
}}
document.addEventListener('click', function(e) {{
  var panel = document.getElementById('pkgExclPanel');
  var wrap  = document.getElementById('pkgExclWrap');
  if (panel && wrap && panel.style.display === 'block' && !wrap.contains(e.target)) {{
    panel.style.display = 'none';
  }}
}});

// ── Referenced-object search (Tab 1) ──────────────────────────────────────
// Full index of every referenced SAP object, including those past the render cap.
var REF_INDEX = {ref_search_index};
var REF_RENDER_CAP = {len(agg["ref_impact"])};

function _refSearchTable(tableId, q) {{
  // Reveal + highlight matching rows in one table; returns count of visible matches.
  var tbl = document.getElementById(tableId);
  if (!tbl) return 0;
  var hits = 0;
  tbl.querySelectorAll('tbody tr[data-rowidx]').forEach(function(tr) {{
    var cell = tr.querySelector('td.mono');
    var name = cell ? cell.textContent.trim().toUpperCase() : '';
    var match = q && name.indexOf(q) !== -1;
    if (!q) {{
      tr.classList.remove('ref-search-hit');
      // restore the Show-dropdown limit
      var sel = document.querySelector('.rowcount-select[data-table="' + tableId + '"]');
      var lim = sel ? parseInt(sel.value, 10) : 10;
      tr.style.display = (parseInt(tr.dataset.rowidx, 10) <= lim) ? '' : 'none';
    }} else if (match) {{
      tr.style.display = '';            // reveal even if past the Show cap
      tr.classList.add('ref-search-hit');
      hits++;
    }} else {{
      tr.style.display = 'none';
      tr.classList.remove('ref-search-hit');
    }}
  }});
  return hits;
}}

function applyRefSearch(raw) {{
  var q = (raw || '').trim().toUpperCase();
  var status = document.getElementById('refSearchStatus');
  if (!q) {{ clearRefSearch(); return; }}

  var visImpact = _refSearchTable('tbl-ref', q);
  var visSuc    = _refSearchTable('tbl-ref-suc', q);

  // Consult the full index for anything matching (covers rows past the render cap).
  var idxHits = REF_INDEX.filter(function(r) {{ return r.n.toUpperCase().indexOf(q) !== -1; }});
  idxHits.sort(function(a, b) {{ return a.rank - b.rank; }});

  if (idxHits.length === 0) {{
    status.innerHTML = 'No referenced SAP object matches “<b>' + raw + '</b>”.';
    return;
  }}
  var lines = [];
  lines.push('Found <b>' + idxHits.length + '</b> matching referenced object' + (idxHits.length > 1 ? 's' : '') + ':');
  idxHits.slice(0, 8).forEach(function(r) {{
    var where = r.suc ? ' — also in “with Successor” list' : '';
    var shown = (r.rank <= REF_RENDER_CAP) ? 'shown below (impact rank #' + r.rank + ')'
                                           : 'rank #' + r.rank + ' — beyond the on-page limit, see the <b>All Data</b> tab';
    lines.push('• <b>' + r.n + '</b> — impact ' + r.score.toLocaleString() + ', ' + shown + where);
  }});
  if (idxHits.length > 8) lines.push('…and ' + (idxHits.length - 8) + ' more.');
  if (visImpact + visSuc > 0) {{
    lines.push('<span style="color:var(--sap-success);">' + (visImpact + visSuc) + ' matching row(s) highlighted below.</span>');
  }}
  status.innerHTML = lines.join('<br/>');
}}

function clearRefSearch() {{
  var box = document.getElementById('refSearch');
  if (box) box.value = '';
  _refSearchTable('tbl-ref', '');
  _refSearchTable('tbl-ref-suc', '');
  var status = document.getElementById('refSearchStatus');
  if (status) status.innerHTML = '';
}}

function toggleDetail(id) {{
  var panel = document.getElementById(id);
  panel.classList.toggle('open');
  var btn = document.getElementById('btn-' + id);
  if (btn) {{
    btn.textContent = panel.classList.contains('open')
      ? btn.textContent.replace('Show', 'Hide')
      : btn.textContent.replace('Hide', 'Show');
  }}
}}

// Include cross-reference: toggle detail panel on row click
function toggleInclDetail(panelId) {{
  var panel = document.getElementById(panelId);
  if (!panel) return;
  panel.style.display = (panel.style.display === 'none') ? 'block' : 'none';
}}

// Include cross-reference: expand/collapse ALL detail panels
var _inclAllExpanded = false;
function toggleAllInclDetails() {{
  _inclAllExpanded = !_inclAllExpanded;
  var panels = document.querySelectorAll('.incl-detail-panel');
  panels.forEach(function(p) {{
    var row = document.querySelector('#tbl-incl-xref tr[data-rowidx="' + p.dataset.inclidx + '"]');
    p.style.display = _inclAllExpanded && row && row.style.display !== 'none' ? 'block' : 'none';
  }});
  var btn = document.getElementById('btn-incl-expand-all');
  if (btn) btn.textContent = _inclAllExpanded ? 'Collapse All Parents' : 'Expand All Parents';
}}

// Include cross-reference: export to Excel with parent details
function exportInclXrefToExcel() {{
  if (typeof XLSX === 'undefined') {{
    alert('The Excel library could not be loaded (no internet connection?). '
        + 'Please connect to the internet and reload the dashboard.');
    return;
  }}
  var aoa = [];
  // Sheet 1: Summary table
  aoa.push(['#', 'Include Name', 'Parents', 'Packages', 'Unique Issues',
            'Score (1x)', 'Inflated (Nx)', 'Fix-Once Savings', 'Savings %']);
  var tbl = document.getElementById('tbl-incl-xref');
  if (tbl) {{
    tbl.querySelectorAll('tbody tr[data-rowidx]').forEach(function(tr) {{
      if (tr.style.display === 'none') return;
      var row = [];
      tr.querySelectorAll('td').forEach(function(td, idx) {{
        var txt = td.textContent.replace(/\\s+/g, ' ').trim();
        if (idx >= 2 && idx <= 7) {{
          var num = parseFloat(txt.replace(/,/g, '').replace('%', '').replace('(','').replace(')',''));
          if (!isNaN(num)) {{ row.push(num); return; }}
        }}
        row.push(txt);
      }});
      aoa.push(row);
    }});
  }}
  var ws1 = XLSX.utils.aoa_to_sheet(aoa);
  var wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws1, 'Include Summary');

  // Sheet 2: Parent details (one row per include-parent combination)
  var aoa2 = [['Include Name', 'Parent Type', 'Parent Object', 'Package', 'Level', 'Parent Total Score']];
  var panels = document.querySelectorAll('.incl-detail-panel');
  panels.forEach(function(panel) {{
    var row = document.querySelector('#tbl-incl-xref tr[data-rowidx="' + panel.dataset.inclidx + '"]');
    if (!row || row.style.display === 'none') return;
    var title = panel.querySelector('code');
    var inclName = title ? title.textContent.trim() : '?';
    panel.querySelectorAll('tbody tr').forEach(function(tr) {{
      var cells = tr.querySelectorAll('td');
      if (cells.length >= 5) {{
        var pType = cells[0].textContent.trim();
        var pName = cells[1].textContent.trim();
        var pkg   = cells[2].textContent.trim();
        var level = cells[3].textContent.trim();
        var score = parseFloat(cells[4].textContent.replace(/,/g, '').trim()) || 0;
        aoa2.push([inclName, pType, pName, pkg, level, score]);
      }}
    }});
  }});
  var ws2 = XLSX.utils.aoa_to_sheet(aoa2);
  XLSX.utils.book_append_sheet(wb, ws2, 'Include Parents');

  var wbout = XLSX.write(wb, {{bookType: 'xlsx', type: 'array'}});
  var blob = new Blob([wbout], {{
    type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
  }});
  saveBlob(blob, 'include-cross-reference.xlsx');
}}
</script>

<script>
var _pkgChart = null;
var _pkgAll = {{
  labels: {pkg_labels},
  p1: {pkg_p1},
  p2: {pkg_p2},
  p3: {pkg_p3}
}};

function applyChartCount(n) {{
  _applyChartVisibility();
}}

// Reslice the chart to the first N packages that match the active package filter.
// All packages are available; the dropdown caps displayed bars after filtering.
function _applyChartVisibility() {{
  if (!_pkgChart) return;
  var sel = document.getElementById('pkgChartCount');
  var n = sel ? parseInt(sel.value, 10) : 10;
  if (isNaN(n)) n = 10;
  var L=[], A=[], B=[], C=[], count=0;
  for (var i=0; i<_pkgAll.labels.length && count<n; i++) {{
    if (typeof _pkgMatch === 'function' && !_pkgMatch(_pkgAll.labels[i])) continue;
    L.push(_pkgAll.labels[i]); A.push(_pkgAll.p1[i]); B.push(_pkgAll.p2[i]); C.push(_pkgAll.p3[i]);
    count++;
  }}
  _pkgChart.data.labels = L;
  _pkgChart.data.datasets[0].data = A;
  _pkgChart.data.datasets[1].data = B;
  _pkgChart.data.datasets[2].data = C;
  _pkgChart.update();
  // Caption "of M shown": M = packages available to the chart (capped at CHART_MAX),
  // narrowed to the matched subset while a filter is active.
  var cap = document.getElementById('pkgchart-total');
  if (cap) {{
    var avail = _pkgAll.labels.length;
    if (_pkgFilterOn()) {{
      avail = 0;
      for (var j=0; j<_pkgAll.labels.length; j++) {{
        if (typeof _pkgMatch !== 'function' || _pkgMatch(_pkgAll.labels[j])) avail++;
      }}
    }}
    cap.textContent = _int(avail);
  }}
}}

(function() {{
  try {{
  const N = 10;  // default number of packages shown
  const labels  = _pkgAll.labels.slice(0, N);
  const p1Data  = _pkgAll.p1.slice(0, N);
  const p2Data  = _pkgAll.p2.slice(0, N);
  const p3Data  = _pkgAll.p3.slice(0, N);

  const ctx = document.getElementById('pkgChart').getContext('2d');
  _pkgChart = new Chart(ctx, {{
    type: 'bar',
    data: {{
      labels: labels,
      datasets: [
        {{ label: 'P1 Error (×10)', data: p1Data, backgroundColor: '#bb0000', stack: 'stack' }},
        {{ label: 'P2 Warning (×5)', data: p2Data, backgroundColor: '#e76500', stack: 'stack' }},
        {{ label: 'P3 Info (×1)',    data: p3Data, backgroundColor: '#0070f2', stack: 'stack' }},
      ]
    }},
    options: {{
      responsive: true,
      maintainAspectRatio: false,
      plugins: {{
        legend: {{ position: 'top', labels: {{ font: {{ family: '"72", Arial, sans-serif', size: 12 }} }} }},
        tooltip: {{
          callbacks: {{
            footer: function(items) {{
              return 'Total score: ' + items.reduce((s, i) => s + i.raw, 0).toLocaleString();
            }}
          }}
        }}
      }},
      scales: {{
        x: {{ stacked: true, grid: {{ display: false }}, ticks: {{ font: {{ family: '"72", Arial, sans-serif', size: 11 }} }} }},
        y: {{
          stacked: true,
          ticks: {{ font: {{ family: '"72", Arial, sans-serif', size: 11 }}, callback: v => v.toLocaleString() }},
          title: {{ display: true, text: 'Technical Debt Score', font: {{ family: '"72", Arial, sans-serif', size: 12 }} }}
        }}
      }}
    }}
  }});
  }} catch(e) {{
    var el = document.getElementById('pkgChart');
    if (el) {{ el.parentNode.innerHTML = '<p style="text-align:center;padding:2rem;color:#6a6d70;">Chart could not be loaded. Make sure Chart.js CDN is accessible (requires internet) or reload the page.</p>'; }}
    console.warn('Chart.js init failed:', e);
  }}
}})();
</script>
</body>
</html>"""

    return html


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Generate a Clean Core ATC assessment HTML dashboard from an ATC findings ZIP."
    )
    parser.add_argument("zip_path", help="Path to the ATC findings ZIP file.")
    parser.add_argument("--out", default="atc_dashboard.html",
                        help="Output HTML file path (default: atc_dashboard.html).")
    parser.add_argument("--top", type=int, default=10,
                        help="Reserved for future use (default: 10). The HTML dashboard lists "
                             "are fully rendered and controlled by in-page dropdowns.")
    parser.add_argument("--object-set", choices=["rise", "broad"], default="rise",
                        help="Object-type set used for all KPI calculations. 'rise' (default) is "
                             "the SAP Note 3761018 set aligned with the RISE with SAP Methodology "
                             "Dashboard. 'broad' is an exploratory alternative (adds TABL, DTEL, ENHS, "
                             "ENHX; drops BDEF, SXCI) that is NOT aligned with the RISE Dashboard.")
    parser.add_argument("--usage", default=None,
                        help="Optional: path to an AGSCCL_OBJECT production-usage export "
                             "(XLSX, a ZIP containing an XLSX, or a pre-converted CSV). Enriches "
                             "objects with execution-frequency context. Does NOT change any KPI "
                             "score or the level distribution.")
    args = parser.parse_args()

    global FOCUS_OBJECT_TYPES, LEVEL_A_CAPABLE_TYPES
    FOCUS_OBJECT_TYPES = FOCUS_OBJECT_TYPES_BROAD if args.object_set == "broad" else FOCUS_OBJECT_TYPES_RISE
    LEVEL_A_CAPABLE_TYPES = LEVEL_A_CAPABLE_BROAD if args.object_set == "broad" else LEVEL_A_CAPABLE_RISE
    if args.object_set == "broad":
        print("WARNING: --object-set broad is NOT aligned with the RISE with SAP Methodology "
              "Dashboard. KPI scores and level distribution will differ from the official "
              "dashboard. Use the default (rise) for RISE-aligned results.", file=sys.stderr)

    zip_path = Path(args.zip_path)
    if not zip_path.exists():
        print(f"Error: file not found: {zip_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Parsing {zip_path.name}...")
    try:
        settings, findings, excluded, incl_xref = parse_zip(str(zip_path))
    except (ValueError, zipfile.BadZipFile, ET.ParseError, OSError) as e:
        print(f"Error: cannot read ATC export {zip_path.name}: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"  In-scope findings : {len(findings):,}")
    print(f"  Excluded findings : {excluded:,}")
    print(f"  Shared includes   : {len(incl_xref):,}")

    print("Loading Cloudification Repository data...")
    released_lookup, classic_lookup, cr_detail = load_cr_lookup()
    print(f"  Released objects  : {len(released_lookup):,}")
    print(f"  Classic API objects: {len(classic_lookup):,}")
    cr_meta = load_cr_metadata()

    # Optional: parse production usage data (enrichment only).
    usage_lookup = {}
    if args.usage:
        usage_file = Path(args.usage)
        if not usage_file.exists():
            print(f"  Warning: usage file not found: {usage_file}", file=sys.stderr)
        else:
            print(f"Parsing production usage data ({usage_file.name})...")
            try:
                usage_lookup = parse_usage_data(str(usage_file))
            except (ValueError, zipfile.BadZipFile, ET.ParseError, OSError) as e:
                print(f"  Warning: cannot read production usage export: {e}", file=sys.stderr)
            print(f"  Usage entries loaded: {len(usage_lookup):,}")

    print("Calculating scores...")
    agg = aggregate(findings, released_lookup, classic_lookup, cr_detail)
    agg["object_set"] = args.object_set

    # Fix-Once Leverage: additive, derived metric. The headline total/potential score
    # and the level distribution are NOT affected — this only reports how much of the
    # existing debt is inflated by includes shared across multiple parent objects.
    agg["incl_xref"] = incl_xref
    total_fix_once_savings = sum(x["savings"] for x in incl_xref.values())
    agg["fix_once_savings"] = total_fix_once_savings
    agg["adjusted_score"] = agg["total_score"] - total_fix_once_savings

    # Enrich objects with usage data (purely additive — scores already computed above).
    if usage_lookup:
        matched = active = unknown_count = 0
        for o in agg["objects"]:
            key = (o["name"], o["type"])
            usage = usage_lookup.get(key)
            if usage:
                o["exec_freq"] = usage["exec_freq"]
                o["last_used"] = usage["last_used"]
                o["code_origin"] = usage["code_origin"]
                o["usage_band"] = _usage_label(usage["exec_freq"], usage["last_used"])
                matched += 1
                if usage["exec_freq"] > 0:
                    active += 1
                elif not usage["last_used"]:
                    unknown_count += 1
            else:
                o["exec_freq"] = None
                o["last_used"] = ""
                o["code_origin"] = ""
                o["usage_band"] = "N/A" if o["type"] in _TRACKABLE_TYPES else "N/T"
        agg["usage_available"] = True
        agg["usage_matched"] = matched
        agg["usage_active"] = active
        agg["usage_unknown"] = unknown_count
        agg["usage_total"] = len(usage_lookup)
        print(f"  Usage matched     : {matched:,} / {len(agg['objects']):,} objects")
        print(f"  Actively used     : {active:,} objects")
    else:
        agg["usage_available"] = False

    print(f"  Total score       : {agg['total_score']:,}")
    print(f"  Potential score   : {agg['potential_score']:,}")
    print(f"  Objects           : {len(agg['objects']):,}")
    print(f"  Packages          : {len(agg['packages']):,}")

    print("Generating HTML dashboard...")
    html = generate_html(settings, agg, cr_meta, excluded, args.top, zip_path.name)
    out_path = Path(args.out)
    out_path.write_text(html, encoding="utf-8")
    print(f"  HTML written to: {out_path.resolve()}")

    print(f"\nDone.")


if __name__ == "__main__":
    main()
