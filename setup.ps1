$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
python -c "import flask,pydantic; from werkzeug.serving import make_server"
if ($LASTEXITCODE -ne 0) {
  python -m venv .venv
  & .\.venv\Scripts\python.exe -m pip install -r requirements-runtime.txt
  if ($LASTEXITCODE -ne 0) { throw 'Dependency setup failed' }
}
$py=if (Test-Path .\.venv\Scripts\python.exe) { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m app.seed
if ($LASTEXITCODE -ne 0) { throw 'Seed initialization failed' }
