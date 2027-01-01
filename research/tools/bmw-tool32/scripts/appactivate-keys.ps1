param([string]$Keys = "%f")
$p = Get-Process Tool32 -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { Write-Output "NO_TOOL32"; exit 1 }
$ws = New-Object -ComObject WScript.Shell
[void]$ws.AppActivate($p.Id)
Start-Sleep -Milliseconds 700
$ws.SendKeys($Keys)
Start-Sleep -Milliseconds 800
Write-Output ("SENT " + $Keys)
