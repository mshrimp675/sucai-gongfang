# Build 素材工坊: PyInstaller app folder + Inno Setup installer + portable zip.
# Usage:  powershell -ExecutionPolicy Bypass -File packaging\build.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$py   = 'C:\Users\tankh\avtools\.venv\Scripts\python.exe'
$ver  = (Get-Content "$root\config.json" -Raw | ConvertFrom-Json).app_version
$env:SUCAI_VERSION = $ver

# 1. tools into packaging\bin
$bin = "$PSScriptRoot\bin"; New-Item -ItemType Directory -Force $bin | Out-Null
$ff = & $py -c "import imageio_ffmpeg as i; print(i.get_ffmpeg_exe())"
Copy-Item $ff "$bin\ffmpeg.exe" -Force
$deno = (Get-Command deno -ErrorAction SilentlyContinue).Source
if (-not $deno) { $deno = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter deno.exe | Select-Object -First 1 -ExpandProperty FullName }
Copy-Item $deno "$bin\deno.exe" -Force

# 2. PyInstaller
Push-Location $root
& $py -m PyInstaller --noconfirm --clean --distpath "$root\dist" --workpath "$root\build" "$PSScriptRoot\sucai.spec"
if ($LASTEXITCODE) { throw "PyInstaller failed" }

# 3. installer
$iscc = "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
& $iscc "$PSScriptRoot\installer.iss"
if ($LASTEXITCODE) { throw "Inno Setup failed" }

# 4. portable zip
$zip = "$root\dist\SucaiGongfang-Portable-$ver.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path "$root\dist\SucaiGongfang\*" -DestinationPath $zip -CompressionLevel Optimal
Pop-Location
Get-ChildItem "$root\dist" -File | Select-Object Name, @{n='MB';e={[math]::Round($_.Length/1MB,1)}}
