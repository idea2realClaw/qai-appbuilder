---
name: Video Download
description: Download videos (YouTube and other sites) via yt-dlp on Windows-on-Snapdragon (ARM64). Handles the modern YouTube anti-bot stack — PO Token (bgutil provider), nsig/n-parameter JS challenge, short-lived rotated cookies, and HLS muxing. Triggers: 'download this video', 'download from youtube', '下载视频', '下载这个视频', 'rip this youtube link'. Use this skill for ANY youtube.com / youtu.be URL or other video-site download request.
tags: video, download, yt-dlp, youtube, ffmpeg, cookies, po-token
use_for: Downloading videos from YouTube and other sites with yt-dlp, including getting past YouTube's PO Token + nsig anti-bot protections and producing a clean, correctly-named final file.
---

# Video Download (yt-dlp on Windows ARM64)

> ## 🚨 READ THIS ENTIRE FILE BEFORE RUNNING ANY yt-dlp COMMAND
> YouTube's 2025+ anti-bot stack is multi-layered. Skipping any layer below produces confusing
> partial failures ("Sign in to confirm you're not a bot", "Only images are available",
> "n challenge solving failed", or a silently-lost output file). Every layer here was learned
> the hard way — do not re-discover them.

---

## ✋ Pre-Flight Self-Check (MANDATORY GATE — answer all before downloading)

| # | Must answer | How |
|---|-------------|-----|
| 1 | Is `yt-dlp` current? | `yt-dlp --version` — YouTube breaks old versions fast; if in doubt `uv pip install -U yt-dlp` |
| 2 | Is the **bgutil PO Token HTTP server** running on port 4416? | `curl -s http://127.0.0.1:4416/ping` (or just try the download; a `TransportError reaching http://127.0.0.1:4416/ping` warning means it is DOWN → start it, see Layer 1) |
| 3 | Is a **JS runtime** available for nsig? | `node --version` (works on this box). Always pass `--js-runtimes node`. |
| 4 | Are **cookies fresh**? | YouTube rotates exported cookies within minutes. Re-extract immediately before the download (Layer 3). Never reuse a `youtube_cookies.txt` from an earlier session without refreshing. |
| 5 | Will the **output filename be ASCII**? | Use an ASCII `-o` name during download (Layer 5). Rename to the real (possibly CJK) title with PowerShell *after* the file exists. |

---

## The 5 Layers of YouTube's Anti-Bot Stack (and the fix for each)

### Layer 1 — PO Token (bgutil provider)
Modern YouTube requires a "PO Token" for both the `player` and `gvs` contexts. yt-dlp gets it
from the **bgutil-ytdlp-pot-provider** plugin, which needs a local HTTP server running.

- Server location: `C:\Users\zhuxi\bgutil-ytdlp-pot-provider\server` (already built: `build/`, `node_modules/` present).
- **Start it as a tracked background process** (do NOT `&`/`nohup`):

```
background_process(
  action="start",
  command="node build/main.js --port 4416",
  workdir="C:\\Users\\zhuxi\\bgutil-ytdlp-pot-provider\\server",
  shell="cmd",
  ready={"port": 4416, "timeout": 30}
)
```

> ⚠️ **Path pitfall**: pass the script as a *relative* path with `workdir` set. Putting the full
> quoted absolute path in `command` gets mangled (quotes become literal, wrong CWD prepended) →
> `MODULE_NOT_FOUND`. The `workdir` + relative-path form above is the one that works.

- Verify: a successful run logs `[pot:bgutil:http] Generating a gvs PO Token for web_safari client via bgutil HTTP server`.
- If you see `No request handlers configured` for the **player** context, that is a symptom of
  Layer 3 (dead cookies) or Layer 4 (wrong client), not a missing server.

### Layer 2 — nsig / n-parameter JS challenge
YouTube scrambles the stream URL's `n` parameter; yt-dlp must run the player's JS to unscramble it.
Symptom when missing: `WARNING: ... n challenge solving failed: Some formats may be missing` and
only `storyboard`/image formats listed.

**Fix**: pass `--js-runtimes node`. Node is at `C:\Users\zhuxi\AppData\Local\QAIModelBuilder\node\node.exe`
and on PATH. (Deno also works but is not installed here.)

### Layer 3 — Cookies (short-lived, rotated by YouTube)
Logged-in cookies raise the bot threshold and unlock formats. YouTube **rotates exported cookies
within minutes** as an anti-scraping measure.

- Symptom of stale cookies: `WARNING: The provided YouTube account cookies are no longer valid.
  They have likely been rotated in the browser` followed by `ERROR: Sign in to confirm you're not a bot`.
- **Fix**: re-extract cookies via CDP from the debug Chrome (port 9222) and download in the SAME
  command so the window is minimal:

```
python scripts/cdp_extract_cookies.py && yt-dlp ... --cookies youtube_cookies.txt ...
```

- `scripts/cdp_extract_cookies.py` (in this skill dir) connects to `ws://127.0.0.1:9222`,
  pulls `Storage.getCookies`, keeps `*.youtube.com` + `*.google.com`, and writes
  `C:\WoS_AI\downloads\youtube_cookies.txt` (Netscape format). It prints a sanity check for the
  key login cookies (`SID`, `HSID`, `SSID`, `APISID`, `SAPISID`, `__Secure-1PSID`, `__Secure-3PSID`)
  — all should read `YES`.
