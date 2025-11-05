# PowerShell script to create deployment zip for PythonAnywhere
# This script zips only the necessary files, excluding venv, cache, etc.

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "PythonAnywhere Deployment Zip Creator" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Get the current directory (project root)
$projectRoot = Get-Location
$zipName = "chama-app-pythonanywhere.zip"
$zipPath = Join-Path $projectRoot $zipName

# Remove existing zip if it exists
if (Test-Path $zipPath) {
    Write-Host "Removing existing zip file..." -ForegroundColor Yellow
    Remove-Item $zipPath -Force
}

Write-Host "Creating deployment zip..." -ForegroundColor Green
Write-Host ""

# Files and folders to include
$filesToInclude = @(
    "accounts",
    "chamas",
    "training",
    "chama_backend",
    "templates",
    "static",
    "manage.py",
    "requirements.txt",
    "README.md",
    "Procfile",
    "runtime.txt",
    "build.sh"
)

# Files and folders to exclude
$excludePatterns = @(
    "__pycache__",
    "*.pyc",
    "*.pyo",
    "*.pyd",
    ".git",
    ".env",
    "db.sqlite3",
    "venv",
    ".venv",
    "env",
    "ENV"
)

# Create temporary directory for clean files
$tempDir = Join-Path $env:TEMP "chama-deploy-$(Get-Random)"
New-Item -ItemType Directory -Path $tempDir -Force | Out-Null

Write-Host "Copying files to temporary directory..." -ForegroundColor Green

# Copy each file/folder
foreach ($item in $filesToInclude) {
    $sourcePath = Join-Path $projectRoot $item
    
    if (Test-Path $sourcePath) {
        $destPath = Join-Path $tempDir $item
        
        if (Test-Path $sourcePath -PathType Container) {
            # It's a folder - copy recursively, excluding __pycache__
            Write-Host "  Copying folder: $item" -ForegroundColor Gray
            Copy-Item -Path $sourcePath -Destination $destPath -Recurse -Force
            
            # Remove __pycache__ folders
            Get-ChildItem -Path $destPath -Include __pycache__ -Recurse -Force | Remove-Item -Force -Recurse
            # Remove .pyc files
            Get-ChildItem -Path $destPath -Include *.pyc -Recurse -Force | Remove-Item -Force
        } else {
            # It's a file
            Write-Host "  Copying file: $item" -ForegroundColor Gray
            Copy-Item -Path $sourcePath -Destination $destPath -Force
        }
    } else {
        Write-Host "  Warning: $item not found, skipping..." -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "Creating zip file..." -ForegroundColor Green

# Create zip file
try {
    Compress-Archive -Path "$tempDir\*" -DestinationPath $zipPath -Force
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Green
    Write-Host "SUCCESS! Zip file created:" -ForegroundColor Green
    Write-Host "  $zipPath" -ForegroundColor Cyan
    Write-Host "============================================" -ForegroundColor Green
    Write-Host ""
    
    # Get file size
    $fileSize = (Get-Item $zipPath).Length / 1MB
    Write-Host "File size: $([math]::Round($fileSize, 2)) MB" -ForegroundColor Gray
    Write-Host ""
    
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Upload this zip to PythonAnywhere" -ForegroundColor White
    Write-Host "  2. Extract it in your home directory" -ForegroundColor White
    Write-Host "  3. Follow the guide in PYTHONANYWHERE_DEPLOY.md" -ForegroundColor White
    Write-Host ""
    
} catch {
    Write-Host ""
    Write-Host "ERROR creating zip file!" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
} finally {
    # Clean up temporary directory
    Write-Host "Cleaning up temporary files..." -ForegroundColor Gray
    Remove-Item -Path $tempDir -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "Done!" -ForegroundColor Green


