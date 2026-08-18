# setup_and_push.ps1
# ----------------------------------------------------------------------
# One-shot script that:
#   1. checks whether `git` is installed;
#   2. initialises a fresh repo at this folder;
#   3. adds a remote "origin" pointing at your GitHub repo;
#   4. commits everything (using a configurable commit message);
#   5. pushes to `main`.
#
# USAGE
#   - Replace `$RepoUrl` below with your HTTPS GitHub URL.
#   - If using Git LFS, set `$UseLFS = $true`.
#   - Run from PowerShell:
#         .\setup_and_push.ps1
#
# When prompted for credentials, use either:
#   - a Personal Access Token (recommended: classic PAT with `repo` scope),
#     or
#   - the GitHub-CLI credential helper (`gh auth login` first).
#
# If git is not installed, this script offers to install it via winget.
# ----------------------------------------------------------------------

[CmdletBinding()]
param(
    [string]$RepoUrl = "https://github.com/KBber/edgeai-trash-classifier.git",
    [string]$Branch  = "main",
    [string]$CommitMessage = "Initial release: edge-AI garbage classifier (Android + PyTorch Mobile)",
    [bool]  $UseLFS  = $true
)

$ErrorActionPreference = "Stop"

function Write-Section($s) { Write-Host "`n=== $s ===" -ForegroundColor Cyan }

# ----------------------------------------------------------------------
Write-Section "1. Check git"
# ----------------------------------------------------------------------
$gitPath = (Get-Command git -ErrorAction SilentlyContinue)
if (-not $gitPath) {
    Write-Host "`ngit is NOT installed." -ForegroundColor Yellow
    $ans = Read-Host "Would you like me to install it now with winget? (Y/n)"
    if ($ans -notin @("n","N","no","No")) {
        winget install --id Git.Git --accept-source-agreements --accept-package-agreements
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + $env:Path
        $gitPath = (Get-Command git -ErrorAction SilentlyContinue)
    }
    if (-not $gitPath) {
        Write-Host "`ngit is still missing. Please install manually from https://git-scm.com/download/win" -ForegroundColor Red
        exit 1
    }
}
Write-Host ("git version: " + (git --version))

# ----------------------------------------------------------------------
Write-Section "2. Initialise repo"
# ----------------------------------------------------------------------
Set-Location $PSScriptRoot

if (-not (Test-Path ".git")) {
    git init -b $Branch
} else {
    Write-Host ".git already exists — skipping init"
}

# ----------------------------------------------------------------------
Write-Section "3. Configure LFS (optional)"
# ----------------------------------------------------------------------
if ($UseLFS) {
    $lfs = (Get-Command git-lfs -ErrorAction SilentlyContinue)
    if ($lfs) {
        git lfs install
        # Track the binary weights if/when they're committed later
        "*.pth"   | Out-File -Encoding utf8 -Append .gitattributes
        "*.pt"    | Out-File -Encoding utf8 -Append .gitattributes
        "*.h5"    | Out-File -Encoding utf8 -Append .gitattributes
        "*.ptl"   | Out-File -Encoding utf8 -Append .gitattributes
        "*.tflite"| Out-File -Encoding utf8 -Append .gitattributes
        Write-Host ".gitattributes updated for LFS"
    } else {
        Write-Host "git-lfs not installed; skipping LFS setup. Install from https://git-lfs.github.com" -ForegroundColor Yellow
    }
}

# ----------------------------------------------------------------------
Write-Section "4. Configure local user (only if missing)"
# ----------------------------------------------------------------------
$userName  = git config user.name  2>$null
$userEmail = git config user.email 2>$null
if (-not $userName) {
    $userName = "KBber"
    git config user.name $userName
}
if (-not $userEmail) {
    $userEmail = Read-Host "GitHub email for commit author"
    git config user.email $userEmail
}
Write-Host "Commit author = $userName <$userEmail>"

# ----------------------------------------------------------------------
Write-Section "5. Add + commit"
# ----------------------------------------------------------------------
git add .

# Show what would be committed so the user can sanity-check
$status = git status --short
if (-not $status) {
    Write-Host "Nothing to commit (working tree clean). Exiting." -ForegroundColor Yellow
    exit 0
}
Write-Host "`nAbout to commit this set of files:"
Write-Host ($status | Out-String)

$ans = Read-Host "Continue? (Y/n)"
if ($ans -in @("n","N","no","No")) { exit 0 }

git commit -m "$CommitMessage"

# ----------------------------------------------------------------------
Write-Section "6. Add remote + push"
# ----------------------------------------------------------------------
$remote = git remote -v | Select-String "origin"
if (-not $remote) {
    git remote add origin $RepoUrl
    Write-Host "Added remote: $RepoUrl"
}

Write-Host "`nFinal step: pushing to origin/$Branch ..."
git push -u origin $Branch

Write-Host "`nDone! View your repo at: $RepoUrl" -ForegroundColor Green
