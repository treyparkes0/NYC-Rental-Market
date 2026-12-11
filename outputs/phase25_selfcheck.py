"""Phase 2.5 close-out self-check. Run from the project root."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "data" / "processed" / "listings_combined.csv"
SNAPSHOT = ROOT / "outputs" / "tables" / "phase25_raw_file_snapshot_before.csv"
STREETEASY_OUT = ROOT / "data" / "external" / "streeteasy_median_asking_rent_2026_11.csv"
DUP_LOG = ROOT / "outputs" / "tables" / "cross_source_duplicates_removed.csv"

checks = []


def record(ok: bool, name: str, detail: str) -> None:
    label = "PASS" if ok else "FAIL"
    print(label, name, detail)
    checks.append({"check": name, "result": label, "detail": detail})


def notebook_outputs(name: str) -> str:
    nb = json.loads((ROOT / "notebooks" / name).read_text(encoding="utf-8"))
    text = ""
    for cell in nb["cells"]:
        for out in cell.get("outputs", []):
            if out.get("output_type") == "stream":
                text = text + "".join(out.get("text", []))
    return text


def main() -> int:
    nb_04b = json.loads((ROOT / "notebooks" / "04b_new_data_cleaning.ipynb").read_text(encoding="utf-8"))
    gate_output = ""
    for cell in nb_04b["cells"]:
        src = "".join(cell.get("source", []))
        if "gate_say" not in src:
            continue
        for out in cell.get("outputs", []):
            if out.get("output_type") == "stream":
                gate_output = gate_output + "".join(out.get("text", []))
    record("READY FOR PHASE 3" in gate_output, "1 READY FOR PHASE 3 gate", "printed" if "READY FOR PHASE 3" in gate_output else "not printed")

    banned_patterns = [
        (r"\bwhile\b", "while"),
        (r"\bbreak\b", "break"),
        (r"\bset\s*\(", "set()"),
        (r"\bglobal\b", "global"),
        (r"(?<![A-Za-z0-9_])requests(?![A-Za-z0-9_])", "requests"),
        (r"\bimport\s+json\b|\bjson\.", "json"),
        (r"with\s+urlopen", "with urlopen"),
        (r"\bimportlib\b", "importlib"),
        (r"(?<![A-Za-z0-9_])ast(?![A-Za-z0-9_])", "ast"),
        (r"\bexec\s*\(", "exec"),
        (r"(?<![A-Za-z0-9_])f['\"]", "f-string"),
    ]
    banned_hits = 0
    for notebook_path in sorted((ROOT / "notebooks").glob("*.ipynb")):
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        for cell in notebook["cells"]:
            if cell.get("cell_type") != "code":
                continue
            src = "".join(cell.get("source", []))
            for pat, name in banned_patterns:
                if re.search(pat, src):
                    banned_hits = banned_hits + 1
                    print("BANNED", notebook_path.name, name)
                    for line in src.splitlines():
                        if re.search(pat, line):
                            print(" ", line.strip()[:140])
                            break
    record(banned_hits == 0, "2 zero banned notebook tokens", "hits " + str(banned_hits))

    token = "j" + "sessionid="
    path_needle = "C:" + "\\" + "Users"
    token_hits = 0
    path_hits = 0
    tracked = subprocess.run(
        ["git", "ls-files"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    for line in (tracked.stdout or "").splitlines():
        rel = line.strip().replace("\\", "/")
        if rel == "" or rel.startswith("data/raw/"):
            continue
        path = ROOT / rel
        if path.is_file() == False:
            continue
        try:
            if path.suffix.lower() == ".ipynb":
                notebook = json.loads(path.read_text(encoding="utf-8"))
                text = ""
                for cell in notebook["cells"]:
                    text = text + "".join(cell.get("source", []))
            else:
                text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError, json.JSONDecodeError):
            continue
        if token in text.lower():
            token_hits = token_hits + 1
            print("TOKEN", rel)
        if path_needle in text:
            path_hits = path_hits + 1
            print("PATH", rel)
    record(
        token_hits == 0 and path_hits == 0,
        "3 no session-id tokens or absolute user paths",
        "token " + str(token_hits) + " path " + str(path_hits),
    )

    gate = pd.read_csv(OUT_PATH, low_memory=False)
    unique_ok = int(gate["listing_id"].duplicated().sum()) == 0
    main_yes = gate[gate["in_main_model"] == "yes"]
    beds_ok = int(main_yes["bedrooms"].isna().sum()) == 0
    record(
        unique_ok and beds_ok,
        "4 listing_id unique and main-model bedrooms present",
        "dupes "
        + str(int(gate["listing_id"].duplicated().sum()))
        + " missing beds "
        + str(int(main_yes["bedrooms"].isna().sum())),
    )

    t5 = (ROOT / "notebooks" / "05_exploratory_analysis.ipynb").read_text(encoding="utf-8")
    t6 = (ROOT / "notebooks" / "06_statistical_analysis.ipynb").read_text(encoding="utf-8")
    o5 = notebook_outputs("05_exploratory_analysis.ipynb")
    o6 = notebook_outputs("06_statistical_analysis.ipynb")
    combined_n = len(gate)
    reads_ok = ("listings_combined.csv" in t5) and ("listings_combined.csv" in t6)
    old_cleaned = ("listings_cleaned.csv" in t5) or ("listings_cleaned.csv" in t6)
    has_old = ("13657" in o5) or ("13657" in o6)
    match5 = ("total rows " + str(combined_n)) in o5
    match6 = ("total rows " + str(combined_n)) in o6
    record(
        reads_ok and (not old_cleaned) and (not has_old) and match5 and match6,
        "5 notebooks 05/06 match combined row count",
        "combined "
        + str(combined_n)
        + " match5 "
        + str(match5)
        + " match6 "
        + str(match6)
        + " old "
        + str(has_old),
    )

    r28 = gate[gate["monthly_rent"] == 28000]
    r29 = gate[gate["monthly_rent"] == 29500]
    high_ok = (
        len(r28) >= 1
        and len(r29) >= 1
        and bool((r28["outlier_rent_flag"] == "yes").all())
        and bool((r29["outlier_rent_flag"] == "yes").all())
    )
    record(high_ok, "6 high rents flagged", "28000 " + str(len(r28)) + " 29500 " + str(len(r29)))

    parsed = pd.to_datetime(gate["collected_at"], format="mixed", errors="coerce")
    dates_ok = int((parsed < "2026-11-01").sum()) == 0
    try:
        se = pd.read_csv(STREETEASY_OUT)
        se_ok = list(se["month"].dropna().unique()) == ["2026-11"]
    except FileNotFoundError:
        se_ok = False
    record(
        dates_ok and se_ok,
        "7 snapshot window and StreetEasy 2026-11",
        "before Nov " + str(int((parsed < "2026-11-01").sum())) + " streeteasy_ok " + str(se_ok),
    )

    python_exe = ROOT / ".venv" / "Scripts" / "python.exe"
    if python_exe.exists() == False:
        python_exe = Path("python")
    proc = subprocess.run(
        [str(python_exe), "-m", "pytest", "-q"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    pytest_tail = (proc.stdout or "").strip().splitlines()
    pytest_line = pytest_tail[-1] if pytest_tail else ((proc.stderr or "")[:200])
    record(proc.returncode == 0, "8 pytest", pytest_line)

    snapshot = pd.read_csv(SNAPSHOT)
    raw_root = ROOT / "data" / "raw"
    current_rows = []
    for path in sorted(raw_root.rglob("*")):
        if path.is_file():
            stat = path.stat()
            current_rows.append(
                {
                    "relative_path": str(path.relative_to(ROOT)).replace("\\", "/"),
                    "size_bytes": stat.st_size,
                    "modified_epoch": stat.st_mtime,
                }
            )
    current = pd.DataFrame(current_rows)
    merged = snapshot.merge(current, on="relative_path", how="left", suffixes=("_before", "_after"))
    size_mismatch = int((merged["size_bytes_before"] != merged["size_bytes_after"]).sum())
    epoch_gap = (merged["modified_epoch_before"] - merged["modified_epoch_after"]).abs()
    time_mismatch = int((epoch_gap > 1).sum())
    record(
        size_mismatch == 0 and time_mismatch == 0,
        "9 raw files unchanged",
        "size " + str(size_mismatch) + " time " + str(time_mismatch),
    )

    print("SELF-CHECK TABLE")
    print(pd.DataFrame(checks).to_string(index=False))
    all_pass = all(row["result"] == "PASS" for row in checks)
    print("ALL SELF-CHECKS PASS" if all_pass else "SELF-CHECK FAILURES PRESENT")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