- Requires the `websocket-client` package (`uv pip install --native-tls websocket-client`) and a
  Chrome instance launched with `--remote-debugging-port=9222`.

### Layer 4 — Player client selection (`web_safari`)
The default `web` client is increasingly restricted (forced SABR streaming → formats skipped;
only 360p offered). The **`web_safari`** client yields full HLS (m3u8) ladders up to 1080p+ here.

- Force it with: `--extractor-args "youtube:player_client=web_safari"`
- Confirm with `-F` first: you should see m3u8 rows like `95 mp4 966x720` and `96 mp4 1448x1080`.
- HLS streams are muxed by ffmpeg (present: `ffmpeg 8.1.1`), so `-f "bv*+ba/b"` or a specific
  format id like `-f 96` both work.

### Layer 5 — Output filename encoding (the silent file-loss bug)
The console here is **GBK (cp936)**. When yt-dlp's `[FixupM3u8]` step (ffmpeg `-c copy` remux of
the MPEG-TS-in-MP4 HLS output) runs on a **CJK filename**, the path gets mangled and the final
file can vanish — the 48 MB download completes, ffmpeg fixup starts, but no file remains.

**Fix (proven)**:
1. Download to a plain **ASCII** name: `-o "shei_1998_1080p.mp4" --no-part`
2. Verify with `ffprobe` (see Verify step).
3. Only *then* rename to the real title via PowerShell (handles Unicode correctly):

```
powershell -c "Rename-Item -LiteralPath 'shei_1998_1080p.mp4' -NewName '《谁》谢雨欣 - 将爱情进行到底插曲 (1998).mp4'"
```

> Bonus: web_safari's player response often lacks the title, so yt-dlp falls back to the page's
> "initial data" title — which can be a *recommended/related* video's title, not this video's.
> So do NOT trust yt-dlp's auto filename for CJK content. Get the authoritative title from oEmbed
> (no login needed): `https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<ID>&format=json`

---

## ✅ The One Command That Works (assemble per the layers above)

Working directory: `C:/WoS_AI/downloads` (cookies + scripts live here).

```
python cdp_extract_cookies.py && yt-dlp --no-playlist ^
  --cookies youtube_cookies.txt ^
  --js-runtimes node ^
  --extractor-args "youtube:player_client=web_safari" ^
  -f "bv*+ba/b" ^
  -o "<ascii_name>.mp4" --no-part ^
  "<VIDEO_URL>"
```

- `--no-playlist` — download only the single video, not the auto-generated `RD...` mix/radio playlist.
- `-f "bv*+ba/b"` — best video + best audio merged (or best single file). Pin a specific ladder
  (e.g. `-f 96`) if you want exactly 1080p.
- Run with `shell="cmd"`, `cwd="C:/WoS_AI/downloads"`, generous `timeout` (≥600s).

---

## Verify (always do this before declaring success)

```
ffprobe -v error -show_entries format=duration,size,bit_rate ^
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate ^
  -of default=noprint_wrappers=1 "<file>.mp4"
```

Check: expected `width`/`height` (e.g. 1448×1080), `codec_name` h264 + aac, sane `duration`/`size`.
A file that is dramatically smaller than the download log reported (e.g. 11 MB vs a logged 48 MB)
means you are looking at a **stale file from an earlier attempt**, not this download — re-check the
actual output path and the Layer 5 filename issue.

---

## Troubleshooting Quick Reference

| Symptom | Layer | Fix |
|---------|-------|-----|
| `Error reaching GET http://127.0.0.1:4416/ping (TransportError)` | 1 | Start bgutil server (Layer 1) |
| `MODULE_NOT_FOUND ... main.js` when starting server | 1 | Use `workdir` + relative `build/main.js`, not a quoted absolute path |
| `n challenge solving failed` / only storyboard formats | 2 | Add `--js-runtimes node` |
| `cookies are no longer valid ... rotated` + `Sign in to confirm you're not a bot` | 3 | Re-run `cdp_extract_cookies.py` and download in the same command |
| `Only images are available` / only 360p on `web` | 4 | Use `--extractor-args "youtube:player_client=web_safari"` |
| `No title found in player responses; falling back...` → wrong filename | 4/5 | Get title from oEmbed; use ASCII `-o`, rename after |
| Download hits 100% + `[FixupM3u8]` but final file missing | 5 | ASCII output name during download; rename with PowerShell afterwards |
| Final file much smaller than logged download | 5 | You're viewing a stale file; verify real output path |

---

## Environment Facts (this machine)

- yt-dlp: `2026.07.04` (pip), Python 3.13 ARM64 venv.
- ffmpeg / ffprobe: `8.1.1` (gyan.dev) — on PATH.
- node: `v22.20.0` at `C:\Users\zhuxi\AppData\Local\QAIModelBuilder\node\node.exe`.
- bgutil provider: `C:\Users\zhuxi\bgutil-ytdlp-pot-provider\server` (built).
- GetPOT plugin: `0.3.0`, bgutil provider `1.3.1` (in the venv `site-packages/yt_dlp_plugins/extractor/`).
- Debug Chrome for cookies: remote debugging port `9222`.
- Console codepage: **GBK / cp936** (the reason CJK filenames break ffmpeg fixup).
- Working dir for downloads: `C:/WoS_AI/downloads`.
