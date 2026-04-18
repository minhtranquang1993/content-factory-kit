<#
.SYNOPSIS
    Content Factory Kit — Installer / Updater for Antigravity
.DESCRIPTION
    Installs or updates the content-factory skill into your Antigravity skills directory.
    Run this script from the cloned repo root, or use the one-liner install command.
.EXAMPLE
    # Fresh install
    git clone https://github.com/minhtranquang1993/content-factory-kit.git
    cd content-factory-kit
    .\install.ps1

    # Update
    cd content-factory-kit
    git pull
    .\install.ps1
#>

param(
    [string]$SkillsDir = "$env:USERPROFILE\.gemini\antigravity\skills\content-factory",
    [switch]$Force
)

$ErrorActionPreference = "Stop"

# --- Colors ---
function Write-Step($msg) { Write-Host "  → $msg" -ForegroundColor Cyan }
function Write-Ok($msg)   { Write-Host "  ✅ $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "  ⚠️  $msg" -ForegroundColor Yellow }

# --- Banner ---
Write-Host ""
Write-Host "  ╔═══════════════════════════════════════════╗" -ForegroundColor Magenta
Write-Host "  ║   Content Factory Kit — Installer v1.0    ║" -ForegroundColor Magenta
Write-Host "  ║   SEO Pipeline for Antigravity            ║" -ForegroundColor Magenta
Write-Host "  ╚═══════════════════════════════════════════╝" -ForegroundColor Magenta
Write-Host ""

# --- Validate source ---
$repoRoot = $PSScriptRoot
$sourceDir = Join-Path $repoRoot "skill"

if (-not (Test-Path (Join-Path $sourceDir "SKILL.md"))) {
    Write-Host "  ❌ Cannot find skill/SKILL.md. Run this script from the repo root." -ForegroundColor Red
    exit 1
}

# --- Check existing installation ---
if (Test-Path $SkillsDir) {
    if (-not $Force) {
        Write-Warn "Existing installation found at: $SkillsDir"
        Write-Step "Updating files (use -Force to overwrite without prompt)..."
    }
} else {
    Write-Step "Creating skill directory: $SkillsDir"
    New-Item -ItemType Directory -Path $SkillsDir -Force | Out-Null
}

# --- Copy files ---
$dirs = @("scripts", "tests", "references")
foreach ($dir in $dirs) {
    $src = Join-Path $sourceDir $dir
    $dst = Join-Path $SkillsDir $dir
    if (Test-Path $src) {
        if (-not (Test-Path $dst)) {
            New-Item -ItemType Directory -Path $dst -Force | Out-Null
        }
        Copy-Item "$src\*" $dst -Recurse -Force
        $count = (Get-ChildItem $src -File).Count
        Write-Ok "$dir/ ($count files)"
    }
}

# Copy SKILL.md
Copy-Item (Join-Path $sourceDir "SKILL.md") $SkillsDir -Force
Write-Ok "SKILL.md"

# --- Verify ---
Write-Host ""
Write-Step "Verifying installation..."

$requiredFiles = @(
    "SKILL.md",
    "scripts\preflight_check.py",
    "scripts\review_gate_parser.py",
    "scripts\validate_pipeline_artifacts.py",
    "tests\smoke_test.py"
)

$allOk = $true
foreach ($f in $requiredFiles) {
    $path = Join-Path $SkillsDir $f
    if (Test-Path $path) {
        Write-Ok $f
    } else {
        Write-Host "  ❌ Missing: $f" -ForegroundColor Red
        $allOk = $false
    }
}

# --- Run smoke test ---
Write-Host ""
Write-Step "Running smoke test..."
$testResult = python (Join-Path $SkillsDir "tests\smoke_test.py") 2>&1
$lastLine = ($testResult | Select-Object -Last 1).ToString().Trim()

if ($lastLine -match "0 failed") {
    Write-Ok "Smoke test passed: $lastLine"
} else {
    Write-Warn "Smoke test: $lastLine"
}

# --- Done ---
Write-Host ""
if ($allOk) {
    Write-Host "  ╔═══════════════════════════════════════════╗" -ForegroundColor Green
    Write-Host "  ║   ✅ Installation complete!                ║" -ForegroundColor Green
    Write-Host "  ║   Skill: content-factory                  ║" -ForegroundColor Green
    Write-Host "  ║   Path:  $SkillsDir" -ForegroundColor Green
    Write-Host "  ╚═══════════════════════════════════════════╝" -ForegroundColor Green
} else {
    Write-Host "  ⚠️  Some files missing. Check errors above." -ForegroundColor Yellow
}
Write-Host ""

# --- Version stamp ---
$versionFile = Join-Path $SkillsDir ".version"
$commitHash = git -C $repoRoot rev-parse --short HEAD 2>$null
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
"installed_at=$timestamp`ncommit=$commitHash`nversion=1.0.0" | Set-Content $versionFile
Write-Step "Version info saved to .version"
Write-Host ""
