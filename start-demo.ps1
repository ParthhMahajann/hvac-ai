param([ValidateRange(1,65535)][int]$Port = 8090)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$py=if (Test-Path .\.venv\Scripts\python.exe) { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m app.launch --port $Port
exit $LASTEXITCODE
