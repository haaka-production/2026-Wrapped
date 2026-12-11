# Launches TechRap 2026 in local test-harness mode (no MongoDB/Redis required)
$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$ApiDir = Join-Path $RootDir "apps\api"
$WebDir = Join-Path $RootDir "apps\web"

Write-Host "Starting TechRap 2026 Harness API on http://localhost:8000 ..." -ForegroundColor Cyan
$ApiProc = Start-Process -FilePath "uv" `
    -ArgumentList "run", "--no-sync", "python", "-m", "techrap.harness.server" `
    -WorkingDirectory $ApiDir `
    -PassThru

Write-Host "Starting TechRap 2026 Next.js Web on http://localhost:3000 ..." -ForegroundColor Cyan
$env:NEXT_PUBLIC_API_BASE_URL = "http://localhost:8000"
$WebProc = Start-Process -FilePath "npm" `
    -ArgumentList "run", "dev" `
    -WorkingDirectory $WebDir `
    -PassThru

Write-Host ""
Write-Host "TechRap 2026 Harness is running!" -ForegroundColor Green
Write-Host "  Frontend: http://localhost:3000"
Write-Host "  Generate: http://localhost:3000/generate"
Write-Host "  API Docs: http://localhost:8000/api/v1/docs"
Write-Host "Press Enter to stop both servers..."

try {
    Read-Host | Out-Null
} finally {
    if ($ApiProc -and !$ApiProc.HasExited) { Stop-Process -Id $ApiProc.Id -Force }
    if ($WebProc -and !$WebProc.HasExited) { Stop-Process -Id $WebProc.Id -Force }
    Write-Host "Harness stopped." -ForegroundColor Yellow
}
