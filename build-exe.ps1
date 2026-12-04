<#
    把 autoatlas.py 打包成单文件 exe（PyInstaller）

    产物：KK_AnimShader\out\gif2atlas.exe

    用法：
        powershell -ExecutionPolicy Bypass -File .\build-exe.ps1
        powershell -ExecutionPolicy Bypass -File .\build-exe.ps1 -CopyTo "<目录>"
#>
param(
    [string]$CopyTo = ""
)

$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$outDir = Join-Path (Split-Path $here -Parent) "out"
$workDir = Join-Path $env:TEMP "gif2atlas-build"
$specDir = Join-Path $env:TEMP "gif2atlas-spec"

if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir | Out-Null }
if (Test-Path $workDir) { Remove-Item $workDir -Recurse -Force }
if (Test-Path $specDir) { Remove-Item $specDir -Recurse -Force }
New-Item -ItemType Directory -Path $workDir | Out-Null
New-Item -ItemType Directory -Path $specDir | Out-Null

Write-Host "== PyInstaller 打包 =="
& python -m PyInstaller `
    --noconfirm --clean --onefile --console `
    --name gif2atlas `
    --distpath $outDir `
    --workpath $workDir `
    --specpath $specDir `
    (Join-Path $here "autoatlas.py")

if ($LASTEXITCODE -ne 0) { throw "PyInstaller 失败" }

$exe = Join-Path $outDir "gif2atlas.exe"
if (-not (Test-Path $exe)) { throw "没生成 $exe" }

Remove-Item $workDir, $specDir -Recurse -Force -ErrorAction SilentlyContinue
Write-Host ("== 完成: {0}  ({1:N1} MB)" -f $exe, ((Get-Item $exe).Length / 1MB))

if ($CopyTo) {
    if (-not (Test-Path $CopyTo)) { New-Item -ItemType Directory -Path $CopyTo -Force | Out-Null }
    Copy-Item $exe $CopyTo -Force
    Write-Host "== 已复制到 $CopyTo"
}
