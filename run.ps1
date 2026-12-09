# Starts the Wummula backend (FastAPI, port 8000) and frontend (Vite, port 5173)
# in two new PowerShell windows, then opens the app in your browser.
# Usage (from the repo folder):  .\run.ps1
$root = $PSScriptRoot

if (-not (Test-Path "$root\.venv\Scripts\Activate.ps1")) {
    Write-Host "No .venv found. Follow the Setup steps in README.md first." -ForegroundColor Red
    exit 1
}
if (-not (Test-Path "$root\web\node_modules")) {
    Write-Host "web\node_modules missing. Run:  cd web; npm install" -ForegroundColor Red
    exit 1
}
if (-not (Test-Path "$root\data\index\tfidf_index.json")) {
    Write-Host "No retrieval index. Run:  python scripts\build_index.py" -ForegroundColor Yellow
}

Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root'; . .\.venv\Scripts\Activate.ps1; uvicorn wummula.api:app --reload --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\web'; npm run dev"
Start-Sleep -Seconds 4
Start-Process "http://localhost:5173"
