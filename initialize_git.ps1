# LinguaCast Git Initialization & GitHub Prep Script
# This PowerShell script automates the creation of a Git repository, staging of project files,
# and initial commit, providing clear steps for pushing to your GitHub account.

Clear-Host
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "    LinguaCast: Git Repo & GitHub Setup Assistant" -ForegroundColor Violet
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Check if Git command is available in system PATH
$gitAvailable = Get-Command git -ErrorAction SilentlyContinue

if (-not $gitAvailable) {
    # Try finding git.exe in standard directories
    $commonPaths = @(
        "C:\Program Files\Git\cmd\git.exe",
        "C:\Program Files\Git\bin\git.exe",
        "C:\Program Files (x86)\Git\cmd\git.exe",
        "C:\Program Files (x86)\Git\bin\git.exe",
        "$env:USERPROFILE\AppData\Local\Programs\Git\cmd\git.exe",
        "$env:USERPROFILE\AppData\Local\Programs\Git\bin\git.exe"
    )

    $foundGitPath = $null
    foreach ($path in $commonPaths) {
        if (Test-Path $path) {
            $foundGitPath = $path
            break
        }
    }

    if ($foundGitPath) {
        # Git is installed but not in system PATH. We can alias it temporarily!
        Write-Host "[*] Git found at: $foundGitPath" -ForegroundColor Yellow
        Write-Host "[*] Setting up temporary alias for this session..." -ForegroundColor Yellow
        function git { & $foundGitPath $args }
        $gitAvailable = $true
    } else {
        Write-Host "[!] Git command was NOT detected on your system or environment PATH." -ForegroundColor Red
        Write-Host ""
        Write-Host "To deploy this project to GitHub, you need Git installed. You can install it easily:" -ForegroundColor White
        Write-Host "1. Open a new PowerShell window as Administrator and run:" -ForegroundColor Gray
        Write-Host "   winget install --id Git.Git -e --source winget" -ForegroundColor Green
        Write-Host "2. Or download the installer directly from: https://git-scm.com/download/win" -ForegroundColor Green
        Write-Host ""
        Write-Host "After installing Git, please re-run this script to automatically initialize your repo!" -ForegroundColor Yellow
        Read-Host "Press Enter to exit..."
        exit
    }
}

# 2. Check if already initialized
if (Test-Path ".git") {
    Write-Host "[*] Git repository is already initialized in this directory!" -ForegroundColor Green
} else {
    Write-Host "[*] Initializing Git repository..." -ForegroundColor Yellow
    git init
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[!] 'git init' failed." -ForegroundColor Red
        Read-Host "Press Enter to exit..."
        exit
    }
    Write-Host "[✓] Git repository initialized successfully!" -ForegroundColor Green
}

# 3. Add files to index
Write-Host "[*] Staging all project files (ignoring temp files using .gitignore)..." -ForegroundColor Yellow
git add .
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] 'git add' failed." -ForegroundColor Red
    Read-Host "Press Enter to exit..."
    exit
}
Write-Host "[✓] Staged all source files!" -ForegroundColor Green

# 4. Check status
Write-Host ""
Write-Host "Staged files ready for commit:" -ForegroundColor Cyan
git status --short

# 5. Commit files
Write-Host ""
Write-Host "[*] Creating initial commit..." -ForegroundColor Yellow
# Ensure username/email are configured to prevent commit failure
$gitUser = git config user.name
$gitEmail = git config user.email
if ([string]::IsNullOrEmpty($gitUser) -or [string]::IsNullOrEmpty($gitEmail)) {
    Write-Host "[!] Git user.name or user.email is not set. Setting local placeholder credentials..." -ForegroundColor Yellow
    git config --local user.name "LinguaCast Developer"
    git config --local user.email "developer@linguacast.local"
}

git commit -m "Initial commit of LinguaCast Speech Analytics & Translation Studio"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[!] 'git commit' failed." -ForegroundColor Red
    Read-Host "Press Enter to exit..."
    exit
}
Write-Host "[✓] Created initial commit successfully!" -ForegroundColor Green

# 6. Branch rename
git branch -M main

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Green
Write-Host " 🎉 SUCCESS! Your local Git repository is ready!" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green
Write-Host ""
Write-Host "To upload this repository to your GitHub account:" -ForegroundColor White
Write-Host "1. Go to https://github.com/new and create a new repository (do NOT initialize with README/gitignore)." -ForegroundColor Gray
Write-Host "2. Copy your GitHub repository URL (looks like https://github.com/yourusername/reponame.git)." -ForegroundColor Gray
Write-Host "3. Run the following commands in this directory:" -ForegroundColor Gray
Write-Host ""
Write-Host "   git remote add origin <your-github-repo-url>" -ForegroundColor Cyan
Write-Host "   git push -u origin main" -ForegroundColor Cyan
Write-Host ""
Write-Host "==========================================================" -ForegroundColor Green
Read-Host "Press Enter to finish..."
