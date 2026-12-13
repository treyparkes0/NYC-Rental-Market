# ZIP checklist

Do not build the ZIP in the cloud copy. Trey builds `FinalProject_Parkes.zip` on his laptop, where `data/raw` lives.

## Include

| Path | Why |
|---|---|
| `notebooks/` | The seven graded notebooks |
| `src/` | Supporting Python used by the tests |
| `tests/` | Pytest checks |
| `config/` | Settings, geography, and the source registry |
| `data/processed/` | `listings_combined.csv`, the final cleaned table that every analysis notebook reads. The folder also holds `listings_cleaned.csv`, an older Tier 4 table that no notebook reads. It ships because the script copies the whole folder |
| `data/external/` | StreetEasy November 2026 medians, HUD workbook, and the four-metro extract |
| `outputs/` | Figures and tables |
| `docs/` | Scraping walkthrough, sources, this checklist, and the report fact sheet |
| `documentation/` | Data dictionary and collection notes |
| `README.md` | How to run the project |
| `requirements.txt` | Package list |
| `RUBRIC.md` and `PROJECT_PLAN.md` | The assignment and the question |
| `data/raw/` | From Trey's laptop only. Copy it into the ZIP staging folder, then strip session tokens from that copy |

## Exclude

- `.venv`, `venv`, and `env`
- `.env` (`.env.example` may stay; it has no secrets)
- `.git`
- `__pycache__`, `.ipynb_checkpoints`, `.pytest_cache`
- Class notes (`OneDrive/Python Notes` is not in this repo)
- Any BAN271 or Power BI file
- `submission/*.zip` and `submission/*.pdf` if those folders get created later

## Sizes in this environment

Nothing in the project is over 10 MB. The largest files, measured on December 13, 2026:

| File | Size |
|---|---:|
| `data/raw/supplemental/firstmover_nyc_2026_11_raw.csv` | 9.8 MB |
| `data/processed/listings_combined.csv` | 7.7 MB |
| `data/processed/listings_cleaned.csv` (older table) | 5.4 MB |
| `notebooks/exploratory_analysis.ipynb` | 2.0 MB |

`data/raw` is gitignored, so it is not in git, but the files are on this machine (18 CSV files under `data/raw/scraped` and `data/raw/supplemental`). If a raw file grows past 10 MB, leave it in the ZIP and be ready to say so.

## PowerShell: stage, strip the copy, zip

Run this from the project folder. It copies into a temp folder. It does not edit the original raw files.

```powershell
$root = Get-Location
$stage = Join-Path $env:TEMP "FinalProject_Parkes_stage"
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null

$include = @(
    "notebooks", "src", "tests", "config",
    "data\processed", "data\external", "outputs",
    "docs", "documentation",
    "README.md", "requirements.txt", "RUBRIC.md", "PROJECT_PLAN.md"
)
foreach ($item in $include) {
    if (-not (Test-Path $item)) {
        Write-Warning ("Missing, skipped: " + $item)
    } else {
        $dest = Join-Path $stage $item
        $parent = Split-Path $dest -Parent
        if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
        Copy-Item -Path $item -Destination $dest -Recurse -Force
    }
}

$rawDest = Join-Path $stage "data\raw"
$rawParent = Split-Path $rawDest -Parent
if (-not (Test-Path $rawParent)) { New-Item -ItemType Directory -Path $rawParent -Force | Out-Null }
Copy-Item -Path "data\raw" -Destination $rawDest -Recurse -Force

$marker = ";" + "j" + "sessionid="
Get-ChildItem -Path $rawDest -Recurse -File | Where-Object {
    $_.Extension -eq ".csv" -or $_.Extension -eq ".html" -or $_.Extension -eq ".txt"
} | ForEach-Object {
    $text = Get-Content -Path $_.FullName -Raw
    $text = [regex]::Replace($text, [regex]::Escape($marker) + "[^?&\s""]*", "")
    Set-Content -Path $_.FullName -Value $text -NoNewline
}

Get-ChildItem -Path $stage -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
Get-ChildItem -Path $stage -Recurse -Directory -Filter .ipynb_checkpoints | Remove-Item -Recurse -Force

$markerHits = @(Get-ChildItem -Path $stage -Recurse -File | Select-String -Pattern $marker -SimpleMatch)
Write-Output ("Session marker count: " + $markerHits.Count)

$zip = Join-Path $root "FinalProject_Parkes.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zip
Write-Output $zip
```

The originals under `data\raw` are only read by `Copy-Item`. The replace runs on the temp copy.
