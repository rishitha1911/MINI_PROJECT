Get-Process -Name node, uvicorn, python -ErrorAction SilentlyContinue |
  Where-Object { $_.Path -like "*bike_crash_detection*" -or $_.ProcessName -in @("node", "uvicorn") } |
  Stop-Process -Force -ErrorAction SilentlyContinue

Write-Host "Stopped project-related node/python/uvicorn processes where possible."
