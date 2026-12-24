# DeskDive 0.4.2 | Knowledge Ninja Windows MCP practical

This original, deterministic Python/Tkinter lab exercises the actual DeskDive MCP server without an LLM API, accounts, browser history or personal files. Tested on Windows x64 on 24 Dec 2026. The app's "Save" updates its in-memory status; it does not write a real note file. Three JPEG outputs come from the actual DeskDive MCP observation response. No external model was used to plan the actions; the client computes normalized coordinates of the known toy controls.

## Download and verify (PowerShell)
Choose the correct release asset from https://github.com/lymvista/DeskDive/releases/tag/v0.4.2.

On Windows x64, from a new empty lab directory:

```powershell
$base = 'https://github.com/lymvista/DeskDive/releases/download/v0.4.2'
$zip = 'deskdive-x86_64-pc-windows-msvc.zip'
Invoke-WebRequest "$base/SHA256SUMS" -OutFile SHA256SUMS
Invoke-WebRequest "$base/$zip" -OutFile $zip
$line = Get-Content SHA256SUMS | Where-Object { $_ -match [regex]::Escape($zip) + '$' }
$want = ($line -split '\s+')[0]
$actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash
if ($actual -ne $want) { throw 'SHA256 mismatch' }
Expand-Archive -LiteralPath $zip -DestinationPath verified
.\verified\deskdive.exe --version
(Get-AuthenticodeSignature -LiteralPath .\verified\deskdive.exe).Status
```

The official ZIP checksum matched; the Windows release executable returned NotSigned. Hash comparison authenticates integrity against the publisher's manifest, not an Authenticode signature. Do not bypass operating-system security or run untrusted software. See official release notes. The lab assumes Windows x64, Python 3 with Tkinter; Python 3.13 was used.

## Diagnostic and optional agent registration
```powershell
.\verified\deskdive.exe doctor --json
.\verified\deskdive.exe self-check --json
```

Optional (only when you intend to modify that agent's own configuration, not needed for this lab): `deskdive connect codex` registers the desktop MCP server. Review the resulting config. `deskdive disconnect codex` removes the registration. The practical does not use this registration or modify existing agent settings.

## Run real local test
Put `lab.py` in the same new folder. Stay on a single display with no private information visible. Escape closes the full-screen toy app; do not interact with other applications during the test. The script confirms the lab owns foreground focus before every observation and action and checks the active window returned by DeskDive. Use a dedicated test desktop for production; the focus check is not a security sandbox.

```powershell
python lab.py .\verified\deskdive.exe
```

The script starts a new isolated profile in the current folder and runs `deskdive mcp --headless` over standard I/O. It sends initialize, notifications/initialized and tools/list, then calls desktop_observe; uses its envelope and normalized coordinates for click, text, click; obtains a fresh observation each time. The app independently checks the exact input and resulting status. It finally calls session_stop and terminates the MCP child.

Expected:
```text
MCP connected: deskdive 0.4.2
Tools: desktop_observe, desktop_act, overlay_annotate, session_status, session_resume, session_stop
INPUT CHECK: 'Meeting notes 2026'
APP RESULT: 'Saved: Meeting notes 2026'
PASS: real DeskDive MCP actions changed the local application
Session stopped
```

Actual point-click verification receipts returned an uncertain verdict ("Screen changed outside the target region"), so the successful app assertion is stronger evidence. Never present an uncertain verification as confident success without a state check. The screenshots are selected stills, not simulated animation or a continuous screen recording.

DeskDive supports local confirmation and physical takeover. Do not automate approval of a risky action. If the foreground changes, a tool is denied, or observations fail, stop and diagnose rather than blindly retry. No model API key is required for this specific MCP test.

On Linux, binaries require glibc 2.39 and a graphical session (X11/Wayland permissions vary). Official Linux archive and checksum also verified on Debian 13. The isolated graphical capability check passed, but cloud IPC restrictions prevented starting MCP there; the complete MCP run was therefore actually performed on Windows.

Sources:
- https://github.com/lymvista/DeskDive
- https://github.com/lymvista/DeskDive/releases/tag/v0.4.2
- https://github.com/lymvista/DeskDive/blob/v0.4.2/docs/cli-and-tui.md
