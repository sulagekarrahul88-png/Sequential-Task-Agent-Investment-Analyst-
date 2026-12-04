# Sequential Task Agent – Investment Analyst
# PowerShell Launcher

Set-Location $PSScriptRoot

Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host " Sequential Task Agent -- Investment Analyst" -ForegroundColor Cyan
Write-Host " Powered by Gemini AI" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host ""

# Install dependencies
Write-Host "[1/3] Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet
Write-Host "      Done." -ForegroundColor Green

# Start Flask backend in a new minimized window
Write-Host "[2/3] Starting Flask backend on http://localhost:5050 ..." -ForegroundColor Yellow
$flask = Start-Process -FilePath "python" -ArgumentList "app.py" -PassThru -WindowStyle Minimized
Start-Sleep -Seconds 3

# Start Streamlit
Write-Host "[3/3] Starting Streamlit UI..." -ForegroundColor Yellow
Write-Host ""
Write-Host "  Browser URL : http://localhost:8501" -ForegroundColor Green
Write-Host "  Flask API   : http://localhost:5050" -ForegroundColor Green
Write-Host ""
Write-Host "  Press Ctrl+C to stop Streamlit. Close the Flask window to stop the backend." -ForegroundColor DarkGray
Write-Host ""

streamlit run streamlit_app.py --server.port 8501 --server.headless $false --browser.gatherUsageStats $false

# Stop Flask when Streamlit exits
if ($flask -and !$flask.HasExited) {
    Stop-Process -Id $flask.Id -Force
    Write-Host "Flask backend stopped." -ForegroundColor DarkGray
}
