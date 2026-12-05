#Requires -Version 5.1
<#
.SYNOPSIS
    Adds any new photos in public/catalog/<section>/ to catalog.json.

.DESCRIPTION
    Scans every category folder under public/catalog, finds image files that
    are not yet listed in catalog.json, and adds them to the "products" map
    with:
        price : 0     <-- 0 hides the price on the site. Set a number to show one.
        title : a readable guess based on the file name (edit if you like).

    - Entries that already exist are never changed (your titles, prices and
      dimensions are safe).
    - If a brand-new category folder is found, it is registered in "sections"
      too, so the boards in it actually show up on the site.
    - Entries whose image file is missing are reported but NOT deleted.

    Run this from the project root after dropping new photos into the folders,
    then open catalog.json and fill in the titles and prices.

    NOTE: this rewrites catalog.json, so its spacing/indentation will be
    normalized. The content (and your data) is preserved.

.PARAMETER ProjectRoot
    Project root (where catalog.json lives). Defaults to the script's folder.

.PARAMETER ImageExtensions
    Which file types count as product photos.

.EXAMPLE
    ./Update-Catalog.ps1
    Adds new photos and saves catalog.json.

.EXAMPLE
    ./Update-Catalog.ps1 -WhatIf
    Shows what WOULD be added without writing anything.
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]   $ProjectRoot     = $PSScriptRoot,
    [string[]] $ImageExtensions  = @('.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif')
)

$ErrorActionPreference = 'Stop'

# ---- Resolve paths (cross-platform) -------------------------------------
$catalogPath = Join-Path (Join-Path $ProjectRoot 'public') 'catalog.json'
$catalogDir  = Join-Path (Join-Path $ProjectRoot 'public') 'catalog'

if (-not (Test-Path -LiteralPath $catalogPath)) {
    throw "catalog.json not found at '$catalogPath'. Run this script from the project root (next to catalog.json and build_pages.py)."
}
if (-not (Test-Path -LiteralPath $catalogDir)) {
    throw "Catalog folder not found at '$catalogDir'."
}

# ---- Load catalog.json --------------------------------------------------
try {
    $catalog = Get-Content -LiteralPath $catalogPath -Raw -Encoding UTF8 | ConvertFrom-Json
}
catch {
    throw "catalog.json is not valid JSON and couldn't be read. Fix it (e.g. a missing comma) and try again. Details: $($_.Exception.Message)"
}

# Make sure the containers we need exist.
if ($null -eq $catalog.products) {
    $catalog | Add-Member -MemberType NoteProperty -Name 'products' -Value ([PSCustomObject]@{}) -Force
}
if ($null -eq $catalog.sections) {
    $catalog | Add-Member -MemberType NoteProperty -Name 'sections' -Value @() -Force
}

# ---- Helpers ------------------------------------------------------------
function Get-TitleFromFileName {
    param([string] $FileName)
    $base   = [System.IO.Path]::GetFileNameWithoutExtension($FileName)
    $spaced = ($base -replace '[-_]+', ' ').Trim()
    if ([string]::IsNullOrWhiteSpace($spaced)) { return $base }
    return (Get-Culture).TextInfo.ToTitleCase($spaced.ToLower())
}

# Existing product keys (e.g. "cutting-boards/maple-round.jpg").
# -contains is case-insensitive, which prevents accidental case-variant duplicates.
$existingKeys     = @($catalog.products.PSObject.Properties.Name)
$existingSections = @($catalog.sections | ForEach-Object { $_.id })

$added        = New-Object System.Collections.Generic.List[object]
$newSections  = New-Object System.Collections.Generic.List[string]
$diskKeys     = New-Object System.Collections.Generic.List[string]

