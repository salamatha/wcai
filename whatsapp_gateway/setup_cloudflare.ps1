# PowerShell script to download and setup Cloudflare Tunnel

Write-Host "Setting up Cloudflare Tunnel..." -ForegroundColor Green

# Create directory
$cloudflaredDir = "$env:USERPROFILE\cloudflared"
New-Item -ItemType Directory -Force -Path $cloudflaredDir | Out-Null
Set-Location $cloudflaredDir

Write-Host "Downloading cloudflared..." -ForegroundColor Yellow
$downloadUrl = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
Invoke-WebRequest -Uri $downloadUrl -OutFile "cloudflared.exe"

Write-Host "Download complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To start the tunnel, run:" -ForegroundColor Cyan
Write-Host "  cd $cloudflaredDir" -ForegroundColor White
Write-Host "  .\cloudflared.exe tunnel --url http://localhost:8000" -ForegroundColor White
Write-Host ""
Write-Host "Then use the URL it provides in WhatsApp webhook configuration." -ForegroundColor Yellow

