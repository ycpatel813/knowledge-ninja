# uv 0.14 Cache Comparison on Windows

A controlled test on Windows 10 x64 (build 19045) with Python 3.14.3. Two local, loopback-only package indexes serve the same synthetic wheel. All four isolated virtual environments imported the package successfully.

| Version | Copies after using both indexes | Distinct sample payload bytes |
|---|---:|---:|
| uv 0.13.17 | 2 | 4,194,304 (4 MiB) |
| uv 0.14.0 | 1 | 2,097,152 (2 MiB) |

These are copies of the sample payload, not the whole cache size, physical disk allocation, or a speed benchmark. See [the sanitized test output](./windows-result.json).

## Reproduce the test

1. In a **new, empty folder**, save [demo.py](./demo.py) (use **Download raw file**).
2. Download the official `uv-x86_64-pc-windows-msvc.zip` for [0.13.17](https://github.com/astral-sh/uv/releases/tag/0.13.17) and [0.14.0](https://github.com/astral-sh/uv/releases/tag/0.14.0). Compare `Get-FileHash -Algorithm SHA256` against the published checksums. Extract both portable executables next to the script as `0.13.17/uv.exe` and `0.14.0/uv.exe`.
3. From PowerShell in that folder, using Python 3.14 as tested, run:

```powershell
py -3 demo.py
```

4. Read `counts_after_a_and_b[1]` for each version. The script creates disposable environments and isolated caches in the current folder and shuts down the loopback server when done. Start in a new folder to rerun.

No API keys, real package indexes, global uv install, or cache purge are required.
