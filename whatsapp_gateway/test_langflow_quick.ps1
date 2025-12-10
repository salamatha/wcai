# Quick PowerShell script to test Langflow API

$langflowUrl = "http://localhost:7860/api/v1/run/a59431ef-abda-4869-b4be-a5bac294fee9"
$apiKey = Read-Host "Enter your Langflow API key (or press Enter to test without key)"

$headers = @{
    "Content-Type" = "application/json"
    "Accept" = "application/json"
}

if ($apiKey) {
    $headers["x-api-key"] = $apiKey
    Write-Host "Testing with API key: $($apiKey.Substring(0, [Math]::Min(20, $apiKey.Length)))..." -ForegroundColor Yellow
} else {
    Write-Host "Testing without API key..." -ForegroundColor Yellow
}

$body = @{
    input_value = "Hello"
    input_type = "chat"
    output_type = "chat"
    output_component = ""
    tweaks = $null
    stream = $false
} | ConvertTo-Json

Write-Host "`nSending request to: $langflowUrl" -ForegroundColor Cyan
Write-Host "Body: $body`n" -ForegroundColor Gray

try {
    $response = Invoke-RestMethod -Uri $langflowUrl -Method Post -Headers $headers -Body $body -ContentType "application/json"
    
    Write-Host "SUCCESS! Received JSON response:" -ForegroundColor Green
    Write-Host ($response | ConvertTo-Json -Depth 10)
    
} catch {
    $statusCode = $_.Exception.Response.StatusCode.value__
    $responseBody = $_.ErrorDetails.Message
    
    Write-Host "ERROR: Request failed" -ForegroundColor Red
    Write-Host "Status Code: $statusCode" -ForegroundColor Red
    
    if ($responseBody) {
        Write-Host "Response: $responseBody" -ForegroundColor Red
        
        # Check if it's HTML
        if ($responseBody -match "<!doctype html>" -or $responseBody -match "<html") {
            Write-Host "`nWARNING: Langflow returned HTML instead of JSON!" -ForegroundColor Yellow
            Write-Host "This usually means:" -ForegroundColor Yellow
            Write-Host "  1. API key is invalid or not accepted" -ForegroundColor Yellow
            Write-Host "  2. Langflow requires authentication" -ForegroundColor Yellow
            Write-Host "  3. The endpoint is redirecting to frontend" -ForegroundColor Yellow
            Write-Host "`nPlease create a valid API key in Langflow UI:" -ForegroundColor Cyan
            Write-Host "  1. Open http://localhost:7860" -ForegroundColor Cyan
            Write-Host "  2. Go to Settings > API Keys" -ForegroundColor Cyan
            Write-Host "  3. Create a new API key" -ForegroundColor Cyan
            Write-Host "  4. Update LANGFLOW_API_KEY in your .env file" -ForegroundColor Cyan
        }
    }
}

