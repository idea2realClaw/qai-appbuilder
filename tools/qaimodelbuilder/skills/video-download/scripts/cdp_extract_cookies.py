"""Extract YouTube/Google login cookies via Chrome DevTools Protocol (CDP).

The debug Chrome (launched with --remote-debugging-port=9222) already decrypts
app-bound cookies itself; CDP returns plaintext values, so we just read them and
write a Netscape-format cookie file that yt-dlp can consume with --cookies.

Usage:
    python cdp_extract_cookies.py [--port 9222] [--out C:/WoS_AI/downloads/youtube_cookies.txt]

Requires: websocket-client  (uv pip install --native-tls websocket-client)

NOTE: YouTube rotates exported cookies within minutes. Run this immediately before
the yt-dlp download, ideally chained in the same shell command:
    python cdp_extract_cookies.py && yt-dlp --cookies <out> ...
"""
import argparse
import json
import time
import urllib.request

import websocket


def fetch_cookies(port: int):
    resp = urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=10)
    info = json.loads(resp.read())
    browser_ws = info["webSocketDebuggerUrl"]
    print("Browser:", info.get("Browser"))

    ws = websocket.create_connection(browser_ws, timeout=20)
    try:
        # Browser-level cookie retrieval: Storage.getCookies is preferred; fall back
        # to the older Network.getAllCookies on builds that lack it.
        cookies = None
        for i, method in enumerate(["Storage.getCookies", "Network.getAllCookies"], start=1):
            ws.send(json.dumps({"id": i, "method": method, "params": {}}))
            deadline = time.time() + 20
            while time.time() < deadline:
                msg = json.loads(ws.recv())
                if msg.get("id") == i:
                    if "error" in msg:
                        print(f"{method} error:", msg["error"])
                    else:
                        cookies = msg["result"]["cookies"]
                        print(f"Got cookies via {method}")
                    break
            if cookies is not None:
                break
    finally:
        ws.close()

    if cookies is None:
        raise SystemExit("Failed to get cookies from the browser")
    return cookies


def write_netscape(cookies, out_path: str):
    # Keep only the YouTube/Google login-session cookies.
    kept = [
        c for c in cookies
        if c["domain"].endswith("youtube.com") or c["domain"].endswith("google.com")
    ]
    print(f"Total cookies: {len(cookies)}")
    print(f"YouTube/Google cookies: {len(kept)}")

    count = 0
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Netscape HTTP Cookie File\n")
        for c in kept:
            if not c["value"]:
                continue
            domain = c["domain"]
            include_subdomains = "TRUE" if domain.startswith(".") else "FALSE"
            path = c.get("path", "/")
            secure = "TRUE" if c.get("secure") else "FALSE"
            expires = int(c.get("expires", 0)) if c.get("expires", -1) > 0 else 0
            f.write(
                f"{domain}\t{include_subdomains}\t{path}\t{secure}\t"
                f"{expires}\t{c['name']}\t{c['value']}\n"
            )
            count += 1

    print(f"Wrote {count} cookies to {out_path}")
    # Sanity: report whether the key login cookies are present.
    names = {c["name"] for c in kept}
    for key in ["SID", "HSID", "SSID", "APISID", "SAPISID", "__Secure-1PSID", "__Secure-3PSID"]:
        print(f"  {key}: {'YES' if key in names else 'no'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=9222, help="Chrome remote debugging port")
    ap.add_argument(
        "--out",
        default=r"C:\WoS_AI\downloads\youtube_cookies.txt",
        help="Output Netscape cookie file path",
    )
    args = ap.parse_args()

    cookies = fetch_cookies(args.port)
    write_netscape(cookies, args.out)


if __name__ == "__main__":
    main()
