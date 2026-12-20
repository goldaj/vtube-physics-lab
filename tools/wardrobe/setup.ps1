[CmdletBinding()]
param(
    [string]$Root = 'D:\Codex',
    [string]$ProfilePath,
    [string]$Adapter,
    [string]$Core,
    [string]$SkillRoot = $(if ($env:CODEX_HOME) { Join-Path $env:CODEX_HOME 'skills' } else { Join-Path $HOME '.codex\skills' }),
    [switch]$LinkSkill,
    [switch]$UseInstalled
)
$ErrorActionPreference = 'Stop'
$lab = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '..\..')).FullName
$studio = Join-Path $Root 'tools\vtube-physics-lab'
$env:TEMP = Join-Path $Root 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $Root 'caches\pip'
$env:PIP_DISABLE_PIP_VERSION_CHECK = '1'
$env:npm_config_cache = Join-Path $Root 'caches\npm'
$env:npm_config_update_notifier = 'false'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$environment = Join-Path $studio 'wardrobe-py311'
$python = Join-Path $environment 'Scripts\python.exe'
foreach ($folder in @($env:TEMP, $studio, $env:PIP_CACHE_DIR, $env:npm_config_cache)) {
    [void][IO.Directory]::CreateDirectory($folder)
}
if (!$UseInstalled) {
    if (!(Test-Path -LiteralPath $python)) {
        & py -3.11 -m venv $environment
        if ($LASTEXITCODE) { throw 'Python 3.11 required' }
    }
    & $python -m pip install -q -r (Join-Path $PSScriptRoot 'requirements.txt')
    if ($LASTEXITCODE) { throw 'Python dependencies' }
    & npm.cmd ci --prefix $PSScriptRoot --no-fund --no-audit --ignore-scripts
    if ($LASTEXITCODE) { throw 'Node dependencies' }
}
& $python (Join-Path $PSScriptRoot 'preflight.py')
if ($LASTEXITCODE) { throw 'Preflight failed' }
$path = Join-Path $studio 'atelier.local.json'
$prefs = @{python=$python; temp=$env:TEMP; cache=$env:PIP_CACHE_DIR}
if (Test-Path -LiteralPath $path) {
    $old = Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($k in @('profile','adapter','core')) { if ($old.$k) { $prefs[$k] = $old.$k } }
}
if ($ProfilePath) {
    $next = (Get-Item -LiteralPath $ProfilePath).FullName
    if ($next -ne $prefs.profile) { $prefs.Remove('adapter') }
    $prefs.profile = $next
}
if ($Adapter) {
    if (!(Test-Path -LiteralPath (Join-Path $Adapter 'wardrobe_adapter.py'))) { throw 'Unknown adapter' }
    $prefs.adapter = (Get-Item -LiteralPath $Adapter).FullName
}
if ($Core) { $prefs.core = (Get-Item -LiteralPath $Core).FullName }
if ($LinkSkill) {
    $target = (Get-Item -LiteralPath (Join-Path $lab 'skills\live2d-outfit')).FullName
    [void][IO.Directory]::CreateDirectory($SkillRoot)
    $link = Join-Path $SkillRoot 'live2d-outfit'
    if (Test-Path -LiteralPath $link) {
        $item = Get-Item -LiteralPath $link -Force
        if ($item.LinkType -ne 'Junction' -or $item.Target -notcontains $target) {
            throw 'Different skill already present, no replacement made'
        }
    } else {
        [void](New-Item -ItemType Junction -Path $link -Target $target)
    }
}
[IO.File]::WriteAllText($path, ($prefs | ConvertTo-Json), [Text.UTF8Encoding]::new($false))
Write-Output 'Atelier ready. Local settings stay outside the repository.'
