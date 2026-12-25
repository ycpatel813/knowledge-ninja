# Freefall Windows 0.3.1 — offline troubleshooting lab

An original Knowledge Ninja practical walkthrough. The Windows client communicates with a local Brain over a WebSocket. The fake provider and fake desktop demonstrate the complete connection and planning flow without using a remote model or controlling your real desktop.

## 1. Install or update
Download the Windows preview MSI and corresponding SHA256SUMS from the [official v0.3.1 release](https://github.com/walidboulanouar/freefall/releases/tag/v0.3.1). The installer is unsigned. Compare the SHA-256 to the exact release entry and follow the normal Windows installer prompts. Do not disable Windows protections. Do not install if the checksum does not match.

```powershell
Get-FileHash .\Freefall-windows-x64.msi -Algorithm SHA256
Get-Content .\SHA256SUMS | Select-String 'Freefall-windows-x64.msi'
```
Expected checksum for the v0.3.1 file we tested: `B77BCDE14680B6ED3BDC911CBBB604E88D149E8F4D581507BFBB9A40CF45CDDC`. The release checksum is authoritative; do not reuse this value for a different version.

## 2. Two-terminal lab (Windows PowerShell)
Choose an unused port, for example 8799. Default port is 8765. If something else already owns either port, use a different port consistently; do not kill unrelated services.

Terminal 1:
```powershell
& "$env:ProgramFiles\Freefall\freefall-brain.cmd" `
  --host 127.0.0.1 --port 8799 `
  --provider fake:demo --decider local --stt off --only-named-hosted
```
Wait for the Brain to listen. Terminal 2:
```powershell
Test-NetConnection 127.0.0.1 -Port 8799
& "$env:ProgramFiles\Freefall\bin\freefall-windows.exe" `
  --brain ws://127.0.0.1:8799/v1/session --fake
```
No text means connection check only: expect `connected, no screen sent` and exit 0. Then:
```powershell
& "$env:ProgramFiles\Freefall\bin\freefall-windows.exe" `
  --brain ws://127.0.0.1:8799/v1/session `
  --fake --mode dry-run --seconds 20 --text hi
$LASTEXITCODE
```
The fake client and fake model operate on a simulated desktop. No real app is changed. End the Brain with Ctrl+C in Terminal 1.

## 3. Repeatable isolated lab
Open PowerShell in this directory. If your local execution policy permits running a trusted local script, run:
```powershell
.\Test-Freefall.ps1
```
No key required. This original script checks an unused loopback port, starts its own temporary fake Brain, waits for it to listen, checks the connection and runs the simulated task, then stops only that process. No system security settings are changed. The script doesn't download or install anything. If your organization prohibits script execution use the two-terminal commands above.

## 4. Troubleshooting
- **10061:** no listener at the chosen socket. Start Brain, confirm port and host match, then reconnect.
- **Port already used / HTTP 404:** verify which port the Brain serves. Use an unused loopback port, not an unrelated service.
- **Provider:** use provider:model, not only a vendor name. For example `fake:demo` is the offline provider. Actual hosted models require that provider's configured access and model availability. Do not add real API credentials into examples or source code.
- **0.3.1 preview:** verified new startup message for a missing model name. On the test PC an incomplete Gemini setup also failed because the key was absent. This is not a hosted Gemini demonstration. The wire greeting still reports freefall/0.2, separate from the installed MSI version.
- **Real app:** dry-run is default; background mode requires `--private APP` and acts on the bound app. The simulated test here does not demonstrate real screen or mouse control. Follow the project docs and explicit consent for real sessions.

## Actual observed results (25 Dec 2026, Windows)
- Registry before: Freefall 0.2.0; verified 0.3.1 upgrade installer exit 0, registry 0.3.1.
- Explicit connection to stopped brain: OS error 10061, exit 1.
- Fake brain listened on loopback: connection-only check exit 0.
- Synthetic dry-run: five command results `ok=true`, dry-run reply, exit 0.
- Test brain stopped and port no longer listening.

## References
- [Freefall 0.3.1 release](https://github.com/walidboulanouar/freefall/releases/tag/v0.3.1)
- [Freefall 0.3.0 release](https://github.com/walidboulanouar/freefall/releases/tag/v0.3.0)
- [Windows client docs at 0.3.1](https://github.com/walidboulanouar/freefall/blob/v0.3.1/clients/windows/README.md)
- [Upstream startup failure issue #1213](https://github.com/walidboulanouar/freefall/issues/1213)
- [Security policy](https://github.com/walidboulanouar/freefall/security)

The exact script body was executed as a PowerShell script block on the Windows test PC; all three assertions passed and the overall exit code was 0. See ACTUAL-RESULTS.txt for selected verified output. No live GUI task or hosted model was used.
