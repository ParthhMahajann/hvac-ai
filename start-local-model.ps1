$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$runtime = Join-Path $PSScriptRoot '.local-model/ollama.exe'
if (-not (Test-Path -LiteralPath $runtime)) {
    throw 'Project-local Ollama runtime missing. See README model setup.'
}
$env:OLLAMA_MODELS = Join-Path $PSScriptRoot '.local-model/models'
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_NO_CLOUD = '1'
& $runtime serve
