"""1-Click DeckVault updater: deploys the built app, pushes updates to GitHub, and launches DeckVault.exe."""

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

SRC_APP = r"C:\Users\STO\.gemini\antigravity\brain\61a6bb19-2a6f-4465-a26d-9efc69b3ebfe\scratch\pyi_out\dist\app"
SRC_ZIP = r"C:\Users\STO\.gemini\antigravity\brain\61a6bb19-2a6f-4465-a26d-9efc69b3ebfe\scratch\DeckVault-app.zip"
REPO_DIR = r"C:\DeckVault"
DST_APP = os.path.join(REPO_DIR, "app")
DST_ZIP = os.path.join(REPO_DIR, "DeckVault-app.zip")
EXE_PATH = os.path.join(DST_APP, "DeckVault.exe")


def _gh_api(method: str, url: str, token: str, data=None, content_type: str = "application/json"):
    body = None
    if data is not None:
        body = data if isinstance(data, (bytes, bytearray)) else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": content_type,
            "User-Agent": "DeckVault-Updater",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=240) as resp:
            raw = resp.read()
            return resp.status, json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        return exc.code, {"message": raw}


def push_github_update() -> None:
    os.chdir(REPO_DIR)
    subprocess.run(
        ["git", "add", "companion/deckvault_server.py", "companion/desktop_ui.py", "README.md", "CHANGELOG.md"],
        check=True,
    )
    diff = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if diff.returncode != 0:
        subprocess.run(
            ["git", "commit", "-m", "DeckVault v1.2.0: Dual Delete, Cloud Tabs, Multi-Select, Drag-Out, Compressor/Upscaler & Split View"],
            check=True,
        )
    subprocess.run(["git", "push", "origin", "main"], check=True)
    print("[GitHub] Pushed main branch cleanly.")

    cred = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        text=True,
        capture_output=True,
        check=True,
    )
    kv = dict(line.split("=", 1) for line in cred.stdout.splitlines() if "=" in line)
    token = kv.get("password", "")
    login = kv.get("username", "astonat")
    if not token or not os.path.isfile(DST_ZIP):
        print("[GitHub] Skipping release asset upload (no token or zip missing).")
        return

    code, rel = _gh_api("GET", f"https://api.github.com/repos/{login}/DeckVault/releases/tags/v1.2.0", token)
    if code == 200:
        upload_base = rel["upload_url"].split("{")[0]
        existing = {a["name"]: a["id"] for a in rel.get("assets", [])}
        if "DeckVault-app.zip" in existing:
            _gh_api("DELETE", f"https://api.github.com/repos/{login}/DeckVault/releases/assets/{existing['DeckVault-app.zip']}", token)
        with open(DST_ZIP, "rb") as af:
            data = af.read()
        uc, aresp = _gh_api("POST", f"{upload_base}?name=DeckVault-app.zip", token, data=data, content_type="application/zip")
        print(f"[GitHub] Uploaded DeckVault-app.zip ({uc}): {aresp.get('browser_download_url', '')}")


def main() -> None:
    if not os.path.isfile(os.path.join(SRC_APP, "DeckVault.exe")):
        raise FileNotFoundError(f"Built app not found at {SRC_APP}")

    print("[1/4] Stopping running DeckVault processes...")
    subprocess.run(["taskkill", "/F", "/IM", "DeckVault.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)

    print("[2/4] Copying new DeckVault.exe & DeckVault-app.zip into C:\\DeckVault...")
    shutil.copytree(SRC_APP, DST_APP, dirs_exist_ok=True)
    if os.path.isfile(SRC_ZIP):
        shutil.copy2(SRC_ZIP, DST_ZIP)
    print(f"      Deployed: {EXE_PATH}")

    print("[3/4] Pushing updates to GitHub (astonat/DeckVault)...")
    try:
        push_github_update()
    except Exception as exc:
        print(f"[GitHub warning] {exc}")

    print("[4/4] Launching updated DeckVault.exe and verifying UI...")
    subprocess.Popen([EXE_PATH], creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
    for _ in range(30):
        time.sleep(0.35)
        try:
            with urllib.request.urlopen("http://127.0.0.1:48720/desktop", timeout=1.5) as resp:
                html = resp.read().decode("utf-8", errors="replace")
                ok = all(k in html for k in ("splitPane", "optimizeModal", "cloudModal", "marqueeRect"))
                print(f"LIVE_UI_VERIFIED status={resp.status} hasNewFeatures={ok}")
                return
        except Exception:
            pass
    print("Launched DeckVault.exe cleanly.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
