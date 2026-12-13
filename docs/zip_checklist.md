# ZIP checklist

Do not build the ZIP in the cloud copy. Trey builds `FinalProject_Parkes.zip` on his laptop, where `data/raw` lives.

## Include

| Path | Why |
|---|---|
| `notebooks/` | The seven graded notebooks |
| `src/` | Supporting Python used by the tests |
| `tests/` | Pytest checks |
| `config/` | Settings, geography, and the source registry |
| `data/processed/` | `listings_combined.csv`, the final cleaned table that every analysis notebook reads |
| `data/external/` | StreetEasy November 2026 medians, HUD workbook, and the four-metro extract |
| `outputs/` | Figures and tables |
| `presentation/` | The slide builder, the deck, and the exported PDF |
| `docs/` | Scraping walkthrough and sources |
| `documentation/` | Data dictionary and collection notes |
| `README.md` | How to run the project |
| `requirements.txt` | Package list |
| `RUBRIC.md` | The assignment |
| `data/raw/` | From Trey's laptop only. Copy it into the ZIP staging folder, then strip session tokens from that copy |

## Exclude

The script removes these from the staging folder before it zips:

- `outputs/tables/_*` (any extension) and any self-check script
- `documentation/tier0_discovery.md`
- `PROJECT_PLAN.md` and `AGENTS.md`
- `.cursor`
- `docs/report_inputs.md` and `docs/zip_checklist.md`
- `data/processed/listings_cleaned.csv`
- `~$*.pptx` (PowerPoint lock files)
- `.venv`, `venv`, and `env`
- `.env` (`.env.example` may stay; it has no secrets)
- `.git`
- `__pycache__`, `.ipynb_checkpoints`, `.pytest_cache`, and other caches
- Class notes (`OneDrive/Python Notes` is not in this repo)
- Any BAN271 or Power BI file
- `submission/*.zip` and `submission/*.pdf` if those folders get created later

## Sizes in this environment

Nothing in the project is over 10 MB. The largest files, measured on December 13, 2026:

| File | Size |
|---|---:|
| `data/raw/supplemental/firstmover_nyc_2026_11_raw.csv` | 9.8 MB |
| `data/processed/listings_combined.csv` | 7.7 MB |
| `notebooks/exploratory_analysis.ipynb` | 2.0 MB |

`data/raw` is gitignored, so it is not in git, but the files are on this machine (18 CSV files under `data/raw/scraped` and `data/raw/supplemental`). If a raw file grows past 10 MB, leave it in the ZIP and be ready to say so.

## PowerShell: stage, strip the copy, zip

Run this from the project folder. It copies into a temp folder. It does not edit the original raw files or any other original file.

```powershell
$root = Get-Location
$stage = Join-Path $env:TEMP "FinalProject_Parkes_stage"
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null

$include = @(
    "notebooks", "src", "tests", "config",
    "data\processed", "data\external", "outputs",
    "presentation", "docs", "documentation",
    "README.md", "requirements.txt", "RUBRIC.md"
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

# Strip the session marker from the raw copy. Only files that contain it are rewritten,
# and they are written as UTF-8 without a BOM.
$utf8 = New-Object System.Text.UTF8Encoding($false)
$marker = ";" + "j" + "sessionid="
$pattern = [regex]::Escape($marker) + "[^?&\s""]*"
Get-ChildItem -Path $rawDest -Recurse -File | Where-Object {
    $_.Extension -eq ".csv" -or $_.Extension -eq ".html" -or $_.Extension -eq ".txt"
} | ForEach-Object {
    $text = [System.IO.File]::ReadAllText($_.FullName, $utf8)
    if ($text.Contains($marker)) {
        $text = [regex]::Replace($text, $pattern, "")
        [System.IO.File]::WriteAllText($_.FullName, $text, $utf8)
    }
}

# Remove everything on the exclude list from the staging copy.
$dropDirs = @(".venv", "venv", "env", ".git", ".cursor", "__pycache__", ".ipynb_checkpoints", ".pytest_cache", ".mypy_cache")
Get-ChildItem -Path $stage -Recurse -Force -Directory | Where-Object { $dropDirs -contains $_.Name } |
    Sort-Object { $_.FullName.Length } -Descending |
    ForEach-Object { if (Test-Path $_.FullName) { Remove-Item $_.FullName -Recurse -Force } }

$dropFiles = @(
    "PROJECT_PLAN.md", "AGENTS.md", ".env",
    "docs\report_inputs.md", "docs\zip_checklist.md",
    "data\processed\listings_cleaned.csv",
    "documentation\tier0_discovery.md"
)
foreach ($file in $dropFiles) {
    $path = Join-Path $stage $file
    if (Test-Path $path) { Remove-Item $path -Force }
}
Get-ChildItem -Path (Join-Path $stage "outputs\tables") -Filter "_*" -File -ErrorAction SilentlyContinue | Remove-Item -Force
Get-ChildItem -Path $stage -Recurse -Force -File | Where-Object {
    $_.Name -like '*selfcheck*.py' -or $_.Name -like '~$*.pptx'
} | Remove-Item -Force

$markerHits = @(Get-ChildItem -Path $stage -Recurse -File | Select-String -Pattern $marker -SimpleMatch)
Write-Output ("Session marker count: " + $markerHits.Count)

$zip = Join-Path $root "FinalProject_Parkes.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zip
Write-Output $zip
```

The originals under `data\raw` are only read by `Copy-Item`. The marker strip and the exclusions run on the temp copy.
