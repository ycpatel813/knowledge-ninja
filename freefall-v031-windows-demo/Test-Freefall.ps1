[CmdletBinding()]
param(
    [ValidateRange(1024,65535)][int]$Port = 8799,
    [string]$InstallRoot = (Join-Path $env:ProgramFiles 'Freefall')
)
$ErrorActionPreference = 'Stop'
$client = Join-Path $InstallRoot 'bin\freefall-windows.exe'
$python = Join-Path $InstallRoot 'brain\python\python.exe'
if (-not (Test-Path -LiteralPath $client) -or -not (Test-Path -LiteralPath $python)) {
    throw 'Install the official Windows preview first.'
}
$uri = "ws://127.0.0.1:$Port/v1/session"
if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) {
    throw "Port $Port is already occupied. Pick an unused port; this script will not stop another service."
}
$work = Join-Path $env:TEMP ("FreefallDemo-" + [Guid]::NewGuid().ToString('N'))
New-Item -Path $work -ItemType Directory | Out-Null
$cfg = Join-Path $work 'demo.toml'
Set-Content -LiteralPath $cfg -Value '# isolated offline demo' -Encoding ASCII
$stdout = Join-Path $work 'brain.stdout.txt'
$stderr = Join-Path $work 'brain.stderr.txt'
function Run-Client {
    param([string[]]$Arguments)
    & $client @Arguments
    $script:ClientExit = $LASTEXITCODE
}
Write-Host '1. Verify the expected no-brain error (an unused loopback port).'
Run-Client -Arguments @('--brain',$uri,'--fake')
if ($script:ClientExit -ne 1) { throw "Unexpected no-brain exit: $script:ClientExit" }
Write-Host "Expected exit: $script:ClientExit"
$arguments = @('-I','-B','-m','freefall.cli','serve','--host','127.0.0.1','--port',"$Port",'--provider','fake:demo','--decider','local','--stt','off','--only-named-hosted','--config',('"' + $cfg + '"'))
$p = Start-Process -FilePath $python -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
try {
    $ready = $false
    for ($i=0; $i -lt 40; $i++) {
        if ($p.HasExited) { break }
        $listen = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.OwningProcess -eq $p.Id -and $_.LocalAddress -eq '127.0.0.1' }
        if ($listen) { $ready = $true; break }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ready) { throw 'The isolated brain did not listen. Check its local startup output.' }
    Write-Host "2. Local fake brain LISTENING 127.0.0.1:$Port"
    Run-Client -Arguments @('--brain',$uri,'--fake')
    if ($script:ClientExit -ne 0) { throw "Connection check failed: $script:ClientExit" }
    Write-Host 'Connection-only check exit: 0'
    Write-Host '3. Run a simulated desktop task with the fake provider.'
    Run-Client -Arguments @('--brain',$uri,'--fake','--mode','dry-run','--seconds','20','--text','hi')
    if ($script:ClientExit -ne 0) { throw "Dry run failed: $script:ClientExit" }
    Write-Host 'Synthetic task exit: 0'
    Write-Host 'PASS: offline connection and dry run.'
}
finally {
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue }
    Write-Host 'Stopped only the demo brain process.'
}