# ---- Scan each category folder -----------------------------------------
$sectionFolders = Get-ChildItem -LiteralPath $catalogDir -Directory | Sort-Object Name
foreach ($folder in $sectionFolders) {
    $sectionId = $folder.Name

    # Register a new section folder so its boards will render.
    if ($existingSections -notcontains $sectionId) {
        $sectionTitle = Get-TitleFromFileName $sectionId
        $catalog.sections = @($catalog.sections) + [PSCustomObject]([ordered]@{
            id    = $sectionId
            title = $sectionTitle
        })
        $existingSections += $sectionId
        $newSections.Add("$sectionId  ->  `"$sectionTitle`"")
    }

    $images = Get-ChildItem -LiteralPath $folder.FullName -File |
              Where-Object { $ImageExtensions -contains $_.Extension }

    foreach ($img in ($images | Sort-Object Name)) {
        $key = "$sectionId/$($img.Name)"   # forward slash to match site paths
        $diskKeys.Add($key)

        if ($existingKeys -notcontains $key) {
            $title = Get-TitleFromFileName $img.Name
            Add-Member -InputObject $catalog.products -MemberType NoteProperty -Name $key -Value (
                [PSCustomObject]([ordered]@{ title = $title; price = 0; dimensions = "" })
            )
            $existingKeys += $key
            $added.Add([PSCustomObject]@{ Key = $key; Title = $title })
        }
    }
}

# ---- Report entries in catalog.json whose file is missing ---------------
$orphans = @($catalog.products.PSObject.Properties.Name | Where-Object { $diskKeys -notcontains $_ })

# ---- Summary ------------------------------------------------------------
Write-Host ""
Write-Host "Made by J - catalog update" -ForegroundColor Cyan
Write-Host "==========================" -ForegroundColor Cyan

if ($newSections.Count -gt 0) {
    Write-Host ""
    Write-Host "New category sections registered:" -ForegroundColor Green
    $newSections | ForEach-Object { Write-Host "  + $_" }
}

if ($added.Count -gt 0) {
    Write-Host ""
    Write-Host "New products added (price set to 0):" -ForegroundColor Green
    $added | ForEach-Object { Write-Host ("  + {0}   (title guess: `"{1}`")" -f $_.Key, $_.Title) }
}
else {
    Write-Host ""
    Write-Host "No new photos found - catalog.json already lists everything." -ForegroundColor Yellow
}

if ($orphans.Count -gt 0) {
    Write-Host ""
    Write-Host "Heads up - these are listed in catalog.json but have no file on disk" -ForegroundColor Yellow
    Write-Host "(left untouched; delete them yourself if they're gone for good):"
    $orphans | ForEach-Object { Write-Host "  ? $_" }
}

# ---- Write back (only if something changed) -----------------------------
if ($added.Count -gt 0 -or $newSections.Count -gt 0) {
    if ($PSCmdlet.ShouldProcess($catalogPath, "Write updated catalog.json")) {
        # Serialize. -Depth covers the nested products/boards/decals/sections.
        $json = $catalog | ConvertTo-Json -Depth 12

        # PowerShell 6/7 escapes & < > ' as \uXXXX; restore them for readability.
        $json = $json -replace '\\u0026', '&' `
                      -replace '\\u003c', '<' `
                      -replace '\\u003e', '>' `
                      -replace '\\u0027', "'"

        # UTF-8 without BOM (what Netlify/the build expect).
        [System.IO.File]::WriteAllText($catalogPath, $json)

        Write-Host ""
        Write-Host ("Saved catalog.json  (+{0} product(s), +{1} section(s))." -f $added.Count, $newSections.Count) -ForegroundColor Cyan
        if ($added.Count -gt 0) {
            Write-Host "NEXT: open catalog.json and set the title + price for each new item." -ForegroundColor Magenta
            Write-Host "      Leave price at 0 to hide the price entirely, and dimensions blank to hide the size." -ForegroundColor Magenta
        }

        # --- Rebuild the static pages so the gallery actually shows the change ---
        # The gallery is generated from catalog.json by build_pages.py; editing the
        # JSON alone does NOT update the pages. Try to rebuild now.
        $buildScript = Join-Path $ProjectRoot 'build_pages.py'
        if (Test-Path -LiteralPath $buildScript) {
            $pyExe = $null
            foreach ($name in @('python', 'py', 'python3')) {
                if (Get-Command $name -ErrorAction SilentlyContinue) { $pyExe = $name; break }
            }
            Write-Host ""
            if ($pyExe) {
                Write-Host "Rebuilding pages so the gallery updates..." -ForegroundColor Cyan
                Push-Location $ProjectRoot
                try {
                    if ($pyExe -eq 'py') { & py -3 $buildScript } else { & $pyExe $buildScript }
                } finally { Pop-Location }
                if ($LASTEXITCODE -eq 0) {
                    Write-Host "Done. Refresh your browser to see the gallery (or push to deploy)." -ForegroundColor Green
                } else {
                    Write-Host "build_pages.py exited with code $LASTEXITCODE - check the message above." -ForegroundColor Yellow
                }
            } else {
                Write-Host "catalog.json was updated, but Python wasn't found so the pages" -ForegroundColor Yellow
                Write-Host "weren't rebuilt locally. The gallery is generated from catalog.json," -ForegroundColor Yellow
                Write-Host "so to see the change do ONE of these:" -ForegroundColor Yellow
                Write-Host "  - Push to your repo: Netlify rebuilds the pages automatically on deploy."
                Write-Host "  - Or install Python from python.org, then run:  python build_pages.py"
            }
        }
    }
}
Write-Host ""
