"""DeckVault PC & Laptop Companion Server.

Provides fast disk-usage indexing, media metadata probing, video thumbnail &
storyboard sprite generation, HTTP byte-range media streaming, LAN UDP
auto-discovery, and atomic lossless/compressed video trimming that overwrites
the original file (optionally moving the replaced original to the Recycle Bin).
"""

from __future__ import annotations

import argparse
from collections import deque
import ctypes
from ctypes import wintypes
import concurrent.futures
import gc
import hashlib
import io
from http import HTTPStatus
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import queue
import re
import secrets
import shutil
import socket
import sqlite3
import struct
import subprocess
import sys
import threading
import time
from typing import Any
from urllib.parse import parse_qs, quote as url_quote, urlparse
import urllib.error
import urllib.request
import uuid
import zipfile
from desktop_ui import DESKTOP_APP_HTML
from player_ui import POPOUT_PLAYER_HTML


APP_VERSION = "1.8.5"
GITHUB_REPO = "astonat/DeckVault"
DEFAULT_HTTP_PORT = 48720
DEFAULT_UDP_PORT = 48721
DISCOVERY_MAGIC = b"DECKVAULT_DISCOVER_V1"
SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0

_MEDIA_MIME_MAP: dict[str, str] = {
    ".mp4": "video/mp4",
    ".m4v": "video/x-m4v",
    ".mov": "video/quicktime",
    ".mkv": "video/x-matroska",
    ".webm": "video/webm",
    ".avi": "video/x-msvideo",
    ".ts": "video/mp2t",
    ".m2ts": "video/mp2t",
    ".mts": "video/mp2t",
    ".flv": "video/x-flv",
    ".wmv": "video/x-ms-wmv",
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".aac": "audio/aac",
    ".wav": "audio/wav",
    ".flac": "audio/flac",
    ".ogg": "audio/ogg",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".heic": "image/heic",
    ".heif": "image/heif",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


class HlsSessionManager:
    """Manages on-demand Apple HLS transcode/remux sessions for iOS AVPlayer."""

    def __init__(self, media: Any) -> None:
        self.media = media
        self.root = Path.home() / ".deckvault" / "hls_cache"
        self.lock = threading.Lock()
        self.sessions: dict[str, dict[str, Any]] = {}
        try:
            shutil.rmtree(self.root, ignore_errors=True)
            self.root.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def _cleanup_locked(self, now: float, keep_key: str | None = None) -> None:
        expired = [
            k for k, s in self.sessions.items()
            if k != keep_key and (now - float(s.get("last_access", 0.0))) > 900.0
        ]
        for k in expired:
            self._remove_session_locked(k)
        while len(self.sessions) > 3:
            candidates = [k for k in self.sessions.keys() if k != keep_key]
            if not candidates:
                break
            oldest = min(candidates, key=lambda k: float(self.sessions[k].get("last_access", 0.0)))
            self._remove_session_locked(oldest)

    def _remove_session_locked(self, key: str) -> None:
        sess = self.sessions.pop(key, None)
        if not sess:
            return
        _terminate_process_tree(sess.get("proc"))
        try:
            shutil.rmtree(sess["dir"], ignore_errors=True)
        except Exception:
            pass

    def ensure_playlist(self, key: str, file_path: str) -> Path:
        if not re.fullmatch(r"[a-zA-Z0-9_-]{6,40}", key):
            raise ValueError("Invalid HLS stream key")
        if not self.media.ffmpeg:
            raise RuntimeError("FFmpeg required for HLS streaming")
        if not os.path.isfile(file_path):
            raise FileNotFoundError("File not found")

        st = os.stat(file_path)
        sig = f"{file_path}|{st.st_mtime_ns}|{st.st_size}"
        now = time.time()

        with self.lock:
            existing = self.sessions.get(key)
            if existing and existing.get("sig") == sig:
                existing["last_access"] = now
                playlist = existing["dir"] / "index.m3u8"
                proc = existing.get("proc")
            else:
                if existing:
                    self._remove_session_locked(key)
                self._cleanup_locked(now, keep_key=key)
                cache_dir = self.root / key
                shutil.rmtree(cache_dir, ignore_errors=True)
                cache_dir.mkdir(parents=True, exist_ok=True)
                playlist = cache_dir / "index.m3u8"

                meta = self.media.probe_video(file_path)
                vcodec = str(meta.get("videoCodec") or "").lower()
                acodec = str(meta.get("audioCodec") or "").lower()
                fps = float(meta.get("fps") or 0.0)
                can_copy_video = vcodec in ("h264", "avc1", "avc") and fps <= 90.0
                can_copy_audio = acodec in ("aac", "mp4a")

                cmd = [
                    self.media.ffmpeg, "-y", "-err_detect", "ignore_err",
                    "-fflags", "+genpts",
                    "-i", file_path,
                    "-map", "0:v:0", "-map", "0:a:0?",
                ]
                if can_copy_video:
                    cmd.extend(["-c:v", "copy", "-bsf:v", "h264_mp4toannexb"])
                else:
                    vf = "scale=trunc(iw/2)*2:trunc(ih/2)*2"
                    if fps > 90.0:
                        vf += ",fps=60"
                    cmd.extend([
                        "-threads", "0", "-vf", vf,
                        "-c:v", "libx264", "-preset", "ultrafast",
                        "-crf", "23", "-g", "48", "-keyint_min", "48", "-pix_fmt", "yuv420p",
                    ])
                if can_copy_audio:
                    cmd.extend(["-c:a", "copy"])
                else:
                    cmd.extend(["-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000"])
                cmd.extend([
                    "-f", "hls",
                    "-hls_time", "2",
                    "-hls_list_size", "0",
                    "-hls_playlist_type", "event",
                    "-hls_flags", "independent_segments+append_list",
                    "-hls_segment_filename", str(cache_dir / "seg_%05d.ts"),
                    str(playlist),
                ])
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=SUBPROCESS_FLAGS,
                )
                self.sessions[key] = {
                    "sig": sig,
                    "dir": cache_dir,
                    "proc": proc,
                    "last_access": now,
                }

        deadline = time.time() + 10.0
        while time.time() < deadline:
            if playlist.is_file():
                try:
                    txt = playlist.read_text(encoding="utf-8", errors="replace")
                    if ".ts" in txt:
                        return playlist
                except Exception:
                    pass
            if proc is not None and proc.poll() is not None:
                break
            time.sleep(0.1)

        if playlist.is_file():
            return playlist
        raise RuntimeError("HLS stream initialization timed out")

    def get_segment(self, key: str, seg_name: str) -> Path | None:
        if not re.fullmatch(r"[a-zA-Z0-9_-]{6,40}", key):
            return None
        if not re.fullmatch(r"seg_\d{5}\.ts", seg_name):
            return None
        with self.lock:
            sess = self.sessions.get(key)
            if sess:
                sess["last_access"] = time.time()
                seg_path = sess["dir"] / seg_name
            else:
                seg_path = self.root / key / seg_name
        return seg_path if seg_path.is_file() else None


class IosMp4ExportManager:
    """Builds and caches iPhone Photos-compatible MP4 files (H.264/hvc1 + AAC + faststart)."""

    MAX_CACHE_FILES = 3
    MAX_CACHE_BYTES = 2 * 1024 * 1024 * 1024

    def __init__(self, media: Any) -> None:
        self.media = media
        self.root = Path.home() / ".deckvault" / "ios_mp4_cache"
        self.lock = threading.Lock()
        self.key_locks: dict[str, threading.Lock] = {}
        try:
            self.root.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def _lock_for(self, key: str) -> threading.Lock:
        with self.lock:
            lk = self.key_locks.get(key)
            if lk is None:
                lk = threading.Lock()
                self.key_locks[key] = lk
            return lk

    def _prune(self, keep_path: Path | None = None) -> None:
        try:
            files = [p for p in self.root.glob("*.mp4") if p.is_file()]
            entries: list[tuple[float, int, Path]] = []
            total = 0
            for p in files:
                try:
                    st = p.stat()
                    total += st.st_size
                    entries.append((st.st_mtime, st.st_size, p))
                except OSError:
                    continue
            entries.sort(key=lambda e: e[0])
            while len(entries) > self.MAX_CACHE_FILES or total > self.MAX_CACHE_BYTES:
                if not entries:
                    break
                mtime, sz, victim = entries.pop(0)
                if keep_path is not None and victim.resolve() == keep_path.resolve():
                    if not entries:
                        break
                    entries.append((mtime, sz, victim))
                    continue
                try:
                    victim.unlink(missing_ok=True)
                    total -= sz
                except OSError:
                    pass
        except Exception:
            pass

    def _probe_stream_details(self, file_path: str) -> tuple[str, str]:
        if not self.media.ffprobe:
            return "", ""
        cmd = [
            self.media.ffprobe, "-v", "quiet", "-print_format", "json",
            "-show_streams", "-select_streams", "v:0", file_path,
        ]
        try:
            out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=15, creationflags=SUBPROCESS_FLAGS)
            parsed = json.loads(out.decode("utf-8", errors="replace"))
            streams = parsed.get("streams") or []
            if streams:
                v0 = streams[0]
                return str(v0.get("pix_fmt") or "").lower(), str(v0.get("codec_tag_string") or "").lower()
        except Exception:
            pass
        return "", ""

    def ensure_ios_mp4(self, file_path: str) -> Path:
        if not self.media.ffmpeg:
            raise RuntimeError("FFmpeg required for iOS MP4 conversion")
        if not os.path.isfile(file_path):
            raise FileNotFoundError("File not found")

        st = os.stat(file_path)
        sig_raw = f"{os.path.abspath(file_path).lower()}|{st.st_mtime_ns}|{st.st_size}"
        key = hashlib.sha256(sig_raw.encode("utf-8")).hexdigest()[:32]
        out_path = self.root / f"{key}.mp4"

        key_lock = self._lock_for(key)
        with key_lock:
            if out_path.is_file() and out_path.stat().st_size > 0:
                try:
                    os.utime(out_path, None)
                except OSError:
                    pass
                return out_path

            self.root.mkdir(parents=True, exist_ok=True)
            meta = self.media.probe_video(file_path, st)
            vcodec = str(meta.get("videoCodec") or "").lower()
            acodec = str(meta.get("audioCodec") or "").lower()
            fps = float(meta.get("fps") or 0.0)
            ext = os.path.splitext(file_path)[1].lower()
            pix_fmt, _ = self._probe_stream_details(file_path)

            can_copy_h264 = (
                vcodec in ("h264", "avc1", "avc")
                and pix_fmt in ("yuv420p", "yuvj420p")
                and fps <= 60.5
                and ext in (".mp4", ".m4v", ".mov", ".mkv", ".ts", ".m2ts", ".mts")
            )
            can_copy_hevc = (
                vcodec in ("hevc", "h265", "hvc1", "hev1")
                and pix_fmt in ("yuv420p", "yuv420p10le")
                and fps <= 60.5
                and ext in (".mp4", ".m4v", ".mov", ".mkv", ".ts", ".m2ts", ".mts")
            )
            can_copy_audio = acodec in ("aac", "mp4a")

            tmp_path = self.root / f".{key}.{threading.get_ident()}.tmp.mp4"
            cmd = [
                self.media.ffmpeg, "-y", "-err_detect", "ignore_err",
                "-fflags", "+genpts",
                "-i", file_path,
                "-map", "0:v:0", "-map", "0:a:0?",
            ]
            if can_copy_h264:
                cmd.extend(["-c:v", "copy"])
            elif can_copy_hevc:
                cmd.extend(["-c:v", "copy", "-tag:v", "hvc1"])
            else:
                vf = "scale=trunc(iw/2)*2:trunc(ih/2)*2"
                if fps > 60.5:
                    vf += ",fps=60"
                cmd.extend([
                    "-threads", "0", "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
                ])

            if can_copy_audio:
                cmd.extend(["-c:a", "copy"])
                if ext in (".ts", ".m2ts", ".mts"):
                    cmd.extend(["-bsf:a", "aac_adtstoasc"])
            else:
                cmd.extend(["-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000"])

            cmd.extend(["-f", "mp4", "-movflags", "+faststart", str(tmp_path)])
            try:
                subprocess.run(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=True,
                    timeout=600,
                    creationflags=SUBPROCESS_FLAGS,
                )
                if not tmp_path.is_file() or tmp_path.stat().st_size == 0:
                    raise RuntimeError("FFmpeg produced an empty MP4")
                os.replace(tmp_path, out_path)
            except Exception:
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass
                raise
            self._prune(keep_path=out_path)
            return out_path


def _terminate_process_tree(proc: subprocess.Popen | None) -> None:
    """Terminate an active child process (and its full process tree on Windows) immediately."""
    if proc is None:
        return
    try:
        if os.name == "nt" and proc.pid:
            try:
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=SUBPROCESS_FLAGS,
                    timeout=5,
                )
            except Exception:
                pass
        try:
            proc.terminate()
        except Exception:
            pass
        try:
            if proc.poll() is None:
                proc.kill()
        except Exception:
            pass
    except Exception:
        pass

VIDEO_EXTS = {
    ".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v", ".wmv", ".flv",
    ".ts", ".m2ts", ".mts", ".3gp", ".mpg", ".mpeg", ".vob",
}
IMAGE_EXTS = {
    ".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".heic", ".heif", ".avif", ".tiff",
}
AUDIO_EXTS = {
    ".mp3", ".flac", ".wav", ".m4a", ".aac", ".ogg", ".opus", ".wma",
}

APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
CONFIG_DIR = Path.home() / ".deckvault"
CONFIG_PATH = CONFIG_DIR / "config.json"
CACHE_DB_PATH = CONFIG_DIR / "cache.db"
THUMBS_DIR = CONFIG_DIR / "thumbs"
STORYBOARDS_DIR = CONFIG_DIR / "storyboards"
FRAMES_DIR = CONFIG_DIR / "frames"


def detect_windows_drives() -> list[str]:
    """Return fixed/removable/cloud Windows drive roots such as ['C:\\', 'D:\\', 'I:\\']."""
    if os.name != "nt":
        return [str(Path.home())]
    drives: list[str] = []
    bitmask = ctypes.windll.kernel32.GetLogicalDrives()
    for i in range(26):
        if bitmask & (1 << i):
            letter = chr(ord("A") + i)
            root = f"{letter}:\\"
            drive_type = ctypes.windll.kernel32.GetDriveTypeW(root)
            # 2 = removable, 3 = fixed, 4 = network / cloud virtual drive (e.g. Google Drive)
            if drive_type in (2, 3, 4) and os.path.exists(root):
                drives.append(root)
    return drives or [str(Path.home())]


def get_drive_volume_label(drive_root: str) -> str:
    """Return the Windows volume label for a drive root, or empty string."""
    if os.name != "nt":
        return ""
    buf = ctypes.create_unicode_buffer(261)
    res = ctypes.windll.kernel32.GetVolumeInformationW(
        drive_root, buf, len(buf), None, None, None, None, 0
    )
    return buf.value if res else ""


def send_to_recycle_bin(file_path: str) -> None:
    """Move a file or folder to the Windows Recycle Bin silently using SHFileOperationW."""
    clean_path = os.path.abspath(file_path).rstrip("\\/")
    if len(clean_path) == 2 and clean_path[1] == ":":
        clean_path += "\\"
    if os.name != "nt":
        if os.path.isdir(clean_path):
            shutil.rmtree(clean_path)
        else:
            os.remove(clean_path)
        return

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [
            ("hwnd", wintypes.HWND),
            ("wFunc", wintypes.UINT),
            ("pFrom", wintypes.LPCWSTR),
            ("pTo", wintypes.LPCWSTR),
            ("fFlags", ctypes.c_uint16),
            ("fAnyOperationsAborted", wintypes.BOOL),
            ("hNameMappings", ctypes.c_void_p),
            ("lpszProgressTitle", wintypes.LPCWSTR),
        ]

    FO_DELETE = 0x0003
    FOF_SILENT = 0x0004
    FOF_NOCONFIRMATION = 0x0010
    FOF_ALLOWUNDO = 0x0040
    FOF_NOERRORUI = 0x0400

    # Double null-terminated path list required by SHFileOperationW
    double_null_path = clean_path + "\0\0"
    last_rc = 0
    for attempt in range(5):
        op = SHFILEOPSTRUCTW()
        op.hwnd = None
        op.wFunc = FO_DELETE
        op.pFrom = double_null_path
        op.pTo = None
        op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_NOERRORUI | FOF_SILENT
        op.fAnyOperationsAborted = False
        op.hNameMappings = None
        op.lpszProgressTitle = None
        last_rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
        if last_rc == 0 and not op.fAnyOperationsAborted:
            return
        if attempt < 4:
            gc.collect()
            time.sleep(0.3)
    raise OSError(f"Recycle Bin failed (code {last_rc}) — drive may not support Recycle Bin; use Permanently Delete")


def _resolve_unique_dest(dest_dir: str, raw_name: str, conflict: str = "rename") -> str | None:
    """Resolve destination file path inside dest_dir honoring conflict policy."""
    clean_name = os.path.basename(raw_name.strip())
    if not clean_name or clean_name in (".", ".."):
        raise ValueError("Invalid filename")
    candidate = os.path.join(dest_dir, clean_name)
    if not os.path.exists(candidate) or conflict == "overwrite":
        return candidate
    if conflict == "skip":
        return None
    stem, ext = os.path.splitext(clean_name)
    idx = 1
    while os.path.exists(candidate):
        candidate = os.path.join(dest_dir, f"{stem} ({idx}){ext}")
        idx += 1
    return candidate


def _count_tree_stats(root_dir: str) -> tuple[int, int, int]:
    """Return (total_bytes, file_count, media_count) inside root_dir."""
    total_b, files_n, media_n = 0, 0, 0
    for cur, _, fnames in os.walk(root_dir):
        for fn in fnames:
            fp = os.path.join(cur, fn)
            try:
                total_b += os.path.getsize(fp)
                files_n += 1
                if classify_media_type(fp) in ("video", "image"):
                    media_n += 1
            except OSError:
                pass
    return total_b, files_n, media_n


def _safe_copy_or_move_item(src: str, dst: str, move: bool) -> None:
    """Safely move or copy a file/directory across folders or drives."""
    is_dir = os.path.isdir(src)
    parent = os.path.dirname(dst)
    if is_dir:
        if move:
            try:
                os.replace(src, dst)
                return
            except OSError:
                pass
            shutil.copytree(src, dst, dirs_exist_ok=True)
            shutil.rmtree(src)
        else:
            shutil.copytree(src, dst, dirs_exist_ok=True)
        return

    if move:
        try:
            os.replace(src, dst)
            return
        except OSError:
            pass

    tmp_dst = os.path.join(parent, f".deckvault_tmp_{uuid.uuid4().hex}")
    try:
        shutil.copy2(src, tmp_dst)
        os.replace(tmp_dst, dst)
    except Exception:
        if os.path.exists(tmp_dst):
            try:
                os.remove(tmp_dst)
            except OSError:
                pass
        raise

    if move:
        os.remove(src)


def get_local_ipv4_addresses() -> list[str]:
    """Return non-loopback local IPv4 addresses sorted with typical LAN subnets first."""
    ips: list[str] = []
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except OSError:
        pass

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            primary = s.getsockname()[0]
            if primary not in ips and not primary.startswith("127."):
                ips.insert(0, primary)
            elif primary in ips:
                ips.remove(primary)
                ips.insert(0, primary)
    except OSError:
        pass

    return ips or ["127.0.0.1"]


def classify_media_type(path: str) -> str:
    """Classify a file extension into video, image, audio, or other."""
    ext = os.path.splitext(path)[1].lower()
    if ext in VIDEO_EXTS:
        return "video"
    if ext in IMAGE_EXTS:
        return "image"
    if ext in AUDIO_EXTS:
        return "audio"
    return "other"


def find_binary(name: str) -> str | None:
    """Locate ffmpeg or ffprobe on PATH or common Windows install paths."""
    found = shutil.which(name)
    if found:
        return found
    candidates = [
        rf"C:\ffmpeg\bin\{name}.exe",
        rf"C:\Program Files\ffmpeg\bin\{name}.exe",
        str(Path.home() / "AppData/Local/Microsoft/WinGet/Links" / f"{name}.exe"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


class ServerConfig:
    """Persistent configuration and token registry for the companion server."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.data: dict[str, Any] = {}
        self._roots_cache: list[str] = []
        self._roots_cache_ts: float = 0.0
        self.load_or_init()

    def load_or_init(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        THUMBS_DIR.mkdir(parents=True, exist_ok=True)
        STORYBOARDS_DIR.mkdir(parents=True, exist_ok=True)
        FRAMES_DIR.mkdir(parents=True, exist_ok=True)

        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                self.data = json.load(f)
        else:
            self.data = {}

        changed = False
        defaults = {
            "host_id": str(uuid.uuid4()),
            "device_name": socket.gethostname(),
            "http_port": DEFAULT_HTTP_PORT,
            "udp_port": DEFAULT_UDP_PORT,
            "pin": f"{secrets.randbelow(900000) + 100000}",
            "tokens": [],
            "roots": detect_windows_drives(),
            "space_saved_bytes": 0,
        }
        for k, v in defaults.items():
            if k not in self.data:
                self.data[k] = v
                changed = True

        if changed:
            self.save()

    def save(self) -> None:
        with self._lock:
            self._roots_cache_ts = 0.0
            tmp = CONFIG_PATH.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
            os.replace(tmp, CONFIG_PATH)

    def verify_pin_and_issue_token(self, pin: str, client_name: str) -> str | None:
        with self._lock:
            if str(pin).strip() != str(self.data["pin"]).strip():
                return None
            token = secrets.token_urlsafe(32)
            tokens: list[dict[str, Any]] = self.data.setdefault("tokens", [])
            tokens.append({
                "token": token,
                "client": client_name,
                "created_at": int(time.time()),
            })
            # Keep last 20 tokens
            self.data["tokens"] = tokens[-20:]
        self.save()
        return token

    def is_valid_token(self, token: str | None) -> bool:
        if not token:
            return False
        with self._lock:
            return any(item.get("token") == token for item in self.data.get("tokens", []))

    def rotate_pin(self) -> str:
        with self._lock:
            new_pin = f"{secrets.randbelow(900000) + 100000}"
            self.data["pin"] = new_pin
        self.save()
        return new_pin

    def add_space_saved(self, delta_bytes: int) -> int:
        if delta_bytes <= 0:
            return int(self.data.get("space_saved_bytes", 0))
        with self._lock:
            total = int(self.data.get("space_saved_bytes", 0)) + int(delta_bytes)
            self.data["space_saved_bytes"] = total
        self.save()
        return total

    def get_roots(self) -> list[str]:
        now = time.monotonic()
        with self._lock:
            if self._roots_cache and (now - self._roots_cache_ts) < 5.0:
                return list(self._roots_cache)

        candidates: list[str] = [
            *(self.data.get("roots", []) or []),
            *detect_windows_drives(),
            str(Path.home()),
        ]
        for prov in (self.data.get("cloud_providers", []) or []):
            p = str((prov or {}).get("path", "")).strip()
            if p:
                candidates.append(p)
        gd_dir = str(self.data.get("gdrive_backup_dir", "") or "").strip()
        if gd_dir:
            candidates.append(gd_dir)

        seen: set[str] = set()
        roots: list[str] = []
        for raw in candidates:
            norm = os.path.normpath(str(raw))
            if len(norm) == 2 and norm[1] == ":":
                norm += "\\"
            key = norm.lower()
            if key not in seen and os.path.exists(norm):
                seen.add(key)
                roots.append(norm)
        final_roots = roots or detect_windows_drives()
        with self._lock:
            self._roots_cache = final_roots
            self._roots_cache_ts = now
        return list(final_roots)

    def resolve_safe_path(self, raw_path: str, allow_unc: bool = False) -> str:
        """Normalize and ensure requested path resides inside an allowed root."""
        if not raw_path:
            raise PermissionError("Empty path")
        norm = os.path.normpath(raw_path)
        # Handle bare drive like 'C:' -> 'C:\\'
        if len(norm) == 2 and norm[1] == ":":
            norm = norm + "\\"
        abs_target = os.path.abspath(norm)
        if allow_unc and abs_target.startswith("\\\\") and os.path.exists(abs_target):
            return abs_target
        roots = [os.path.abspath(r) for r in self.get_roots()]
        for root in roots:
            try:
                if os.path.commonpath([abs_target.lower(), root.lower()]) == root.lower():
                    return abs_target
            except ValueError:
                continue
        raise PermissionError(f"Path outside allowed roots: {abs_target}")


class MetadataCache:
    """Thread-safe SQLite cache for ffprobe video/image metadata (persistent WAL connection)."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self._db_path, timeout=15, check_same_thread=False)
        self._init_db()

    def _init_db(self) -> None:
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=NORMAL")
            self._conn.execute("PRAGMA temp_store=MEMORY")
            self._conn.execute("""
                CREATE TABLE IF NOT EXISTS media_meta (
                    path TEXT PRIMARY KEY,
                    mtime_ns INTEGER NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    duration_ms INTEGER NOT NULL,
                    width INTEGER NOT NULL,
                    height INTEGER NOT NULL,
                    fps REAL NOT NULL,
                    video_codec TEXT NOT NULL,
                    audio_codec TEXT NOT NULL,
                    bitrate INTEGER NOT NULL
                )
            """)
            self._conn.commit()

    def get(self, path: str, mtime_ns: int, size_bytes: int) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                """
                SELECT duration_ms, width, height, fps, video_codec, audio_codec, bitrate
                FROM media_meta
                WHERE path = ? AND mtime_ns = ? AND size_bytes = ?
                """,
                (path, mtime_ns, size_bytes),
            ).fetchone()
        if not row:
            return None
        return {
            "durationMs": row[0],
            "width": row[1],
            "height": row[2],
            "fps": row[3],
            "videoCodec": row[4],
            "audioCodec": row[5],
            "bitrate": row[6],
        }

    def put(self, path: str, mtime_ns: int, size_bytes: int, meta: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO media_meta
                (path, mtime_ns, size_bytes, duration_ms, width, height, fps, video_codec, audio_codec, bitrate)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    path,
                    mtime_ns,
                    size_bytes,
                    int(meta.get("durationMs", 0)),
                    int(meta.get("width", 0)),
                    int(meta.get("height", 0)),
                    float(meta.get("fps", 0.0)),
                    str(meta.get("videoCodec", "")),
                    str(meta.get("audioCodec", "")),
                    int(meta.get("bitrate", 0)),
                ),
            )
            self._conn.commit()

    def invalidate(self, path: str) -> None:
        with self._lock:
            self._conn.execute("DELETE FROM media_meta WHERE path = ?", (path,))
            self._conn.commit()


class DiskIndexer:
    """Fast background recursive directory size indexer with incremental updates."""

    SKIP_NAMES = {"$Recycle.Bin", "System Volume Information"}

    def __init__(self, roots_provider) -> None:
        self._roots_provider = roots_provider
        self._lock = threading.RLock()
        # path_lower -> { "size": int, "files": int, "dirs": int, "media": int }
        self._stats: dict[str, dict[str, int]] = {}
        self._scanning = False
        self._last_scan_finished = 0.0
        self._scan_generation = 0

    @staticmethod
    def _key(path: str) -> str:
        return os.path.abspath(path).rstrip("\\/").lower() or path.lower()

    def status(self) -> dict[str, Any]:
        with self._lock:
            return {
                "scanning": self._scanning,
                "indexedDirs": len(self._stats),
                "lastScanEpoch": int(self._last_scan_finished),
            }

    def get_dir_stats(self, path: str) -> dict[str, int] | None:
        with self._lock:
            val = self._stats.get(self._key(path))
            return dict(val) if val else None

    def start_background_scan(self, target_path: str | None = None) -> None:
        t = threading.Thread(
            target=self._run_scan,
            args=(target_path,),
            daemon=True,
            name="DeckVaultIndexer",
        )
        t.start()

    def _run_scan(self, target_path: str | None) -> None:
        with self._lock:
            self._scan_generation += 1
            my_gen = self._scan_generation
            self._scanning = True

        try:
            targets = [target_path] if target_path else self._roots_provider()
            for root in targets:
                if os.path.isdir(root):
                    self._scan_recursive(root, my_gen)
            with self._lock:
                if my_gen == self._scan_generation:
                    self._last_scan_finished = time.time()
        finally:
            with self._lock:
                if my_gen == self._scan_generation:
                    self._scanning = False

    def _scan_recursive(self, path: str, generation: int) -> tuple[int, int, int, int, int]:
        total_size = 0
        total_files = 0
        total_dirs = 0
        total_media = 0
        try:
            latest_mtime_ms = int(os.stat(path, follow_symlinks=False).st_mtime * 1000)
        except OSError:
            latest_mtime_ms = 0

        subdirs: list[str] = []
        try:
            with os.scandir(path) as it:
                for entry in it:
                    name = entry.name
                    if name in self.SKIP_NAMES:
                        continue
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            subdirs.append(entry.path)
                            total_dirs += 1
                            try:
                                latest_mtime_ms = max(latest_mtime_ms, int(entry.stat(follow_symlinks=False).st_mtime * 1000))
                            except OSError:
                                pass
                        elif entry.is_file(follow_symlinks=False):
                            st = entry.stat(follow_symlinks=False)
                            total_size += st.st_size
                            total_files += 1
                            latest_mtime_ms = max(latest_mtime_ms, int(st.st_mtime * 1000))
                            if classify_media_type(name) in ("video", "image"):
                                total_media += 1
                    except OSError:
                        continue
        except OSError:
            return (0, 0, 0, 0, latest_mtime_ms)

        for sub in subdirs:
            s_size, s_files, s_dirs, s_media, s_mtime = self._scan_recursive(sub, generation)
            total_size += s_size
            total_files += s_files
            total_dirs += s_dirs
            total_media += s_media
            latest_mtime_ms = max(latest_mtime_ms, s_mtime)

        with self._lock:
            self._stats[self._key(path)] = {
                "size": total_size,
                "files": total_files,
                "dirs": total_dirs,
                "media": total_media,
                "latestMtimeMs": latest_mtime_ms,
            }
        return (total_size, total_files, total_dirs, total_media, latest_mtime_ms)

    def compute_immediate_if_missing(self, path: str) -> dict[str, int]:
        existing = self.get_dir_stats(path)
        if existing is not None:
            return existing
        s_size, s_files, s_dirs, s_media, s_mtime = self._scan_recursive(path, self._scan_generation)
        return {"size": s_size, "files": s_files, "dirs": s_dirs, "media": s_media, "latestMtimeMs": s_mtime}

    def adjust_ancestors(self, file_path: str, size_delta: int, file_delta: int = 0, media_delta: int = 0) -> None:
        """Immediately propagate size/file changes up the cached ancestor chain."""
        cur = os.path.dirname(os.path.abspath(file_path))
        now_ms = int(time.time() * 1000)
        with self._lock:
            while cur:
                k = self._key(cur)
                if k in self._stats:
                    entry = self._stats[k]
                    entry["size"] = max(0, entry["size"] + size_delta)
                    entry["files"] = max(0, entry["files"] + file_delta)
                    entry["media"] = max(0, entry["media"] + media_delta)
                    entry["latestMtimeMs"] = max(int(entry.get("latestMtimeMs", 0)), now_ms)
                parent = os.path.dirname(cur)
                if parent == cur:
                    break
                cur = parent


def _parse_tag_duration_sec(raw_val: Any) -> float:
    """Parse FFmpeg/Matroska DURATION tags such as '02:47:14.290000000' or numeric seconds."""
    if raw_val is None:
        return 0.0
    txt = str(raw_val).strip()
    if not txt:
        return 0.0
    try:
        v = float(txt)
        return v if v > 0 else 0.0
    except ValueError:
        pass
    m = re.match(r"^(\d+):(\d{1,2}):(\d{1,2}(?:\.\d+)?)", txt)
    if m:
        return int(m.group(1)) * 3600.0 + int(m.group(2)) * 60.0 + float(m.group(3))
    return 0.0


def _fast_ts_info(path: str, size_bytes: int = 0) -> tuple[int, bool, int, int]:
    """Discontinuity- & 33-bit-wrap-proof MPEG-TS (.ts/.m2ts/.mts) duration scanner.

    Returns (duration_ms, pts_monotonic, packet_stride, sync_base_offset).
    Completes in ~3-40 ms even on 7 GB - 50 GB files with zero subprocesses.
    """
    try:
        if size_bytes <= 0:
            size_bytes = os.path.getsize(path)
        if size_bytes < 188 * 12:
            return 0, True, 0, 0
        with open(path, "rb") as fh:
            head = fh.read(min(size_bytes, 65536))
            stride = 0
            base_off = 0
            for cand_stride in (188, 192):
                sync_off = 0 if cand_stride == 188 else 4
                limit = min(max(1, len(head) - cand_stride * 5), cand_stride * 6)
                found = -1
                for off in range(limit):
                    if (
                        off + sync_off + cand_stride * 4 < len(head)
                        and head[off + sync_off] == 0x47
                        and head[off + sync_off + cand_stride] == 0x47
                        and head[off + sync_off + cand_stride * 2] == 0x47
                        and head[off + sync_off + cand_stride * 3] == 0x47
                    ):
                        found = off
                        break
                if found >= 0:
                    stride = cand_stride
                    base_off = found
                    break
            if stride == 0:
                return 0, True, 0, 0
            sync_shift = 0 if stride == 188 else 4

            def read_pts_at(
                target_byte: int,
                window: int = 131072,
                want_last: bool = False,
                pref_pid: int = -1,
            ) -> tuple[float | None, int]:
                aligned = base_off + ((max(base_off, target_byte) - base_off) // stride) * stride
                aligned = max(0, min(max(0, size_bytes - stride), aligned))
                fh.seek(aligned)
                buf = fh.read(min(window, size_bytes - aligned))
                n = len(buf)
                i = 0
                while i + sync_shift < n and buf[i + sync_shift] != 0x47:
                    i += 1
                best_t: float | None = None
                best_pid = -1
                fallback_t: float | None = None
                fallback_pid = -1
                while i + stride <= n:
                    p = i + sync_shift
                    if buf[p] != 0x47:
                        i += 1
                        continue
                    b1 = buf[p + 1]
                    pusi = (b1 & 0x40) != 0
                    pid = ((b1 & 0x1F) << 8) | buf[p + 2]
                    afc = (buf[p + 3] >> 4) & 0x03
                    if pid != 0x1FFF and pid != 0:
                        t_val: float | None = None
                        pos = p + 4
                        if afc in (2, 3) and pos < p + 188:
                            afl = buf[pos]
                            if afl >= 7 and pos + 1 + 6 <= p + 188 and (buf[pos + 1] & 0x10):
                                pcr_b = buf[pos + 2 : pos + 8]
                                pcr_base = (
                                    (pcr_b[0] << 25)
                                    | (pcr_b[1] << 17)
                                    | (pcr_b[2] << 9)
                                    | (pcr_b[3] << 1)
                                    | (pcr_b[4] >> 7)
                                )
                                t_val = pcr_base / 90000.0
                            pos += 1 + afl
                        if pusi and afc in (1, 3) and pos + 14 <= p + 188:
                            if buf[pos] == 0x00 and buf[pos + 1] == 0x00 and buf[pos + 2] == 0x01:
                                sid = buf[pos + 3]
                                if sid == 0xBD or (0xC0 <= sid <= 0xEF) or sid == 0xFD:
                                    pts_dts_flags = (buf[pos + 7] >> 6) & 0x03
                                    if (
                                        pts_dts_flags in (2, 3)
                                        and (buf[pos + 9] & 0x01)
                                        and (buf[pos + 11] & 0x01)
                                        and (buf[pos + 13] & 0x01)
                                    ):
                                        pts = (
                                            (((buf[pos + 9] >> 1) & 0x07) << 30)
                                            | (buf[pos + 10] << 22)
                                            | (((buf[pos + 11] >> 1) & 0x7F) << 15)
                                            | (buf[pos + 12] << 7)
                                            | ((buf[pos + 13] >> 1) & 0x7F)
                                        )
                                        t_val = pts / 90000.0
                        if t_val is not None:
                            if pref_pid < 0 or pid == pref_pid:
                                best_t = t_val
                                best_pid = pid
                                if not want_last:
                                    return best_t, best_pid
                            elif fallback_t is None or want_last:
                                fallback_t = t_val
                                fallback_pid = pid
                    i += stride
                if best_t is not None:
                    return best_t, best_pid
                return fallback_t, fallback_pid

            def read_pts_with_expand(target_byte: int, small_win: int, max_win: int, want_last: bool, pref_pid: int) -> tuple[float | None, int]:
                win = min(size_bytes, small_win)
                while True:
                    off = max(0, target_byte - win) if want_last else target_byte
                    t_res, pid_res = read_pts_at(off, window=win, want_last=want_last, pref_pid=pref_pid)
                    if t_res is not None or win >= min(size_bytes, max_win):
                        return t_res, pid_res
                    win = min(size_bytes, max_win)

            def measure_contiguous_local_rate(target_byte: int, pref_pid: int) -> float:
                win = min(size_bytes, 262144)
                aligned = base_off + ((max(base_off, target_byte) - base_off) // stride) * stride
                aligned = max(0, min(max(0, size_bytes - stride), aligned))
                fh.seek(aligned)
                buf = fh.read(min(win, size_bytes - aligned))
                n = len(buf)
                i = 0
                while i + sync_shift < n and buf[i + sync_shift] != 0x47:
                    i += 1
                active_pid = pref_pid
                pts_points: list[tuple[int, float]] = []
                while i + stride <= n:
                    p = i + sync_shift
                    if buf[p] != 0x47:
                        i += 1
                        continue
                    b1 = buf[p + 1]
                    pusi = (b1 & 0x40) != 0
                    pid = ((b1 & 0x1F) << 8) | buf[p + 2]
                    afc = (buf[p + 3] >> 4) & 0x03
                    if pid != 0x1FFF and pid != 0 and (active_pid < 0 or pid == active_pid):
                        t_val: float | None = None
                        pos = p + 4
                        if afc in (2, 3) and pos < p + 188:
                            afl = buf[pos]
                            if afl >= 7 and pos + 1 + 6 <= p + 188 and (buf[pos + 1] & 0x10):
                                pcr_b = buf[pos + 2 : pos + 8]
                                pcr_base = (
                                    (pcr_b[0] << 25)
                                    | (pcr_b[1] << 17)
                                    | (pcr_b[2] << 9)
                                    | (pcr_b[3] << 1)
                                    | (pcr_b[4] >> 7)
                                )
                                t_val = pcr_base / 90000.0
                            pos += 1 + afl
                        if pusi and afc in (1, 3) and pos + 14 <= p + 188:
                            if buf[pos] == 0x00 and buf[pos + 1] == 0x00 and buf[pos + 2] == 0x01:
                                sid = buf[pos + 3]
                                if sid == 0xBD or (0xC0 <= sid <= 0xEF) or sid == 0xFD:
                                    pts_dts_flags = (buf[pos + 7] >> 6) & 0x03
                                    if (
                                        pts_dts_flags in (2, 3)
                                        and (buf[pos + 9] & 0x01)
                                        and (buf[pos + 11] & 0x01)
                                        and (buf[pos + 13] & 0x01)
                                    ):
                                        pts = (
                                            (((buf[pos + 9] >> 1) & 0x07) << 30)
                                            | (buf[pos + 10] << 22)
                                            | (((buf[pos + 11] >> 1) & 0x7F) << 15)
                                            | (buf[pos + 12] << 7)
                                            | ((buf[pos + 13] >> 1) & 0x7F)
                                        )
                                        t_val = pts / 90000.0
                        if t_val is not None:
                            if active_pid < 0:
                                active_pid = pid
                            pts_points.append((i, t_val))
                    i += stride
                best_db = 0
                best_rate = 0.0
                run_start = 0
                for k in range(1, len(pts_points)):
                    step_dt = pts_points[k][1] - pts_points[k - 1][1]
                    if step_dt < -0.25 or step_dt > 4.0:
                        run_start = k
                        continue
                    db = pts_points[k][0] - pts_points[run_start][0]
                    dt = pts_points[k][1] - pts_points[run_start][1]
                    if dt >= 0.12 and db > best_db:
                        bps = (db * 8.0) / dt
                        if 24_000 <= bps <= 380_000_000:
                            best_db = db
                            best_rate = db / dt
                return best_rate

            t0, ref_pid = read_pts_with_expand(0, 65536, 262144, False, -1)
            if t0 is None:
                return 0, True, stride, base_off

            wrap_sec = (1 << 33) / 90000.0
            local_rates: list[float] = []
            for anchor in (0, size_bytes // 2, max(0, size_bytes - 262144)):
                r_loc = measure_contiguous_local_rate(anchor, ref_pid)
                if r_loc > 0:
                    local_rates.append(r_loc)
            local_rates.sort()
            ref_local_rate = local_rates[len(local_rates) // 2] if local_rates else 0.0

            t_end, _ = read_pts_with_expand(size_bytes, 65536, 393216, True, ref_pid)
            t_mid, _ = read_pts_with_expand(size_bytes // 2, 49152, 196608, False, ref_pid)

            # Fast 3-seek path for clean monotonic MPEG-TS files (<10 ms warm, minimal HDD head movement)
            if t_end is not None and t_mid is not None and size_bytes > 2 * 1024 * 1024:
                span = t_end - t0
                half = t_mid - t0
                if span > 1.0 and 0.22 * span <= half <= 0.78 * span:
                    bps = (size_bytes * 8.0) / span
                    macro_rate = size_bytes / span
                    rate_consistent = (
                        ref_local_rate <= 0.0
                        or (0.38 * ref_local_rate <= macro_rate <= 2.6 * ref_local_rate)
                    )
                    if 32_000 <= bps <= 280_000_000 and rate_consistent:
                        return int(round(span * 1000.0)), True, stride, base_off

            # Multi-checkpoint discontinuity & 33-bit wrap stitcher
            steps = 16
            step_win = max(stride * 24, min(131072, size_bytes // (steps * 2)))
            samples: list[tuple[int, float]] = [(0, t0)]
            for k in range(1, steps):
                off = int((size_bytes * k) // steps)
                tk, _ = read_pts_at(off, window=step_win, want_last=False, pref_pid=ref_pid)
                if tk is not None:
                    samples.append((off, tk))
            end_win = max(stride * 32, min(262144, size_bytes // steps))
            t_tail, _ = read_pts_at(max(0, size_bytes - end_win), window=end_win, want_last=True, pref_pid=ref_pid)
            if t_tail is not None:
                samples.append((size_bytes, t_tail))

            if len(samples) < 2:
                if ref_local_rate > 0:
                    return int(round((size_bytes / ref_local_rate) * 1000.0)), False, stride, base_off
                return 0, True, stride, base_off

            valid_rates: list[float] = []
            seg_deltas: list[tuple[int, int, float | None]] = []
            monotonic = True
            for idx in range(len(samples) - 1):
                b0, s0 = samples[idx]
                b1, s1 = samples[idx + 1]
                db = max(1, b1 - b0)
                dt = s1 - s0
                if dt < -1.0 and s0 > 80000.0 and s1 < 15000.0:
                    dt += wrap_sec
                    monotonic = False
                bps = (db * 8.0) / dt if dt > 0.02 else 0.0
                seg_rate = db / dt if dt > 0.02 else 0.0
                rate_ok = (
                    ref_local_rate <= 0.0
                    or (0.35 * ref_local_rate <= seg_rate <= 2.6 * ref_local_rate)
                )
                if dt > 0.02 and 24_000 <= bps <= 380_000_000 and rate_ok:
                    seg_deltas.append((b0, b1, dt))
                    valid_rates.append(seg_rate)
                else:
                    monotonic = False
                    seg_deltas.append((b0, b1, None))

            if valid_rates:
                valid_rates.sort()
                median_bps_bytes = valid_rates[len(valid_rates) // 2]
            elif ref_local_rate > 0:
                median_bps_bytes = ref_local_rate
                monotonic = False
            else:
                return 0, monotonic, stride, base_off

            total_sec = 0.0
            for b0, b1, dt in seg_deltas:
                if dt is not None:
                    total_sec += dt
                else:
                    total_sec += max(0.0, (b1 - b0) / max(1.0, median_bps_bytes))
            return int(round(total_sec * 1000.0)), monotonic, stride, base_off
    except Exception:
        return 0, True, 0, 0


def _fast_mp4_duration_ms(path: str, size_bytes: int = 0) -> int:
    """Zero-allocation ISO-BMFF (.mp4/.mov/.m4v) mvhd duration reader (<1 ms, 64-bit >4GB safe)."""
    try:
        if size_bytes <= 0:
            size_bytes = os.path.getsize(path)
        if size_bytes < 32:
            return 0
        with open(path, "rb") as fh:
            pos = 0
            outer_iters = 0
            while pos + 8 <= size_bytes and outer_iters < 4096:
                outer_iters += 1
                fh.seek(pos)
                hdr = fh.read(16)
                if len(hdr) < 8:
                    break
                box_sz, box_type = struct.unpack(">I4s", hdr[:8])
                hdr_len = 8
                if box_sz == 1:
                    if len(hdr) < 16:
                        break
                    box_sz = struct.unpack(">Q", hdr[8:16])[0]
                    hdr_len = 16
                elif box_sz == 0:
                    box_sz = size_bytes - pos
                if box_sz < hdr_len:
                    break
                if box_type == b"moov":
                    sub = pos + hdr_len
                    end = min(size_bytes, pos + box_sz)
                    inner_iters = 0
                    while sub + 8 <= end and inner_iters < 4096:
                        inner_iters += 1
                        fh.seek(sub)
                        shdr = fh.read(16)
                        if len(shdr) < 8:
                            break
                        ssz, stype = struct.unpack(">I4s", shdr[:8])
                        shdr_len = 8
                        if ssz == 1:
                            if len(shdr) < 16:
                                break
                            ssz = struct.unpack(">Q", shdr[8:16])[0]
                            shdr_len = 16
                        elif ssz == 0:
                            ssz = end - sub
                        if ssz < shdr_len:
                            break
                        if stype == b"mvhd":
                            fh.seek(sub + shdr_len)
                            body = fh.read(min(64, ssz - shdr_len))
                            if len(body) >= 20:
                                ver = body[0]
                                if ver == 0 and len(body) >= 20:
                                    ts, dur = struct.unpack(">II", body[12:20])
                                    if ts > 0 and dur > 0 and dur != 0xFFFFFFFF:
                                        return int(round((dur / float(ts)) * 1000.0))
                                elif ver == 1 and len(body) >= 32:
                                    ts, dur = struct.unpack(">IQ", body[20:32])
                                    if ts > 0 and dur > 0 and dur != 0xFFFFFFFFFFFFFFFF:
                                        return int(round((dur / float(ts)) * 1000.0))
                            return 0
                        sub += ssz
                    return 0
                pos += box_sz
    except Exception:
        return 0
    return 0


def _read_ebml_vint(buf: bytes, idx: int, mask_len_bit: bool = True) -> tuple[int, int]:
    if idx >= len(buf):
        return 0, 0
    first = buf[idx]
    if first == 0:
        return 0, 0
    width = 1
    mask = 0x80
    while width <= 8 and not (first & mask):
        width += 1
        mask >>= 1
    if width > 8 or idx + width > len(buf):
        return 0, 0
    val = (first & (mask - 1)) if mask_len_bit else first
    for k in range(1, width):
        val = (val << 8) | buf[idx + k]
    return val, width


def _fast_mkv_duration_ms(path: str, size_bytes: int = 0) -> int:
    """Fast Matroska/WebM (.mkv/.webm) EBML Segment/Info duration reader (<1 ms)."""
    try:
        if size_bytes <= 0:
            size_bytes = os.path.getsize(path)
        if size_bytes < 32:
            return 0
        with open(path, "rb") as fh:
            buf = fh.read(min(size_bytes, 262144))
        if not buf.startswith(b"\x1a\x45\xdf\xa3"):
            return 0
        search_from = 0
        info_idx = -1
        while True:
            cand = buf.find(b"\x15\x49\xa9\x66", search_from)
            if cand < 0:
                break
            # Skip SeekID references inside SeekHead (0x53 0xAB 0x84 <4-byte ID>)
            if cand >= 3 and buf[cand - 3 : cand] == b"\x53\xab\x84":
                search_from = cand + 4
                continue
            info_idx = cand
            break
        if info_idx < 0:
            return 0
        info_sz, w = _read_ebml_vint(buf, info_idx + 4, mask_len_bit=True)
        if w == 0:
            return 0
        p = info_idx + 4 + w
        end = min(len(buf), p + (info_sz if info_sz < (1 << 50) else 65536))
        ts_scale = 1_000_000
        dur_ticks: float | None = None
        while p < end:
            eid, ew = _read_ebml_vint(buf, p, mask_len_bit=False)
            if ew == 0:
                break
            esz, sw = _read_ebml_vint(buf, p + ew, mask_len_bit=True)
            if sw == 0:
                break
            dstart = p + ew + sw
            dend = dstart + esz
            if dend > len(buf):
                break
            if eid == 0x2AD7B1 and 1 <= esz <= 8:
                v = 0
                for b in buf[dstart:dend]:
                    v = (v << 8) | b
                if v > 0:
                    ts_scale = v
            elif eid == 0x4489 and esz in (4, 8):
                dur_ticks = struct.unpack(">f" if esz == 4 else ">d", buf[dstart:dend])[0]
            p = dend
        if dur_ticks is not None and dur_ticks > 0:
            return int(round((dur_ticks * ts_scale) / 1_000_000.0))
    except Exception:
        return 0
    return 0


def _fast_native_duration_ms(path: str, size_bytes: int = 0) -> int:
    """Fast native container duration lookup without spawning ffprobe."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".ts", ".m2ts", ".mts"):
        dur_ms, _, _, _ = _fast_ts_info(path, size_bytes)
        return dur_ms
    if ext in (".mp4", ".mov", ".m4v"):
        dur = _fast_mp4_duration_ms(path, size_bytes)
        if dur > 0:
            return dur
        # Sniff actual container header in case a WebM/MKV or TS file was saved with a .mp4 extension
        try:
            with open(path, "rb") as fh:
                hdr = fh.read(16)
            if hdr.startswith(b"\x1a\x45\xdf\xa3"):
                return _fast_mkv_duration_ms(path, size_bytes)
            if len(hdr) >= 1 and hdr[0] == 0x47:
                ts_dur, _, _, _ = _fast_ts_info(path, size_bytes)
                return ts_dur
        except OSError:
            pass
        return 0
    if ext in (".mkv", ".webm"):
        return _fast_mkv_duration_ms(path, size_bytes)
    return 0


class MediaService:
    """FFmpeg/FFprobe-powered probing, thumbnailing, storyboards, and video trimming."""

    def __init__(self, cache: MetadataCache) -> None:
        self.cache = cache
        self.ffmpeg = find_binary("ffmpeg")
        self.ffprobe = find_binary("ffprobe")
        self._probe_pool = concurrent.futures.ThreadPoolExecutor(max_workers=2)
        self._ffmpeg_sem = threading.BoundedSemaphore(2)
        self._scrub_sem = threading.BoundedSemaphore(4)
        self._scrub_cache: dict[str, bytes] = {}
        self._scrub_cache_lock = threading.Lock()
        self._fg_probe_sem = threading.BoundedSemaphore(4)
        self._bg_probe_sem = threading.BoundedSemaphore(2)
        self._probe_sem = self._fg_probe_sem
        self._probe_pending: set[str] = set()
        self._render_locks: dict[str, threading.Lock] = {}
        self._locks_guard = threading.Lock()

    def queue_background_probe(self, path: str, st: os.stat_result) -> None:
        key = f"{path}|{st.st_mtime_ns}|{st.st_size}"
        with self._locks_guard:
            if key in self._probe_pending or len(self._probe_pending) > 512:
                return
            self._probe_pending.add(key)

        def _run() -> None:
            try:
                self.probe_video(path, st, priority=False)
            except Exception:
                pass
            finally:
                with self._locks_guard:
                    self._probe_pending.discard(key)

        self._probe_pool.submit(_run)

    def _lock_for(self, key: str) -> threading.Lock:
        with self._locks_guard:
            if key not in self._render_locks:
                if len(self._render_locks) > 512:
                    self._render_locks.clear()
                self._render_locks[key] = threading.Lock()
            return self._render_locks[key]

    @staticmethod
    def _file_sig(path: str, st: os.stat_result) -> str:
        raw = f"{os.path.abspath(path).lower()}|{st.st_mtime_ns}|{st.st_size}".encode("utf-8")
        return hashlib.sha1(raw).hexdigest()

    @staticmethod
    def _is_cached_duration_healthy(ext: str, size_bytes: int, duration_ms: int) -> bool:
        if duration_ms <= 0 and size_bytes > 64:
            return False
        if ext in (".ts", ".m2ts", ".mts") and size_bytes > 2 * 1024 * 1024 and duration_ms > 0:
            implied_bps = (size_bytes * 8000.0) / max(1, duration_ms)
            if implied_bps > 180_000_000:
                return False
        return True

    def probe_video(self, path: str, st: os.stat_result | None = None, priority: bool = False) -> dict[str, Any]:
        if st is None:
            st = os.stat(path)
        ext = os.path.splitext(path)[1].lower()
        cached = self.cache.get(path, st.st_mtime_ns, st.st_size)
        if cached is not None and self._is_cached_duration_healthy(ext, st.st_size, int(cached.get("durationMs") or 0)):
            return cached

        ts_monotonic = True
        if ext in (".ts", ".m2ts", ".mts"):
            native_dur_ms, ts_monotonic, _, _ = _fast_ts_info(path, st.st_size)
        else:
            native_dur_ms = _fast_native_duration_ms(path, st.st_size)

        # Fast-repair an existing cached row whose codecs/dimensions are already known
        if cached is not None and cached.get("videoCodec") and native_dur_ms > 0:
            repaired = dict(cached)
            repaired["durationMs"] = native_dur_ms
            if not repaired.get("bitrate") and st.st_size > 0:
                repaired["bitrate"] = int((st.st_size * 8000) / max(1, native_dur_ms))
            self.cache.put(path, st.st_mtime_ns, st.st_size, repaired)
            return repaired

        if not self.ffprobe:
            return {
                "durationMs": native_dur_ms,
                "width": int((cached or {}).get("width") or 0),
                "height": int((cached or {}).get("height") or 0),
                "fps": float((cached or {}).get("fps") or 0.0),
                "videoCodec": str((cached or {}).get("videoCodec") or ""),
                "audioCodec": str((cached or {}).get("audioCodec") or ""),
                "bitrate": int((st.st_size * 8000) / max(1, native_dur_ms)) if native_dur_ms > 0 else 0,
            }

        cmd = [
            self.ffprobe, "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", path,
        ]
        sem = self._fg_probe_sem if priority else self._bg_probe_sem
        timeout_s = 35 if priority else 20
        try:
            with sem:
                out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=timeout_s, creationflags=SUBPROCESS_FLAGS)
            parsed = json.loads(out.decode("utf-8", errors="replace"))
        except Exception:
            fallback_vc = str((cached or {}).get("videoCodec") or "")
            fallback_ac = str((cached or {}).get("audioCodec") or "")
            return {
                "durationMs": native_dur_ms,
                "width": int((cached or {}).get("width") or 0),
                "height": int((cached or {}).get("height") or 0),
                "fps": float((cached or {}).get("fps") or 0.0),
                "videoCodec": fallback_vc,
                "audioCodec": fallback_ac,
                "hasAudio": bool(fallback_ac),
                "bitrate": int((st.st_size * 8000) / max(1, native_dur_ms)) if native_dur_ms > 0 else 0,
            }

        fmt = parsed.get("format", {})
        streams = parsed.get("streams", [])
        v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
        v_d = v_stream or {}
        a_d = a_stream or {}

        def _safe_float(val: Any) -> float:
            try:
                v = float(val or 0.0)
                return v if v > 0 else 0.0
            except (TypeError, ValueError):
                return 0.0

        fmt_dur = _safe_float(fmt.get("duration"))
        vid_dur = _safe_float(v_d.get("duration"))
        aud_dur = _safe_float(a_d.get("duration"))
        tag_dur = max(
            _parse_tag_duration_sec((v_d.get("tags") or {}).get("DURATION") or (v_d.get("tags") or {}).get("duration")),
            _parse_tag_duration_sec((fmt.get("tags") or {}).get("DURATION") or (fmt.get("tags") or {}).get("duration")),
            _parse_tag_duration_sec((a_d.get("tags") or {}).get("DURATION") or (a_d.get("tags") or {}).get("duration")),
        )
        cands = [d for d in (fmt_dur, vid_dur, aud_dur, tag_dur) if d > 0.05]
        if fmt_dur > 0.5 and vid_dur > 0.5 and abs(fmt_dur - vid_dur) <= max(2.0, max(fmt_dur, vid_dur) * 0.05):
            dur_s = max(fmt_dur, vid_dur)
        elif cands:
            dur_s = max(cands)
        else:
            dur_s = 0.0

        native_dur_s = native_dur_ms / 1000.0
        if dur_s <= 0.1 and native_dur_s > 0.1:
            dur_s = native_dur_s
        elif ext in (".ts", ".m2ts", ".mts") and native_dur_s > 0.5:
            if (not ts_monotonic) or dur_s <= 0.5 or abs(dur_s - native_dur_s) > max(3.0, native_dur_s * 0.08):
                dur_s = native_dur_s

        fps = 0.0
        rate_str = v_d.get("r_frame_rate") or v_d.get("avg_frame_rate") or "0/1"
        if "/" in str(rate_str):
            num, den = str(rate_str).split("/", 1)
            try:
                d = float(den)
                if d > 0:
                    fps = round(float(num) / d, 2)
            except ValueError:
                fps = 0.0

        # Fallback 1: nb_frames / fps when container omits Duration header
        if dur_s <= 0.1 and fps > 0.5:
            nb_frames = _safe_float(v_d.get("nb_frames") or v_d.get("nb_read_frames"))
            if nb_frames > 1:
                dur_s = nb_frames / fps

        # Fallback 2: Fast zero-decode stream-copy demux for headerless WebM/MKV/fMP4/ComfyUI files
        if dur_s <= 0.1 and self.ffmpeg and (v_stream is not None or a_stream is not None):
            demux_s = self._demux_duration_sec(path, timeout_s=12 if priority else 8)
            if demux_s > 0.05:
                dur_s = demux_s

        raw_bitrate = int(_safe_float(fmt.get("bit_rate")) or _safe_float(v_d.get("bit_rate")))
        if dur_s <= 0.1 and raw_bitrate > 1000 and st.st_size > 0:
            dur_s = (st.st_size * 8.0) / raw_bitrate
        if dur_s > 0.1 and st.st_size > 0 and (raw_bitrate <= 0 or not ts_monotonic):
            raw_bitrate = int((st.st_size * 8.0) / dur_s)

        audio_codec = str(a_d.get("codec_name") or ("unknown" if a_stream is not None else ""))
        meta = {
            "durationMs": int(round(dur_s * 1000.0)),
            "width": int(v_d.get("width") or 0),
            "height": int(v_d.get("height") or 0),
            "fps": fps,
            "videoCodec": str(v_d.get("codec_name") or ""),
            "audioCodec": audio_codec,
            "hasAudio": a_stream is not None,
            "bitrate": raw_bitrate,
        }
        if meta["durationMs"] > 0 and (v_stream is not None or a_stream is not None):
            self.cache.put(path, st.st_mtime_ns, st.st_size, meta)
        return meta

    def _demux_duration_sec(self, path: str, timeout_s: int = 12) -> float:
        """Zero-decode packet demux to recover exact duration for headerless WebM/MKV/fMP4 files."""
        if not self.ffmpeg:
            return 0.0
        cmd = [
            self.ffmpeg, "-v", "info", "-err_detect", "ignore_err",
            "-i", path, "-c", "copy", "-f", "null", "-",
        ]
        try:
            with self._fg_probe_sem:
                res = subprocess.run(
                    cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE, timeout=timeout_s, creationflags=SUBPROCESS_FLAGS,
                )
            txt = res.stderr.decode("utf-8", errors="replace")
            matches = re.findall(r"time=(\d{1,3}):(\d{2}):(\d{2}(?:\.\d+)?)", txt)
            if matches:
                hh, mm, ss = matches[-1]
                sec = int(hh) * 3600 + int(mm) * 60 + float(ss)
                if sec > 0.05:
                    return sec
        except Exception:
            return 0.0
        return 0.0

    def probe_remote_url(self, stream_url: str, size_bytes: int = 0) -> dict[str, Any]:
        """Probe an HTTP Range-capable stream URL via ffprobe on the foreground fast-lane."""
        if not self.ffprobe or not stream_url:
            return {"durationMs": 0, "width": 0, "height": 0, "fps": 0.0, "videoCodec": "", "audioCodec": "", "hasAudio": False, "bitrate": 0}
        if size_bytes <= 0:
            try:
                hreq = urllib.request.Request(stream_url, method="HEAD")
                with urllib.request.urlopen(hreq, timeout=4) as hresp:
                    cl = int(hresp.headers.get("Content-Length") or 0)
                    if cl > 0:
                        size_bytes = cl
            except Exception:
                pass
        cmd = [
            self.ffprobe, "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", stream_url,
        ]
        try:
            with self._fg_probe_sem:
                out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=25, creationflags=SUBPROCESS_FLAGS)
            parsed = json.loads(out.decode("utf-8", errors="replace"))
        except Exception:
            return {"durationMs": 0, "width": 0, "height": 0, "fps": 0.0, "videoCodec": "", "audioCodec": "", "hasAudio": False, "bitrate": 0}
        fmt = parsed.get("format", {})
        streams = parsed.get("streams", [])
        v_d = next((s for s in streams if s.get("codec_type") == "video"), None) or {}
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
        a_d = a_stream or {}

        def _sf(v: Any) -> float:
            try:
                f = float(v or 0.0)
                return f if f > 0 else 0.0
            except (TypeError, ValueError):
                return 0.0

        cands = [
            d for d in (
                _sf(fmt.get("duration")),
                _sf(v_d.get("duration")),
                _sf(a_d.get("duration")),
                _parse_tag_duration_sec((v_d.get("tags") or {}).get("DURATION") or (fmt.get("tags") or {}).get("DURATION")),
            ) if d > 0.05
        ]
        dur_s = max(cands) if cands else 0.0
        fps = 0.0
        rate_str = v_d.get("r_frame_rate") or v_d.get("avg_frame_rate") or "0/1"
        if "/" in str(rate_str):
            num, den = str(rate_str).split("/", 1)
            try:
                d = float(den)
                if d > 0:
                    fps = round(float(num) / d, 2)
            except ValueError:
                fps = 0.0
        if dur_s <= 0.1 and fps > 0.5:
            nb_frames = _sf(v_d.get("nb_frames") or v_d.get("nb_read_frames"))
            if nb_frames > 1:
                dur_s = nb_frames / fps
        bitrate = int(_sf(fmt.get("bit_rate")) or _sf(v_d.get("bit_rate")))
        if dur_s <= 0.1 and bitrate > 1000 and size_bytes > 0:
            dur_s = (size_bytes * 8.0) / bitrate
        if dur_s <= 0.1 and self.ffmpeg and (v_d or a_stream is not None) and 0 < size_bytes <= 80 * 1024 * 1024:
            demux_s = self._demux_duration_sec(stream_url, timeout_s=12)
            if demux_s > 0.05:
                dur_s = demux_s
        return {
            "durationMs": int(round(dur_s * 1000.0)),
            "width": int(v_d.get("width") or 0),
            "height": int(v_d.get("height") or 0),
            "fps": fps,
            "videoCodec": str(v_d.get("codec_name") or ""),
            "audioCodec": str(a_d.get("codec_name") or ("unknown" if a_stream is not None else "")),
            "hasAudio": a_stream is not None,
            "bitrate": bitrate,
        }

    def invalidate_media_caches(self, path: str) -> None:
        self.cache.invalidate(path)

    def get_or_build_thumbnail(self, path: str, width: int = 480) -> Path:
        st = os.stat(path)
        sig = self._file_sig(path, st)
        width = max(120, min(1280, width))
        out_path = THUMBS_DIR / f"{sig}_w{width}.jpg"
        if out_path.exists() and out_path.stat().st_size > 0:
            return out_path

        if not self.ffmpeg:
            raise RuntimeError("ffmpeg not installed")

        with self._lock_for(f"thumb:{sig}:{width}"):
            if out_path.exists() and out_path.stat().st_size > 0:
                return out_path

            media_type = classify_media_type(path)
            tmp_out = out_path.with_suffix(f".{threading.get_ident()}.tmp.jpg")
            if media_type == "image":
                cmd = [
                    self.ffmpeg, "-y", "-threads", "1", "-i", path,
                    "-an", "-sn", "-dn",
                    "-vf", f"scale='min({width},iw)':-2",
                    "-frames:v", "1", "-q:v", "4", str(tmp_out),
                ]
            else:
                # probe_video returns immediately from cache when duration is healthy, and self-heals when poisoned
                meta = self.probe_video(path, st)
                dur_s = max(0.0, meta["durationMs"] / 1000.0)
                seek_s = min(dur_s * 0.12, 15.0) if dur_s > 1.5 else 0.0
                cmd = [
                    self.ffmpeg, "-y", "-threads", "1", "-skip_frame", "nokey",
                    "-ss", f"{seek_s:.3f}", "-noaccurate_seek", "-i", path,
                    "-an", "-sn", "-dn", "-frames:v", "1",
                    "-vf", f"scale='min({width},iw)':-2,format=yuvj420p",
                    "-q:v", "4", str(tmp_out),
                ]
            try:
                with self._ffmpeg_sem:
                    try:
                        subprocess.run(
                            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            check=True, timeout=20, creationflags=SUBPROCESS_FLAGS,
                        )
                    except subprocess.CalledProcessError:
                        if media_type == "image":
                            raise
                        # Fallback for short/single-keyframe videos where -skip_frame nokey skips past t=0
                        fallback_cmd = [
                            self.ffmpeg, "-y", "-threads", "1",
                            "-i", path,
                            "-an", "-sn", "-dn", "-frames:v", "1",
                            "-vf", f"scale='min({width},iw)':-2,format=yuvj420p",
                            "-q:v", "4", str(tmp_out),
                        ]
                        subprocess.run(
                            fallback_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            check=True, timeout=20, creationflags=SUBPROCESS_FLAGS,
                        )
                os.replace(tmp_out, out_path)
            finally:
                if tmp_out.exists():
                    tmp_out.unlink(missing_ok=True)
            return out_path

    @staticmethod
    def _ts_edit_seek_args(path: str, size_bytes: int, seek_s: float) -> tuple[list[str], list[str]]:
        """Return (pre_input_fflags_args, seek_and_input_args) resilient to PTS-discontinuous .ts files."""
        ext = os.path.splitext(path)[1].lower()
        if ext in (".ts", ".m2ts", ".mts"):
            ts_dur_ms, ts_monotonic, ts_stride, ts_base = _fast_ts_info(path, size_bytes)
            if not ts_monotonic:
                fflags = ["-fflags", "+genpts+igndts"]
                if seek_s > 0.05 and ts_dur_ms > 500 and ts_stride in (188, 192):
                    frac = max(0.0, min(0.995, seek_s / max(0.5, ts_dur_ms / 1000.0)))
                    raw_off = int(size_bytes * frac)
                    aligned = ts_base + ((max(ts_base, raw_off) - ts_base) // ts_stride) * ts_stride
                    aligned = max(0, min(max(0, size_bytes - ts_stride * 32), aligned))
                    return fflags, ["-f", "mpegts", "-i", f"subfile,,start,{aligned},end,{size_bytes},,:{path}"]
                return fflags, ["-i", path]
        if seek_s > 0.05:
            return [], ["-ss", f"{seek_s:.3f}", "-i", path]
        return [], ["-i", path]

    @staticmethod
    def _ts_seek_input_args(path: str, size_bytes: int, seek_s: float) -> list[str]:
        ext = os.path.splitext(path)[1].lower()
        if seek_s > 0.05 and ext in (".ts", ".m2ts", ".mts"):
            ts_dur_ms, ts_monotonic, ts_stride, ts_base = _fast_ts_info(path, size_bytes)
            if (not ts_monotonic) and ts_dur_ms > 500 and ts_stride in (188, 192):
                frac = max(0.0, min(0.992, seek_s / max(0.5, ts_dur_ms / 1000.0)))
                raw_off = int(size_bytes * frac)
                aligned = ts_base + ((max(ts_base, raw_off) - ts_base) // ts_stride) * ts_stride
                aligned = max(0, min(max(0, size_bytes - ts_stride * 32), aligned))
                return ["-f", "mpegts", "-i", f"subfile,,start,{aligned},end,{size_bytes},,:{path}"]
        if seek_s > 0.05:
            return ["-ss", f"{seek_s:.3f}", "-noaccurate_seek", "-i", path]
        return ["-i", path]

    def get_or_build_storyboard(self, path: str, cols: int = 4, rows: int = 4) -> tuple[Path, dict[str, Any]]:
        """Build a 4x4 scrub sprite sheet with bounded <=50 MB RAM via single-decoder extraction."""
        st = os.stat(path)
        sig = self._file_sig(path, st)
        cols = max(2, min(6, cols))
        rows = max(2, min(6, rows))
        total_frames = cols * rows
        cell_w = 240
        cell_h = 135

        out_path = STORYBOARDS_DIR / f"{sig}_{cols}x{rows}.jpg"
        meta = self.probe_video(path, st)
        info = {
            "cols": cols,
            "rows": rows,
            "frameCount": total_frames,
            "cellWidth": cell_w,
            "cellHeight": cell_h,
            "durationMs": meta["durationMs"],
        }
        if out_path.exists() and out_path.stat().st_size > 0:
            return out_path, info

        if not self.ffmpeg:
            raise RuntimeError("ffmpeg not installed")

        with self._lock_for(f"sb:{sig}:{cols}x{rows}"):
            if out_path.exists() and out_path.stat().st_size > 0:
                return out_path, info

            dur_s = max(0.5, meta["durationMs"] / 1000.0)
            tmp_out = out_path.with_suffix(f".{threading.get_ident()}.tmp.jpg")
            try:
                pil_ok = False
                try:
                    from PIL import Image
                    pil_ok = True
                except Exception:
                    pil_ok = False

                with self._ffmpeg_sem:
                    if pil_ok:
                        from PIL import Image
                        sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (0, 0, 0))
                        got_any = False

                        def _grab_tile(i: int) -> tuple[int, bytes | None]:
                            frac = (i + 0.5) / total_frames
                            t_s = max(0.0, min(dur_s - 0.1, dur_s * frac))
                            in_args = self._ts_seek_input_args(path, st.st_size, t_s)
                            cmd = [
                                self.ffmpeg, "-threads", "1", "-err_detect", "ignore_err",
                                "-skip_frame", "nokey", *in_args, "-map", "0:v:0",
                                "-an", "-sn", "-dn", "-frames:v", "1",
                                "-vf", f"scale={cell_w}:{cell_h}:force_original_aspect_ratio=decrease,setsar=1",
                                "-q:v", "6", "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:1",
                            ]
                            try:
                                res = subprocess.run(
                                    cmd, capture_output=True, check=True, timeout=12,
                                    creationflags=SUBPROCESS_FLAGS,
                                )
                                if res.stdout:
                                    return i, res.stdout
                            except Exception:
                                pass
                            # Fallback without -skip_frame nokey if segment has sparse keyframes
                            cmd_fb = [
                                self.ffmpeg, "-threads", "1", "-err_detect", "ignore_err",
                                *in_args, "-map", "0:v:0",
                                "-an", "-sn", "-dn", "-frames:v", "1",
                                "-vf", f"scale={cell_w}:{cell_h}:force_original_aspect_ratio=decrease,setsar=1",
                                "-q:v", "6", "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:1",
                            ]
                            try:
                                res2 = subprocess.run(
                                    cmd_fb, capture_output=True, check=True, timeout=12,
                                    creationflags=SUBPROCESS_FLAGS,
                                )
                                return i, res2.stdout if res2.stdout else None
                            except Exception:
                                return i, None

                        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                            for i, raw_bytes in pool.map(_grab_tile, range(total_frames)):
                                if not raw_bytes:
                                    continue
                                try:
                                    tile = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
                                    if tile.width > cell_w or tile.height > cell_h:
                                        tile.thumbnail((cell_w, cell_h))
                                    r, c = i // cols, i % cols
                                    ox = (cell_w - tile.width) // 2
                                    oy = (cell_h - tile.height) // 2
                                    sheet.paste(tile, (c * cell_w + ox, r * cell_h + oy))
                                    tile.close()
                                    got_any = True
                                except Exception:
                                    continue
                        if not got_any:
                            raise RuntimeError("No storyboard frames extracted")
                        sheet.save(tmp_out, format="JPEG", quality=80, optimize=False)
                        sheet.close()
                    else:
                        step_s = max(0.25, dur_s / total_frames)
                        vf = (
                            f"fps=1/{step_s:.3f},"
                            f"scale={cell_w}:{cell_h}:force_original_aspect_ratio=decrease,"
                            f"pad={cell_w}:{cell_h}:(ow-iw)/2:(oh-ih)/2:black,"
                            f"tile={cols}x{rows}"
                        )
                        cmd = [
                            self.ffmpeg, "-y", "-threads", "1", "-filter_threads", "1",
                            "-err_detect", "ignore_err", "-i", path,
                            "-an", "-sn", "-dn", "-frames:v", "1",
                            "-vf", vf, "-q:v", "5", str(tmp_out),
                        ]
                        subprocess.run(
                            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            check=True, timeout=35, creationflags=SUBPROCESS_FLAGS,
                        )
                os.replace(tmp_out, out_path)
            finally:
                if tmp_out.exists():
                    tmp_out.unlink(missing_ok=True)
            return out_path, info

    def extract_scrub_frame_bytes(self, path: str, ms: int, width: int = 854) -> bytes:
        """Ultra-fast (~70ms even on 4GB .ts) keyframe JPEG extraction into RAM for live timeline scrubbing."""
        st = os.stat(path)
        sig = self._file_sig(path, st)
        bucket_ms = max(0, (ms // 200) * 200)
        width = max(240, min(1280, width))
        cache_key = f"{sig}:{bucket_ms}:{width}"
        with self._scrub_cache_lock:
            hit = self._scrub_cache.get(cache_key)
            if hit:
                return hit
        if not self.ffmpeg:
            raise RuntimeError("ffmpeg not installed")

        seek_s = bucket_ms / 1000.0
        in_args = self._ts_seek_input_args(path, st.st_size, seek_s)
        base_cmd = [
            self.ffmpeg, "-v", "error", "-threads", "2", "-err_detect", "ignore_err",
            "-probesize", "1000000", "-analyzeduration", "500000",
        ]
        cmd_fast = [
            *base_cmd, "-skip_frame", "nokey", *in_args,
            "-map", "0:v:0", "-an", "-sn", "-dn", "-frames:v", "1",
            "-vf", f"scale='min({width},iw)':-2", "-q:v", "6",
            "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:1",
        ]
        raw = b""
        with self._scrub_sem:
            try:
                res = subprocess.run(cmd_fast, capture_output=True, timeout=6, creationflags=SUBPROCESS_FLAGS)
                if res.returncode == 0 and res.stdout:
                    raw = res.stdout
            except Exception:
                raw = b""
            if not raw:
                cmd_fb = [
                    *base_cmd, *in_args,
                    "-map", "0:v:0", "-an", "-sn", "-dn", "-frames:v", "1",
                    "-vf", f"scale='min({width},iw)':-2", "-q:v", "6",
                    "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:1",
                ]
                res2 = subprocess.run(cmd_fb, capture_output=True, check=True, timeout=10, creationflags=SUBPROCESS_FLAGS)
                raw = res2.stdout
        if not raw:
            raise RuntimeError("No scrub frame extracted")
        with self._scrub_cache_lock:
            if len(self._scrub_cache) >= 160:
                # Evict oldest quarter
                for old_k in list(self._scrub_cache.keys())[:40]:
                    self._scrub_cache.pop(old_k, None)
            self._scrub_cache[cache_key] = raw
        return raw

    def extract_frame(self, path: str, ms: int, width: int = 640) -> Path:
        st = os.stat(path)
        sig = self._file_sig(path, st)
        bucket_ms = max(0, (ms // 250) * 250)
        width = max(160, min(1280, width))
        out_path = FRAMES_DIR / f"{sig}_{bucket_ms}_w{width}.jpg"
        if out_path.exists() and out_path.stat().st_size > 0:
            return out_path
        if not self.ffmpeg:
            raise RuntimeError("ffmpeg not installed")

        tmp_out = out_path.with_suffix(f".{threading.get_ident()}.tmp.jpg")
        seek_s = bucket_ms / 1000.0
        in_args = self._ts_seek_input_args(path, st.st_size, seek_s)
        cmd = [
            self.ffmpeg, "-y", "-threads", "1", "-err_detect", "ignore_err",
            *in_args, "-map", "0:v:0",
            "-an", "-sn", "-dn", "-frames:v", "1",
            "-vf", f"scale='min({width},iw)':-2",
            "-q:v", "4", str(tmp_out),
        ]
        try:
            with self._ffmpeg_sem:
                subprocess.run(
                    cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    check=True, timeout=20, creationflags=SUBPROCESS_FLAGS,
                )
            os.replace(tmp_out, out_path)
        finally:
            if tmp_out.exists():
                tmp_out.unlink(missing_ok=True)
        return out_path

    @staticmethod
    def _parse_ffmpeg_time_s(key: str, val: str) -> float | None:
        if key == "out_time_us":
            try:
                v = float(val)
                return v / 1_000_000.0 if v >= 0 else None
            except ValueError:
                return None
        if key == "out_time":
            parts = val.strip().split(":")
            if len(parts) == 3:
                try:
                    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
                except ValueError:
                    return None
        return None

    def _run_ffmpeg_with_progress(
        self,
        cmd: list[str],
        total_dur_s: float = 0.0,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
        fail_label: str = "FFmpeg failed",
    ) -> None:
        """Run an FFmpeg command while streaming real-time progress % and supporting user cancel."""
        if proc_holder is not None and proc_holder.get("cancel"):
            raise InterruptedError("Cancelled by user")
        full_cmd = list(cmd[:-1]) + ["-progress", "pipe:1", "-nostats", cmd[-1]]
        proc = subprocess.Popen(
            full_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            creationflags=SUBPROCESS_FLAGS,
        )
        if proc_holder is not None:
            proc_holder["proc"] = proc

        stderr_chunks: list[str] = []

        def _drain_stderr() -> None:
            try:
                assert proc.stderr is not None
                for chunk in iter(lambda: proc.stderr.read(2048), ""):
                    stderr_chunks.append(chunk)
                    if sum(len(x) for x in stderr_chunks) > 8192:
                        stderr_chunks[:] = ["".join(stderr_chunks)[-4096:]]
            except Exception:
                pass

        err_t = threading.Thread(target=_drain_stderr, daemon=True)
        err_t.start()

        out_s = 0.0
        speed_txt = ""
        speed_num = 1.0
        last_emit = 0.0
        try:
            assert proc.stdout is not None
            for raw_line in proc.stdout:
                if proc_holder is not None and proc_holder.get("cancel"):
                    _terminate_process_tree(proc)
                    break
                line = raw_line.strip()
                if "=" not in line:
                    continue
                k, v = line.split("=", 1)
                t_s = self._parse_ffmpeg_time_s(k, v)
                if t_s is not None:
                    out_s = t_s
                elif k == "speed":
                    speed_txt = v.strip()
                    if speed_txt.endswith("x"):
                        try:
                            speed_num = max(0.05, float(speed_txt[:-1]))
                        except ValueError:
                            pass
                elif k == "progress" and on_progress is not None:
                    now = time.monotonic()
                    if v == "end" or (now - last_emit) >= 0.25:
                        last_emit = now
                        if v == "end":
                            pct = 99.0
                        elif total_dur_s > 0.05:
                            pct = max(1.0, min(98.5, (out_s / total_dur_s) * 100.0))
                        else:
                            pct = 50.0
                        rem_s = max(0.0, (total_dur_s - out_s) / speed_num) if total_dur_s > 0.05 else None
                        on_progress({
                            "progressPct": round(pct, 1),
                            "outSec": round(out_s, 1),
                            "totalSec": round(total_dur_s, 1),
                            "speed": speed_txt,
                            "remainingSec": round(rem_s, 1) if rem_s is not None else None,
                        })
            if proc_holder is not None and proc_holder.get("cancel"):
                _terminate_process_tree(proc)
                try:
                    proc.wait(timeout=3)
                except Exception:
                    pass
                raise InterruptedError("Cancelled by user")
            rc = proc.wait(timeout=3600)
        finally:
            err_t.join(timeout=2)
            if proc_holder is not None and proc_holder.get("proc") is proc:
                proc_holder["proc"] = None

        if proc_holder is not None and proc_holder.get("cancel"):
            raise InterruptedError("Cancelled by user")
        if rc != 0:
            err_txt = "".join(stderr_chunks)
            raise RuntimeError(err_txt[-600:] or fail_label)

    def trim_and_replace(
        self,
        path: str,
        start_ms: int,
        end_ms: int,
        mode: str = "lossless",
        crf: int = 23,
        recycle_original: bool = False,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not self.ffmpeg or not self.ffprobe:
            raise RuntimeError("ffmpeg and ffprobe are required for trimming")
        if not os.path.isfile(path):
            raise FileNotFoundError(path)

        old_stat = os.stat(path)
        old_size = old_stat.st_size
        meta = self.probe_video(path, old_stat)
        total_ms = meta.get("durationMs", 0)
        if total_ms > 0:
            end_ms = min(end_ms, total_ms)
        if start_ms < 0 or end_ms <= start_ms + 200:
            raise ValueError("Trim range must be at least 200ms")

        start_s = start_ms / 1000.0
        dur_s = (end_ms - start_ms) / 1000.0
        parent = os.path.dirname(path)
        ext = os.path.splitext(path)[1]
        tmp_path = os.path.join(parent, f".deckvault_trim_{uuid.uuid4().hex}{ext}")

        try:
            src_sz = os.path.getsize(path)
            pre_ff, seek_in = self._ts_edit_seek_args(path, src_sz, start_s)
            if mode == "compress":
                crf = max(16, min(32, int(crf)))
                cmd = [
                    self.ffmpeg, "-y", *pre_ff, *seek_in,
                    "-t", f"{dur_s:.3f}",
                    "-map", "0:v:0", "-map", "0:a?",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                    "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart",
                    tmp_path,
                ]
                self._run_ffmpeg_with_progress(cmd, dur_s, on_progress, proc_holder, "ffmpeg compress trim failed")
            else:
                cmd_full = [
                    self.ffmpeg, "-y", *pre_ff, *seek_in,
                    "-t", f"{dur_s:.3f}",
                    "-map", "0", "-c", "copy",
                    "-avoid_negative_ts", "make_zero",
                    tmp_path,
                ]
                try:
                    self._run_ffmpeg_with_progress(cmd_full, dur_s, on_progress, proc_holder, "ffmpeg lossless trim failed")
                except InterruptedError:
                    raise
                except Exception:
                    cmd_safe = [
                        self.ffmpeg, "-y", *pre_ff, *seek_in,
                        "-t", f"{dur_s:.3f}",
                        "-map", "0:v?", "-map", "0:a?", "-map", "0:s?",
                        "-c", "copy",
                        "-avoid_negative_ts", "make_zero",
                        tmp_path,
                    ]
                    self._run_ffmpeg_with_progress(cmd_safe, dur_s, on_progress, proc_holder, "ffmpeg lossless trim failed")

            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) < 1024:
                raise RuntimeError("Trim output was empty or invalid")

            new_stat = os.stat(tmp_path)
            new_size = new_stat.st_size
            new_meta = self.probe_video(tmp_path, new_stat)
            if new_meta.get("durationMs", 0) <= 0:
                raise RuntimeError("Trim output failed ffprobe validation")

            if recycle_original:
                send_to_recycle_bin(path)
                os.replace(tmp_path, path)
            else:
                os.replace(tmp_path, path)

            self.invalidate_media_caches(path)
            final_stat = os.stat(path)
            self.cache.put(path, final_stat.st_mtime_ns, final_stat.st_size, new_meta)
            saved_bytes = max(0, old_size - new_size)
            return {
                "ok": True,
                "path": path,
                "oldSizeBytes": old_size,
                "newSizeBytes": new_size,
                "savedBytes": saved_bytes,
                "sizeDeltaBytes": new_size - old_size,
                "newDurationMs": new_meta.get("durationMs", 0),
                "recycledOriginal": recycle_original,
            }
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

    def edit_video(
        self,
        path: str,
        start_ms: int = 0,
        end_ms: int = 0,
        crop: dict[str, Any] | None = None,
        rotate: int = 0,
        flip_h: bool = False,
        flip_v: bool = False,
        speed: float = 1.0,
        mute_audio: bool = False,
        mode: str = "lossless",
        crf: int = 22,
        save_mode: str = "overwrite",
        recycle_original: bool = False,
        brightness: float = 0.0,
        contrast: float = 1.0,
        saturation: float = 1.0,
        sharpen: float = 0.0,
        deband: bool = False,
        stabilize: bool = False,
        fade_sec: float = 0.0,
        normalize_audio: bool = False,
        output_dir: str = "",
        segments: list[dict[str, Any]] | None = None,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Full video studio pipeline: cut, crop, rotate/flip, speed, color, deband, stabilize, fade, normalize audio."""
        if not self.ffmpeg or not self.ffprobe:
            raise RuntimeError("ffmpeg and ffprobe are required for editing")
        if not os.path.isfile(path):
            raise FileNotFoundError(path)

        old_stat = os.stat(path)
        old_size = old_stat.st_size
        meta = self.probe_video(path, old_stat)
        audio_codec_l = str(meta.get("audioCodec") or "").lower()
        has_audio = bool(meta.get("hasAudio") or audio_codec_l)
        total_ms = meta.get("durationMs", 0)
        valid_segments: list[tuple[int, int]] = []
        if segments and isinstance(segments, list):
            for seg in segments:
                if not isinstance(seg, dict):
                    continue
                s_ms = max(0, int(seg.get("startMs", 0) or 0))
                e_ms = int(seg.get("endMs", 0) or 0)
                if total_ms > 0:
                    e_ms = min(e_ms, total_ms) if e_ms > 0 else total_ms
                if e_ms > s_ms + 200:
                    valid_segments.append((s_ms, e_ms))

        if len(valid_segments) == 1:
            start_ms, end_ms = valid_segments[0]
        elif not valid_segments:
            if total_ms > 0:
                end_ms = min(end_ms, total_ms) if end_ms > 0 else total_ms
            if start_ms < 0 or end_ms <= start_ms + 200:
                raise ValueError("Selected duration must be at least 200ms")

        is_multi_cut = len(valid_segments) > 1

        has_crop = False
        crop_filter = ""
        if crop and isinstance(crop, dict):
            x_f = max(0.0, min(0.95, float(crop.get("x", 0.0))))
            y_f = max(0.0, min(0.95, float(crop.get("y", 0.0))))
            w_f = max(0.05, min(1.0 - x_f, float(crop.get("w", 1.0))))
            h_f = max(0.05, min(1.0 - y_f, float(crop.get("h", 1.0))))
            if x_f > 0.005 or y_f > 0.005 or w_f < 0.995 or h_f < 0.995:
                has_crop = True
                crop_filter = (
                    f"crop=max(2\\,trunc(iw*{w_f:.5f}/2)*2):max(2\\,trunc(ih*{h_f:.5f}/2)*2):"
                    f"min(iw-2\\,trunc(iw*{x_f:.5f}/2)*2):min(ih-2\\,trunc(ih*{y_f:.5f}/2)*2)"
                )

        rot = int(rotate) % 360
        spd = max(0.25, min(4.0, float(speed)))
        bri = max(-0.5, min(0.5, float(brightness)))
        con = max(0.5, min(2.0, float(contrast)))
        sat = max(0.0, min(2.5, float(saturation)))
        shrp = max(0.0, min(1.0, float(sharpen)))
        f_sec = max(0.0, min(5.0, float(fade_sec)))
        has_color = abs(bri) > 0.005 or abs(con - 1.0) > 0.01 or abs(sat - 1.0) > 0.01

        needs_reencode = (
            mode == "compress"
            or has_crop
            or rot != 0
            or bool(flip_h)
            or bool(flip_v)
            or abs(spd - 1.0) > 0.02
            or bool(mute_audio)
            or has_color
            or shrp > 0.05
            or bool(deband)
            or bool(stabilize)
            or f_sec > 0.05
            or bool(normalize_audio)
        )

        if not is_multi_cut and not needs_reencode and save_mode == "overwrite" and not output_dir:
            return self.trim_and_replace(path, start_ms, end_ms, mode, crf, recycle_original, on_progress, proc_holder)

        start_s = start_ms / 1000.0
        dur_s = (
            sum((e - s) / 1000.0 for s, e in valid_segments)
            if is_multi_cut
            else (end_ms - start_ms) / 1000.0
        )
        out_dur_s = dur_s / spd
        parent = os.path.dirname(path)
        ext = os.path.splitext(os.path.basename(path))[1]
        out_ext = ext if ext.lower() in (".mp4", ".mov", ".mkv", ".m4v") else ".mp4"
        tmp_path = os.path.join(parent, f".deckvault_edit_{uuid.uuid4().hex}{out_ext}")

        try:
            if not needs_reencode:
                audio_copy_args = ["-c", "copy"]
                if (
                    out_ext.lower() in (".mp4", ".mov", ".m4v")
                    and audio_codec_l
                    and audio_codec_l not in ("aac", "mp3", "alac", "ac3", "eac3", "opus")
                ):
                    audio_copy_args = ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k"]
                if is_multi_cut:
                    seg_files: list[str] = []
                    concat_list_path = os.path.join(parent, f".deckvault_concat_{uuid.uuid4().hex}.txt")
                    try:
                        n_segs = len(valid_segments)
                        for idx, (s_ms, e_ms) in enumerate(valid_segments):
                            seg_tmp = os.path.join(parent, f".deckvault_seg_{idx}_{uuid.uuid4().hex}{out_ext}")
                            seg_files.append(seg_tmp)
                            s_sec = s_ms / 1000.0
                            seg_dur = (e_ms - s_ms) / 1000.0
                            seg_ff, seg_in = self._ts_edit_seek_args(path, old_size, s_sec)
                            seg_cmd = [
                                self.ffmpeg, "-y",
                                *seg_ff, *seg_in,
                                "-t", f"{seg_dur:.3f}",
                                "-map", "0:v?", "-map", "0:a?", "-map", "0:s?",
                                *audio_copy_args,
                                "-avoid_negative_ts", "make_zero",
                                seg_tmp,
                            ]
                            def _seg_progress(info: Any, i: int = idx) -> None:
                                if not on_progress:
                                    return
                                if isinstance(info, dict):
                                    pct = float(info.get("progressPct", 0.0) or 0.0)
                                    on_progress({**info, "progressPct": round(((i + pct / 100.0) / n_segs) * 90.0, 1)})
                                else:
                                    pct = float(info or 0.0)
                                    on_progress({"progressPct": round(((i + pct / 100.0) / n_segs) * 90.0, 1), "speed": "", "remainingSec": None})

                            self._run_ffmpeg_with_progress(
                                seg_cmd,
                                seg_dur,
                                _seg_progress if on_progress else None,
                                proc_holder,
                                f"ffmpeg segment {idx + 1} failed",
                            )
                        with open(concat_list_path, "w", encoding="utf-8") as cf:
                            for sf in seg_files:
                                escaped_sf = sf.replace("'", "'\\''")
                                cf.write(f"file '{escaped_sf}'\n")
                        concat_cmd = [
                            self.ffmpeg, "-y",
                            "-f", "concat", "-safe", "0",
                            "-i", concat_list_path,
                            "-c", "copy",
                            tmp_path,
                        ]
                        self._run_ffmpeg_with_progress(concat_cmd, dur_s, on_progress, proc_holder, "ffmpeg concat failed")
                    finally:
                        for sf in seg_files:
                            if os.path.exists(sf):
                                try:
                                    os.remove(sf)
                                except Exception:
                                    pass
                        if os.path.exists(concat_list_path):
                            try:
                                os.remove(concat_list_path)
                            except Exception:
                                pass
                else:
                    ed_ff, ed_in = self._ts_edit_seek_args(path, old_size, start_s)
                    cmd = [
                        self.ffmpeg, "-y",
                        *ed_ff, *ed_in,
                        "-t", f"{dur_s:.3f}",
                        "-map", "0:v?", "-map", "0:a?", "-map", "0:s?",
                        *audio_copy_args,
                        "-avoid_negative_ts", "make_zero",
                        tmp_path,
                    ]
                    self._run_ffmpeg_with_progress(cmd, dur_s, on_progress, proc_holder, "ffmpeg edit failed")
            else:
                vf_parts: list[str] = []
                if rot == 90:
                    vf_parts.append("transpose=1")
                elif rot == 180:
                    vf_parts.append("transpose=1,transpose=1")
                elif rot == 270:
                    vf_parts.append("transpose=2")
                if flip_h:
                    vf_parts.append("hflip")
                if flip_v:
                    vf_parts.append("vflip")
                if crop_filter:
                    vf_parts.append(crop_filter)
                if has_crop or rot != 0:
                    vf_parts.append("setsar=1")
                if stabilize:
                    vf_parts.append("deshake")
                if deband:
                    vf_parts.append("deband")
                if has_color:
                    # Exact RGB math matching W3C CSS filter:
                    # brightness(1 + bri) contrast(con) saturate(sat)
                    b_mult = max(0.0, 1.0 + bri)
                    vf_parts.append("format=rgb24")
                    if abs(bri) > 0.005 or abs(con - 1.0) > 0.01:
                        expr = f"clip((clip(val*{b_mult:.5f},0,255)-127.5)*{con:.5f}+127.5,0,255)"
                        vf_parts.append(f"lutrgb=r='{expr}':g='{expr}':b='{expr}'")
                    if abs(sat - 1.0) > 0.01:
                        rr = 0.213 + 0.787 * sat
                        rg = 0.715 - 0.715 * sat
                        rb = 0.072 - 0.072 * sat
                        gr = 0.213 - 0.213 * sat
                        gg = 0.715 + 0.285 * sat
                        gb = 0.072 - 0.072 * sat
                        br = 0.213 - 0.213 * sat
                        bg = 0.715 - 0.715 * sat
                        bb = 0.072 + 0.928 * sat
                        vf_parts.append(
                            f"colorchannelmixer=rr={rr:.5f}:rg={rg:.5f}:rb={rb:.5f}:"
                            f"gr={gr:.5f}:gg={gg:.5f}:gb={gb:.5f}:"
                            f"br={br:.5f}:bg={bg:.5f}:bb={bb:.5f}"
                        )
                    vf_parts.append("format=yuv420p")
                if shrp > 0.05:
                    vf_parts.append(f"cas=strength={shrp:.2f}")
                if f_sec > 0.05 and dur_s > f_sec * 2.1:
                    vf_parts.append(f"fade=t=in:st=0:d={f_sec:.2f}")
                    vf_parts.append(f"fade=t=out:st={max(0.0, dur_s - f_sec):.3f}:d={f_sec:.2f}")
                vf_parts.append("scale=trunc(iw/2)*2:trunc(ih/2)*2")
                if abs(spd - 1.0) > 0.02:
                    vf_parts.append(f"setpts={1.0 / spd:.5f}*PTS")

                af_parts: list[str] = []
                if has_audio and not mute_audio:
                    if normalize_audio:
                        af_parts.append("loudnorm=I=-16:TP=-1.5:LRA=11")
                    if f_sec > 0.05 and dur_s > f_sec * 2.1:
                        af_parts.append(f"afade=t=in:st=0:d={f_sec:.2f}")
                        af_parts.append(f"afade=t=out:st={max(0.0, dur_s - f_sec):.3f}:d={f_sec:.2f}")
                    if abs(spd - 1.0) > 0.02:
                        rem = spd
                        while rem > 2.0:
                            af_parts.append("atempo=2.0")
                            rem /= 2.0
                        while rem < 0.5:
                            af_parts.append("atempo=0.5")
                            rem /= 0.5
                        af_parts.append(f"atempo={rem:.4f}")

                crf = max(16, min(32, int(crf)))
                if is_multi_cut:
                    fc_parts: list[str] = []
                    n_segs = len(valid_segments)
                    use_audio = has_audio and not mute_audio
                    for idx, (s_ms, e_ms) in enumerate(valid_segments):
                        s_sec = s_ms / 1000.0
                        e_sec = e_ms / 1000.0
                        fc_parts.append(f"[0:v]trim=start={s_sec:.3f}:end={e_sec:.3f},setpts=PTS-STARTPTS[v{idx}]")
                        if use_audio:
                            fc_parts.append(f"[0:a]atrim=start={s_sec:.3f}:end={e_sec:.3f},asetpts=PTS-STARTPTS[a{idx}]")
                    if use_audio:
                        c_in = "".join(f"[v{i}][a{i}]" for i in range(n_segs))
                        fc_parts.append(f"{c_in}concat=n={n_segs}:v=1:a=1[vcat][acat]")
                    else:
                        c_in = "".join(f"[v{i}]" for i in range(n_segs))
                        fc_parts.append(f"{c_in}concat=n={n_segs}:v=1:a=0[vcat]")
                    if vf_parts:
                        fc_parts.append(f"[vcat]{','.join(vf_parts)}[vout]")
                        v_map = "[vout]"
                    else:
                        v_map = "[vcat]"
                    if use_audio and af_parts:
                        fc_parts.append(f"[acat]{','.join(af_parts)}[aout]")
                        a_map = "[aout]"
                    else:
                        a_map = "[acat]"
                    fc_ff, _ = self._ts_edit_seek_args(path, old_size, 0.0)
                    cmd = [
                        self.ffmpeg, "-y",
                        *fc_ff, "-i", path,
                        "-filter_complex", ";".join(fc_parts),
                        "-map", v_map,
                    ]
                    if mute_audio or not has_audio:
                        cmd.append("-an")
                    else:
                        cmd.extend(["-map", a_map])
                else:
                    ed_ff, ed_in = self._ts_edit_seek_args(path, old_size, start_s)
                    cmd = [
                        self.ffmpeg, "-y",
                        *ed_ff, *ed_in,
                        "-t", f"{dur_s:.3f}",
                        "-map", "0:v:0",
                    ]
                    if mute_audio:
                        cmd.append("-an")
                    else:
                        cmd.extend(["-map", "0:a?"])
                    if vf_parts:
                        cmd.extend(["-vf", ",".join(vf_parts)])
                    if af_parts and has_audio and not mute_audio:
                        cmd.extend(["-af", ",".join(af_parts)])
                cmd.extend([
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                    "-pix_fmt", "yuv420p",
                ])
                if not mute_audio:
                    cmd.extend(["-c:a", "aac", "-b:a", "192k"])
                if out_ext.lower() != ".mkv":
                    cmd.extend(["-movflags", "+faststart"])
                cmd.append(tmp_path)
                self._run_ffmpeg_with_progress(cmd, out_dur_s, on_progress, proc_holder, "ffmpeg edit failed")

            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) < 1024:
                raise RuntimeError("Edited output was empty or invalid")

            new_meta = self.probe_video(tmp_path)
            res = self._atomic_finish_media(tmp_path, path, "_edited", out_ext, save_mode, recycle_original, old_size, output_dir=output_dir)
            self.invalidate_media_caches(res["path"])
            final_stat = os.stat(res["path"])
            self.cache.put(res["path"], final_stat.st_mtime_ns, final_stat.st_size, new_meta)
            res["newDurationMs"] = new_meta.get("durationMs", 0)
            return res
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

    def save_snapshot(self, path: str, ms: int) -> str:
        """Save a full-resolution PNG/JPG frame capture next to the video."""
        if not self.ffmpeg:
            raise RuntimeError("ffmpeg not available")
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        parent = os.path.dirname(path)
        stem = os.path.splitext(os.path.basename(path))[0]
        sec = max(0.0, ms / 1000.0)
        dest = _resolve_unique_dest(parent, f"{stem}_frame_{int(ms)}ms.png", "rename")
        assert dest is not None
        snap_ff, snap_in = self._ts_edit_seek_args(path, os.path.getsize(path), sec)
        cmd = [
            self.ffmpeg, "-y",
            *snap_ff, *snap_in,
            "-frames:v", "1",
            "-q:v", "2",
            dest,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, creationflags=SUBPROCESS_FLAGS)
        if proc.returncode != 0 or not os.path.isfile(dest):
            raise RuntimeError("Snapshot extraction failed")
        return dest

    def has_encoder(self, encoder_name: str) -> bool:
        """Check whether the local ffmpeg binary supports a specific encoder."""
        if not self.ffmpeg:
            return False
        cache_attr = "_enc_cache"
        enc_map = getattr(self, cache_attr, None)
        if enc_map is None:
            enc_map = {}
            try:
                out = subprocess.check_output(
                    [self.ffmpeg, "-hide_banner", "-encoders"],
                    stderr=subprocess.DEVNULL, timeout=8, creationflags=SUBPROCESS_FLAGS,
                ).decode("utf-8", errors="replace")
                for key in ("libx264", "libx265", "libsvtav1"):
                    enc_map[key] = (key in out)
            except Exception:
                enc_map = {"libx264": True, "libx265": False}
            setattr(self, cache_attr, enc_map)
        return bool(enc_map.get(encoder_name, False))

    @staticmethod
    def _atomic_finish_media(
        tmp_path: str,
        orig_path: str,
        suffix: str,
        out_ext: str,
        save_mode: str,
        recycle_original: bool,
        old_size: int,
        output_dir: str = "",
    ) -> dict[str, Any]:
        new_size = os.path.getsize(tmp_path)
        parent = os.path.dirname(orig_path)
        stem = os.path.splitext(os.path.basename(orig_path))[0]
        if save_mode == "copy":
            target_dir = output_dir or parent
            if output_dir:
                os.makedirs(target_dir, exist_ok=True)
            dest_path = _resolve_unique_dest(target_dir, f"{stem}{suffix}{out_ext}", "rename") or orig_path
            os.replace(tmp_path, dest_path)
            return {
                "ok": True,
                "path": dest_path,
                "name": os.path.basename(dest_path),
                "oldSizeBytes": old_size,
                "newSizeBytes": new_size,
                "savedBytes": 0,
                "sizeDeltaBytes": new_size,
                "saveMode": "copy",
            }
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            dest_path = _resolve_unique_dest(output_dir, f"{stem}{suffix}{out_ext}", "rename") or os.path.join(output_dir, f"{stem}{suffix}{out_ext}")
            os.replace(tmp_path, dest_path)
            if os.path.normcase(os.path.abspath(orig_path)) != os.path.normcase(os.path.abspath(dest_path)):
                last_rm_err: Exception | None = None
                for attempt in range(3):
                    try:
                        if os.path.exists(orig_path):
                            if recycle_original:
                                send_to_recycle_bin(orig_path)
                            else:
                                os.remove(orig_path)
                        last_rm_err = None
                        break
                    except Exception as exc:
                        last_rm_err = exc
                        if attempt < 2:
                            gc.collect()
                            time.sleep(0.15)
                if last_rm_err is not None:
                    raise last_rm_err
            return {
                "ok": True,
                "path": dest_path,
                "name": os.path.basename(dest_path),
                "oldSizeBytes": old_size,
                "newSizeBytes": new_size,
                "savedBytes": max(0, old_size - new_size),
                "sizeDeltaBytes": new_size - old_size,
                "saveMode": "overwrite",
            }
        last_err: Exception | None = None
        for attempt in range(3):
            try:
                if recycle_original:
                    send_to_recycle_bin(orig_path)
                os.replace(tmp_path, orig_path)
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                if attempt < 2:
                    gc.collect()
                    time.sleep(0.15)
        if last_err is not None:
            raise last_err
        return {
            "ok": True,
            "path": orig_path,
            "name": os.path.basename(orig_path),
            "oldSizeBytes": old_size,
            "newSizeBytes": new_size,
            "savedBytes": max(0, old_size - new_size),
            "sizeDeltaBytes": new_size - old_size,
            "saveMode": "overwrite",
        }

    def estimate_compression(
        self,
        path: str,
        target_height: int = 0,
        crf: int = 24,
        codec: str = "h264",
        audio_kbps: int = 128,
        target_mb: float = 0.0,
        sample_probe: bool = False,
        quality: int = 82,
    ) -> dict[str, Any]:
        """Predict compressed output size (analytical, exact target MB, or fast 1.5s sample encode)."""
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        st = os.stat(path)
        old_size = st.st_size
        mtype = classify_media_type(path)

        if mtype == "image":
            from PIL import Image
            with Image.open(path) as im:
                ow, oh = im.size
                scale = (target_height / oh) if (target_height > 0 and target_height < oh) else 1.0
                nw = max(2, int(round(ow * scale)))
                nh = max(2, int(round(oh * scale)))
                if scale < 1.0:
                    im_resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
                else:
                    im_resized = im
                buf = io.BytesIO()
                ext_l = os.path.splitext(path)[1].lower()
                fmt_name = "WEBP" if ext_l == ".webp" else "JPEG"
                save_im = im_resized.convert("RGB") if fmt_name == "JPEG" else im_resized
                save_im.save(buf, format=fmt_name, quality=max(30, min(98, int(quality))), optimize=True)
                est_bytes = buf.tell()
                return {
                    "mediaType": "image",
                    "oldSizeBytes": old_size,
                    "estimatedBytes": est_bytes,
                    "oldWidth": ow,
                    "oldHeight": oh,
                    "newWidth": nw,
                    "newHeight": nh,
                    "method": "exact_preview",
                    "encoderUsed": fmt_name.lower(),
                }

        meta = self.probe_video(path, st)
        dur_s = max(0.5, meta.get("durationMs", 0) / 1000.0)
        ow = int(meta.get("width", 0) or 1920)
        oh = int(meta.get("height", 0) or 1080)
        scale = (target_height / oh) if (target_height > 0 and target_height < oh) else 1.0
        nw = max(2, int(round(ow * scale)) // 2 * 2)
        nh = max(2, int(round(oh * scale)) // 2 * 2)

        use_hevc = (codec.lower() in ("h265", "hevc")) and self.has_encoder("libx265")
        v_enc = "libx265" if use_hevc else "libx264"

        if target_mb > 0:
            est_bytes = max(32 * 1024, int(target_mb * 1024 * 1024))
            return {
                "mediaType": "video",
                "oldSizeBytes": old_size,
                "estimatedBytes": est_bytes,
                "oldWidth": ow,
                "oldHeight": oh,
                "newWidth": nw,
                "newHeight": nh,
                "durationMs": meta.get("durationMs", 0),
                "method": "target_size",
                "encoderUsed": v_enc,
            }

        method = "analytical"
        est_bytes: int | None = None
        if sample_probe and self.ffmpeg and dur_s >= 2.0:
            tmp_probe = os.path.join(
                os.path.dirname(path), f".deckvault_probe_{uuid.uuid4().hex}.mp4"
            )
            try:
                sample_dur = min(1.5, max(0.8, dur_s * 0.25))
                sample_start = max(0.0, (dur_s - sample_dur) * 0.5)
                cmd = [
                    self.ffmpeg, "-y", "-ss", f"{sample_start:.2f}", "-i", path,
                    "-t", f"{sample_dur:.2f}", "-map", "0:v:0",
                ]
                if audio_kbps > 0:
                    cmd.extend(["-map", "0:a?"])
                else:
                    cmd.append("-an")
                if target_height > 0 and target_height < oh:
                    cmd.extend(["-vf", f"scale=-2:{target_height}:flags=lanczos,setsar=1"])
                else:
                    cmd.extend(["-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1"])
                crf_clamped = max(16, min(36, int(crf)))
                cmd.extend(["-c:v", v_enc, "-preset", "veryfast", "-crf", str(crf_clamped), "-pix_fmt", "yuv420p"])
                if audio_kbps > 0:
                    cmd.extend(["-c:a", "aac", "-b:a", f"{int(audio_kbps)}k"])
                cmd.append(tmp_probe)
                proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45, creationflags=SUBPROCESS_FLAGS)
                if proc.returncode == 0 and os.path.isfile(tmp_probe) and os.path.getsize(tmp_probe) > 2048:
                    sample_size = os.path.getsize(tmp_probe)
                    est_bytes = max(32 * 1024, int((sample_size / sample_dur) * dur_s * 1.03))
                    method = "sample_probe"
            except Exception:
                est_bytes = None
            finally:
                if os.path.exists(tmp_probe):
                    try:
                        os.remove(tmp_probe)
                    except OSError:
                        pass

        if est_bytes is None:
            pix_ratio = (nw * nh) / max(1, ow * oh)
            # Baseline H.264 bitrate around 2.8 Mbps at 1080p CRF 23 scaled by resolution & CRF
            crf_factor = 2.0 ** ((23.0 - float(crf)) / 6.0)
            codec_factor = 0.66 if use_hevc else 1.0
            src_bps = int(meta.get("bitrate", 0) or (old_size * 8 / dur_s))
            base_v_bps = min(max(src_bps * 0.85, 400_000), max(3_500_000 * pix_ratio, src_bps * 0.92))
            est_v_bps = max(160_000, base_v_bps * (pix_ratio ** 0.82) * crf_factor * codec_factor)
            est_a_bps = max(0, int(audio_kbps)) * 1000
            est_bytes = max(32 * 1024, int(((est_v_bps + est_a_bps) / 8.0) * dur_s))

        return {
            "mediaType": "video",
            "oldSizeBytes": old_size,
            "estimatedBytes": est_bytes,
            "oldWidth": ow,
            "oldHeight": oh,
            "newWidth": nw,
            "newHeight": nh,
            "durationMs": meta.get("durationMs", 0),
            "method": method,
            "encoderUsed": v_enc,
        }

    def compress_media(
        self,
        path: str,
        target_height: int = 0,
        crf: int = 24,
        codec: str = "h264",
        audio_kbps: int = 128,
        target_mb: float = 0.0,
        save_mode: str = "copy",
        recycle_original: bool = False,
        quality: int = 82,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Compress an image or video cleanly with optional target size MB or CRF quality."""
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        old_stat = os.stat(path)
        old_size = old_stat.st_size
        parent = os.path.dirname(path)
        mtype = classify_media_type(path)
        ext = os.path.splitext(path)[1].lower()

        if mtype == "image":
            from PIL import Image
            if on_progress:
                on_progress({"progressPct": 25.0, "speed": "", "remainingSec": None})
            out_ext = ext if ext in (".jpg", ".jpeg", ".webp", ".png") else ".jpg"
            tmp_path = os.path.join(parent, f".deckvault_cmp_{uuid.uuid4().hex}{out_ext}")
            try:
                with Image.open(path) as im:
                    ow, oh = im.size
                    if target_height > 0 and target_height < oh:
                        nw = max(2, int(round(ow * (target_height / oh))))
                        im = im.resize((nw, int(target_height)), Image.Resampling.LANCZOS)
                    q = max(30, min(98, int(quality)))
                    if out_ext in (".jpg", ".jpeg"):
                        im.convert("RGB").save(tmp_path, format="JPEG", quality=q, optimize=True)
                    elif out_ext == ".webp":
                        im.save(tmp_path, format="WEBP", quality=q, method=4)
                    else:
                        im.save(tmp_path, format="PNG", optimize=True)
                res = self._atomic_finish_media(tmp_path, path, "_compressed", out_ext, save_mode, recycle_original, old_size)
                self.invalidate_media_caches(path)
                return res
            except Exception:
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass
                raise

        if not self.ffmpeg or not self.ffprobe:
            raise RuntimeError("FFmpeg is required for video compression")
        meta = self.probe_video(path, old_stat)
        dur_s = max(0.5, meta.get("durationMs", 0) / 1000.0)
        oh = int(meta.get("height", 0) or 1080)
        has_audio = bool(meta.get("hasAudio") or meta.get("audioCodec"))
        use_hevc = (codec.lower() in ("h265", "hevc")) and self.has_encoder("libx265")
        v_enc = "libx265" if use_hevc else "libx264"
        out_ext = ".mp4" if save_mode == "copy" else (ext if ext in (".mp4", ".mov", ".mkv", ".m4v") else ".mp4")
        tmp_path = os.path.join(parent, f".deckvault_cmp_{uuid.uuid4().hex}{out_ext}")

        try:
            cmd = [self.ffmpeg, "-y", "-i", path, "-map", "0:v:0"]
            if audio_kbps <= 0:
                cmd.append("-an")
            else:
                cmd.extend(["-map", "0:a?"])
            if target_height > 0 and target_height < oh:
                cmd.extend(["-vf", f"scale=-2:{int(target_height)}:flags=lanczos,setsar=1,format=yuv420p"])
            else:
                cmd.extend(["-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1,format=yuv420p"])
            cmd.extend(["-fps_mode", "cfr", "-c:v", v_enc, "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "60", "-keyint_min", "30", "-max_muxing_queue_size", "1024"])
            if use_hevc:
                cmd.extend(["-tag:v", "hvc1"])
            if target_mb > 0:
                total_bps = (float(target_mb) * 1024 * 1024 * 8.0) / dur_s
                a_bps = max(0, int(audio_kbps)) * 1000 if (audio_kbps > 0 and has_audio) else 0
                v_bps = max(120_000, int((total_bps - a_bps) * 0.94))
                v_kbps = max(120, v_bps // 1000)
                cmd.extend(["-b:v", f"{v_kbps}k", "-maxrate", f"{int(v_kbps * 1.5)}k", "-bufsize", f"{v_kbps * 2}k"])
            else:
                cmd.extend(["-crf", str(max(16, min(36, int(crf))))])
            if audio_kbps > 0:
                cmd.extend(["-c:a", "aac", "-b:a", f"{int(audio_kbps)}k"])
            if out_ext != ".mkv":
                cmd.extend(["-movflags", "+faststart"])
            cmd.append(tmp_path)

            self._run_ffmpeg_with_progress(cmd, dur_s, on_progress, proc_holder, "FFmpeg compression failed")
            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) < 1024:
                raise RuntimeError("Compression output was empty or invalid")
            res = self._atomic_finish_media(tmp_path, path, "_compressed", out_ext, save_mode, recycle_original, old_size)
            self.invalidate_media_caches(path)
            st_new = os.stat(res["path"])
            self.cache.put(res["path"], st_new.st_mtime_ns, st_new.st_size, self.probe_video(res["path"], st_new))
            return res
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

    def upscale_media(
        self,
        path: str,
        preset: str = "2x",
        sharpen: float = 0.9,
        denoise: bool = False,
        fps60: bool = False,
        crf: int = 19,
        save_mode: str = "copy",
        recycle_original: bool = False,
        mode: str = "cas",
        denoise_mode: str = "off",
        deband: bool = False,
        stabilize: bool = False,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Upscale and detail-enhance a video or image cleanly (CAS, Anime, Restore + Optional 60 FPS / Stabilize)."""
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        old_stat = os.stat(path)
        old_size = old_stat.st_size
        parent = os.path.dirname(path)
        mtype = classify_media_type(path)
        ext = os.path.splitext(path)[1].lower()
        sharp_v = max(0.0, min(2.0, float(sharpen)))
        up_mode = str(mode or "cas").lower()
        dn_mode = str(denoise_mode or ("fast" if denoise else "off")).lower()
        if denoise and dn_mode == "off":
            dn_mode = "fast"

        if mtype == "image":
            from PIL import Image, ImageFilter
            if on_progress:
                on_progress({"progressPct": 25.0, "speed": "", "remainingSec": None})
            out_ext = ext if ext in (".png", ".jpg", ".jpeg", ".webp") else ".png"
            tmp_path = os.path.join(parent, f".deckvault_up_{uuid.uuid4().hex}{out_ext}")
            try:
                with Image.open(path) as im:
                    work = im
                    if dn_mode != "off" or up_mode == "restore":
                        work = work.filter(ImageFilter.MedianFilter(size=3))
                    ow, oh = work.size
                    target_map = {"4k": 3840, "1440p": 2560, "1080p": 1920}
                    if preset in target_map:
                        tw = target_map[preset]
                        nw = max(ow, tw)
                        nh = int(round(oh * (nw / max(1, ow))))
                    else:
                        nw, nh = ow * 2, oh * 2
                    up = work.resize((nw, nh), Image.Resampling.LANCZOS)
                    if sharp_v > 0.05:
                        up = up.filter(ImageFilter.UnsharpMask(radius=2.0, percent=int(sharp_v * 120), threshold=2))
                    if out_ext in (".jpg", ".jpeg"):
                        up.convert("RGB").save(tmp_path, format="JPEG", quality=95, optimize=True)
                    elif out_ext == ".webp":
                        up.save(tmp_path, format="WEBP", quality=94, method=4)
                    else:
                        up.save(tmp_path, format="PNG", optimize=True)
                res = self._atomic_finish_media(tmp_path, path, f"_upscaled_{preset}", out_ext, save_mode, recycle_original, old_size)
                self.invalidate_media_caches(path)
                return res
            except Exception:
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass
                raise

        if not self.ffmpeg or not self.ffprobe:
            raise RuntimeError("FFmpeg is required for video upscaling")
        meta = self.probe_video(path, old_stat)
        dur_s = max(0.5, meta.get("durationMs", 0) / 1000.0)
        ow = int(meta.get("width", 0) or 1280)
        oh = int(meta.get("height", 0) or 720)
        target_long = {"4k": 3840, "1440p": 2560, "1080p": 1920}.get(preset, 0)
        if target_long > 0:
            if ow >= oh:
                nw_f = float(target_long)
                nh_f = oh * (target_long / max(1, ow))
            else:
                nh_f = float(target_long)
                nw_f = ow * (target_long / max(1, oh))
        else:
            scale_f = min(2.0, 3840.0 / max(1, ow, oh))
            nw_f = ow * scale_f
            nh_f = oh * scale_f
        nw = max(2, min(3840, (int(round(nw_f)) // 2) * 2))
        nh = max(2, min(3840, (int(round(nh_f)) // 2) * 2))

        out_ext = ".mp4" if save_mode == "copy" else (ext if ext in (".mp4", ".mov", ".mkv", ".m4v") else ".mp4")
        tmp_path = os.path.join(parent, f".deckvault_up_{uuid.uuid4().hex}{out_ext}")
        try:
            vf_parts: list[str] = []
            if stabilize:
                vf_parts.append("deshake")
            if deband or up_mode == "restore":
                vf_parts.append("deband")
            if dn_mode == "hq":
                vf_parts.append("nlmeans=s=3.5:p=5:r=9")
            elif dn_mode == "fast" or (up_mode in ("anime", "restore") and dn_mode == "off"):
                vf_parts.append("hqdn3d=2.0:1.5:3.0:2.5" if up_mode == "restore" else "hqdn3d=1.6:1.2:2.4:1.8")

            vf_parts.append(f"scale={nw}:{nh}:flags=lanczos")

            if sharp_v > 0.05:
                cas_s = max(0.05, min(1.0, sharp_v * 0.72))
                vf_parts.append(f"cas=strength={cas_s:.2f}")
            if fps60:
                vf_parts.append("framerate=fps=60")
            vf_parts.append("setsar=1")

            cmd = [self.ffmpeg, "-y", "-i", path, "-map", "0:v:0", "-map", "0:a?"]
            cmd.extend([
                "-vf", ",".join(vf_parts),
                "-c:v", "libx264", "-preset", "fast",
                "-crf", str(max(14, min(28, int(crf)))),
                "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k",
            ])
            if out_ext != ".mkv":
                cmd.extend(["-movflags", "+faststart"])
            cmd.append(tmp_path)

            self._run_ffmpeg_with_progress(cmd, dur_s, on_progress, proc_holder, "FFmpeg upscale failed")
            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) < 1024:
                raise RuntimeError("Upscale output was empty or invalid")
            res = self._atomic_finish_media(tmp_path, path, f"_upscaled_{preset}", out_ext, save_mode, recycle_original, old_size)
            self.invalidate_media_caches(path)
            st_new = os.stat(res["path"])
            self.cache.put(res["path"], st_new.st_mtime_ns, st_new.st_size, self.probe_video(res["path"], st_new))
            return res
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

    def extract_audio(
        self,
        path: str,
        fmt: str = "m4a",
        bitrate_kbps: int = 192,
        normalize: bool = False,
        start_ms: int = 0,
        end_ms: int = 0,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Extract audio track (MP3 or M4A) with optional trim range and loudness normalization."""
        if not self.ffmpeg or not self.ffprobe:
            raise RuntimeError("FFmpeg is required for audio extraction")
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        old_stat = os.stat(path)
        meta = self.probe_video(path, old_stat)
        if not meta.get("audioCodec"):
            raise ValueError("Source video has no audio stream")
        total_ms = int(meta.get("durationMs", 0) or 0)
        s_ms = max(0, int(start_ms))
        e_ms = int(end_ms) if int(end_ms) > s_ms + 200 else total_ms
        if total_ms > 0 and e_ms > 0:
            e_ms = min(e_ms, total_ms)
        dur_s = max(0.5, ((e_ms - s_ms) / 1000.0) if e_ms > s_ms else (total_ms / 1000.0))

        fmt_clean = str(fmt or "m4a").lower()
        if fmt_clean == "mp3" and self.has_encoder("libmp3lame"):
            out_ext, codec_name = ".mp3", "libmp3lame"
        else:
            out_ext, codec_name = ".m4a", "aac"

        parent = os.path.dirname(path)
        stem = os.path.splitext(os.path.basename(path))[0]
        tmp_path = os.path.join(parent, f".deckvault_aud_{uuid.uuid4().hex}{out_ext}")
        try:
            cmd = [self.ffmpeg, "-y"]
            if s_ms > 0:
                cmd.extend(["-ss", f"{s_ms / 1000.0:.3f}"])
            cmd.extend(["-i", path])
            if e_ms > s_ms and (s_ms > 0 or (total_ms > 0 and e_ms < total_ms - 100)):
                cmd.extend(["-t", f"{(e_ms - s_ms) / 1000.0:.3f}"])
            cmd.extend(["-vn", "-map", "0:a:0"])
            if normalize:
                cmd.extend(["-af", "loudnorm=I=-16:TP=-1.5:LRA=11"])
            cmd.extend(["-c:a", codec_name, "-b:a", f"{max(64, min(320, int(bitrate_kbps)))}k"])
            if out_ext == ".m4a":
                cmd.extend(["-movflags", "+faststart"])
            cmd.append(tmp_path)

            self._run_ffmpeg_with_progress(cmd, dur_s, on_progress, proc_holder, "Audio extraction failed")
            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) < 512:
                raise RuntimeError("Extracted audio file was empty")
            dest_path = _resolve_unique_dest(parent, f"{stem}_audio{out_ext}", "rename") or tmp_path
            os.replace(tmp_path, dest_path)
            sz = os.path.getsize(dest_path)
            return {
                "ok": True,
                "path": dest_path,
                "name": os.path.basename(dest_path),
                "oldSizeBytes": old_stat.st_size,
                "newSizeBytes": sz,
                "savedBytes": 0,
                "sizeDeltaBytes": sz,
                "saveMode": "copy",
            }
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

    def edit_image(
        self,
        path: str,
        crop: dict[str, Any] | None = None,
        rotate: int = 0,
        flip_h: bool = False,
        flip_v: bool = False,
        brightness: float = 0.0,
        contrast: float = 1.0,
        saturation: float = 1.0,
        sharpen: float = 0.0,
        out_format: str = "orig",
        quality: int = 94,
        save_mode: str = "copy",
        recycle_original: bool = False,
        output_dir: str = "",
        on_progress: Any = None,
    ) -> dict[str, Any]:
        """Crop, rotate, flip, color-adjust, and sharpen an image matching CSS preview 1:1."""
        from PIL import Image, ImageEnhance, ImageFilter, ImageOps

        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        old_stat = os.stat(path)
        old_size = old_stat.st_size
        parent = os.path.dirname(path)
        orig_ext = os.path.splitext(path)[1].lower()
        fmt = str(out_format or "orig").lower().lstrip(".")
        if fmt in ("orig", "original", ""):
            out_ext = orig_ext if orig_ext in (".jpg", ".jpeg", ".png", ".webp") else ".png"
        elif fmt in ("jpg", "jpeg"):
            out_ext = ".jpg"
        elif fmt == "webp":
            out_ext = ".webp"
        else:
            out_ext = ".png"

        if on_progress:
            on_progress({"progressPct": 20.0, "speed": "", "remainingSec": None})

        tmp_path = os.path.join(parent, f".deckvault_imgedit_{uuid.uuid4().hex}{out_ext}")
        try:
            with Image.open(path) as raw_im:
                im = ImageOps.exif_transpose(raw_im)
                rot = int(rotate) % 360
                if rot == 90:
                    im = im.transpose(Image.Transpose.ROTATE_270)
                elif rot == 180:
                    im = im.transpose(Image.Transpose.ROTATE_180)
                elif rot == 270:
                    im = im.transpose(Image.Transpose.ROTATE_90)
                if flip_h:
                    im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if flip_v:
                    im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

                if isinstance(crop, dict):
                    iw, ih = im.size
                    cx = max(0.0, min(0.98, float(crop.get("x", 0.0))))
                    cy = max(0.0, min(0.98, float(crop.get("y", 0.0))))
                    cw = max(0.02, min(1.0 - cx, float(crop.get("w", 1.0))))
                    ch = max(0.02, min(1.0 - cy, float(crop.get("h", 1.0))))
                    if cx > 0.002 or cy > 0.002 or cw < 0.998 or ch < 0.998:
                        left = int(round(cx * iw))
                        top = int(round(cy * ih))
                        right = max(left + 2, int(round((cx + cw) * iw)))
                        bottom = max(top + 2, int(round((cy + ch) * ih)))
                        im = im.crop((left, top, min(iw, right), min(ih, bottom)))

                if on_progress:
                    on_progress({"progressPct": 55.0, "speed": "", "remainingSec": None})

                has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                alpha_band = im.convert("RGBA").getchannel("A") if has_alpha else None
                work = im.convert("RGB")

                bri = max(-0.5, min(0.5, float(brightness)))
                con = max(0.5, min(2.0, float(contrast)))
                sat = max(0.0, min(2.0, float(saturation)))
                shp = max(0.0, min(1.0, float(sharpen)))

                if abs(bri) > 0.005:
                    work = ImageEnhance.Brightness(work).enhance(max(0.05, 1.0 + bri))
                if abs(con - 1.0) > 0.005:
                    work = ImageEnhance.Contrast(work).enhance(con)
                if abs(sat - 1.0) > 0.005:
                    work = ImageEnhance.Color(work).enhance(sat)
                if shp > 0.02:
                    work = work.filter(ImageFilter.UnsharpMask(radius=1.5, percent=int(shp * 150), threshold=2))

                if alpha_band is not None and out_ext in (".png", ".webp"):
                    work = work.convert("RGBA")
                    work.putalpha(alpha_band)

                q = max(40, min(98, int(quality)))
                if out_ext in (".jpg", ".jpeg"):
                    work.convert("RGB").save(tmp_path, format="JPEG", quality=q, optimize=True)
                elif out_ext == ".webp":
                    work.save(tmp_path, format="WEBP", quality=q, method=4)
                else:
                    work.save(tmp_path, format="PNG", optimize=True)

            if on_progress:
                on_progress({"progressPct": 90.0, "speed": "", "remainingSec": None})

            effective_mode = "copy" if (output_dir or out_ext != orig_ext) and save_mode == "copy" else save_mode
            res = self._atomic_finish_media(
                tmp_path, path, "_edited", out_ext, effective_mode, recycle_original, old_size, output_dir=output_dir
            )
            self.invalidate_media_caches(path)
            return res
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

    def export_gif(
        self,
        path: str,
        start_ms: int = 0,
        end_ms: int = 0,
        fps: int = 15,
        width: int = 640,
        crop: dict[str, Any] | None = None,
        rotate: int = 0,
        flip_h: bool = False,
        flip_v: bool = False,
        speed: float = 1.0,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Export a high-quality palette-optimized animated GIF from a video clip."""
        if not self.ffmpeg or not self.ffprobe:
            raise RuntimeError("FFmpeg is required for GIF export")
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        old_stat = os.stat(path)
        meta = self.probe_video(path, old_stat)
        total_ms = int(meta.get("durationMs", 0) or 0)
        s_ms = max(0, int(start_ms))
        e_ms = int(end_ms) if int(end_ms) > s_ms + 200 else min(total_ms, s_ms + 15000)
        if total_ms > 0:
            e_ms = min(e_ms, total_ms)
        if e_ms <= s_ms + 200:
            raise ValueError("GIF clip must be at least 200ms")
        # Cap accidental huge GIF renders to 45s
        if e_ms - s_ms > 45000:
            e_ms = s_ms + 45000

        spd = max(0.25, min(4.0, float(speed)))
        dur_s = (e_ms - s_ms) / 1000.0
        out_dur_s = dur_s / spd
        fps_v = max(5, min(30, int(fps)))
        w_v = max(160, min(1280, int(width)))
        rot = int(rotate) % 360

        vf_parts: list[str] = []
        if rot == 90:
            vf_parts.append("transpose=1")
        elif rot == 180:
            vf_parts.append("transpose=1,transpose=1")
        elif rot == 270:
            vf_parts.append("transpose=2")
        if flip_h:
            vf_parts.append("hflip")
        if flip_v:
            vf_parts.append("vflip")
        if crop and isinstance(crop, dict):
            x_f = max(0.0, min(0.95, float(crop.get("x", 0.0))))
            y_f = max(0.0, min(0.95, float(crop.get("y", 0.0))))
            w_f = max(0.05, min(1.0 - x_f, float(crop.get("w", 1.0))))
            h_f = max(0.05, min(1.0 - y_f, float(crop.get("h", 1.0))))
            if x_f > 0.005 or y_f > 0.005 or w_f < 0.995 or h_f < 0.995:
                vf_parts.append(
                    f"crop=max(2\\,trunc(iw*{w_f:.5f}/2)*2):max(2\\,trunc(ih*{h_f:.5f}/2)*2):"
                    f"min(iw-2\\,trunc(iw*{x_f:.5f}/2)*2):min(ih-2\\,trunc(ih*{y_f:.5f}/2)*2)"
                )
        if abs(spd - 1.0) > 0.02:
            vf_parts.append(f"setpts={1.0 / spd:.5f}*PTS")
        vf_parts.append(f"fps={fps_v},scale='min({w_v},iw)':-1:flags=lanczos")
        pre_chain = ",".join(vf_parts)
        vf_full = f"{pre_chain},split[s0][s1];[s0]palettegen=stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3"

        parent = os.path.dirname(path)
        stem = os.path.splitext(os.path.basename(path))[0]
        tmp_path = os.path.join(parent, f".deckvault_gif_{uuid.uuid4().hex}.gif")
        try:
            cmd = [
                self.ffmpeg, "-y",
                "-ss", f"{s_ms / 1000.0:.3f}",
                "-i", path,
                "-t", f"{dur_s:.3f}",
                "-vf", vf_full,
                "-loop", "0",
                tmp_path,
            ]
            self._run_ffmpeg_with_progress(cmd, out_dur_s, on_progress, proc_holder, "GIF export failed")
            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) < 512:
                raise RuntimeError("GIF output was empty")
            dest_path = _resolve_unique_dest(parent, f"{stem}_clip.gif", "rename") or tmp_path
            os.replace(tmp_path, dest_path)
            sz = os.path.getsize(dest_path)
            return {
                "ok": True,
                "path": dest_path,
                "name": os.path.basename(dest_path),
                "oldSizeBytes": old_stat.st_size,
                "newSizeBytes": sz,
                "savedBytes": 0,
                "sizeDeltaBytes": sz,
                "saveMode": "copy",
            }
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise

    def merge_videos(
        self,
        paths: list[str],
        out_dir: str = "",
        output_name: str = "Merged_Video.mp4",
        crf: int = 20,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Join 2+ videos into a single MP4, normalizing aspect ratio, FPS, and audio streams."""
        if not self.ffmpeg or not self.ffprobe:
            raise RuntimeError("FFmpeg is required for merging videos")
        clean_paths = [p for p in paths if p and os.path.isfile(p)]
        if len(clean_paths) < 2:
            raise ValueError("Select at least 2 videos to merge")

        metas: list[dict[str, Any]] = []
        total_dur_s = 0.0
        max_w, max_h, max_fps = 0, 0, 30.0
        any_audio = False
        for p in clean_paths:
            m = self.probe_video(p)
            metas.append(m)
            total_dur_s += max(0.2, float(m.get("durationMs", 0) or 0) / 1000.0)
            w = int(m.get("width", 0) or 1280)
            h = int(m.get("height", 0) or 720)
            if w * h > max_w * max_h:
                max_w, max_h = w, h
            if m.get("fps"):
                max_fps = max(max_fps, min(60.0, float(m["fps"])))
            if m.get("hasAudio") or m.get("audioCodec"):
                any_audio = True

        tw = max(2, min(1920, (max_w // 2) * 2 or 1280))
        th = max(2, min(1920, (max_h // 2) * 2 or 720))
        tfps = max(24, min(60, int(round(max_fps))))

        dest_dir = out_dir if (out_dir and os.path.isdir(out_dir)) else os.path.dirname(clean_paths[0])
        base_name = os.path.basename(str(output_name or "Merged_Video.mp4").strip())
        if not base_name.lower().endswith(".mp4"):
            base_name = os.path.splitext(base_name)[0] + ".mp4"
        tmp_path = os.path.join(dest_dir, f".deckvault_merge_{uuid.uuid4().hex}.mp4")

        try:
            cmd = [self.ffmpeg, "-y"]
            for p in clean_paths:
                cmd.extend(["-i", p])

            fc_parts: list[str] = []
            concat_inputs: list[str] = []
            for idx, m in enumerate(metas):
                fc_parts.append(
                    f"[{idx}:v]scale={tw}:{th}:force_original_aspect_ratio=decrease,"
                    f"pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps={tfps},format=yuv420p[v{idx}]"
                )
                concat_inputs.append(f"[v{idx}]")
                if any_audio:
                    if m.get("hasAudio") or m.get("audioCodec"):
                        fc_parts.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,aresample=async=1[a{idx}]")
                    else:
                        d_clip = max(0.1, float(m.get("durationMs", 1000) or 1000) / 1000.0)
                        fc_parts.append(f"anullsrc=channel_layout=stereo:sample_rate=48000,atrim=duration={d_clip:.3f}[a{idx}]")
                    concat_inputs.append(f"[a{idx}]")

            fc_parts.append(f"{''.join(concat_inputs)}concat=n={len(clean_paths)}:v=1:a={1 if any_audio else 0}[vout]{'[aout]' if any_audio else ''}")
            cmd.extend(["-filter_complex", ";".join(fc_parts), "-map", "[vout]"])
            if any_audio:
                cmd.extend(["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"])
            else:
                cmd.append("-an")
            cmd.extend([
                "-c:v", "libx264", "-preset", "veryfast", "-crf", str(max(16, min(28, int(crf)))),
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp_path,
            ])

            self._run_ffmpeg_with_progress(cmd, total_dur_s, on_progress, proc_holder, "Video merge failed")
            if not os.path.isfile(tmp_path) or os.path.getsize(tmp_path) < 1024:
                raise RuntimeError("Merged video output was empty")
            dest_path = _resolve_unique_dest(dest_dir, base_name, "rename") or tmp_path
            os.replace(tmp_path, dest_path)
            st_new = os.stat(dest_path)
            new_meta = self.probe_video(dest_path, st_new)
            self.cache.put(dest_path, st_new.st_mtime_ns, st_new.st_size, new_meta)
            return {
                "ok": True,
                "path": dest_path,
                "name": os.path.basename(dest_path),
                "oldSizeBytes": sum(os.path.getsize(p) for p in clean_paths if os.path.isfile(p)),
                "newSizeBytes": st_new.st_size,
                "savedBytes": 0,
                "sizeDeltaBytes": st_new.st_size,
                "newDurationMs": new_meta.get("durationMs", 0),
                "saveMode": "copy",
            }
        except Exception:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            raise


class FleetStore:
    """Persists remote paired devices (Laptop, Tablet, Fold, iPhone) for the PC Desktop App."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.path = CONFIG_DIR / "fleet_hosts.json"
        self.hosts: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.hosts = data
            except Exception:
                self.hosts = []

    def _save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.hosts, f, indent=2)
        os.replace(tmp, self.path)

    def public_list(self) -> list[dict[str, Any]]:
        with self._lock:
            return [
                {
                    "hostId": h.get("hostId", ""),
                    "name": h.get("name", ""),
                    "label": h.get("label", h.get("name", "")),
                    "ip": h.get("ip", ""),
                    "port": int(h.get("port", DEFAULT_HTTP_PORT)),
                    "os": h.get("os", "Device"),
                }
                for h in self.hosts
            ]

    def sync_list(self) -> list[dict[str, Any]]:
        with self._lock:
            return [
                {
                    "hostId": h.get("hostId", ""),
                    "name": h.get("name", ""),
                    "label": h.get("label", h.get("name", "")),
                    "ip": h.get("ip", ""),
                    "port": int(h.get("port", DEFAULT_HTTP_PORT)),
                    "os": h.get("os", "Device"),
                    "token": h.get("token", ""),
                }
                for h in self.hosts
                if h.get("ip") and h.get("token")
            ]

    def get(self, host_id: str) -> dict[str, Any] | None:
        with self._lock:
            for h in self.hosts:
                if h.get("hostId") == host_id:
                    return dict(h)
        return None

    def upsert(self, host: dict[str, Any]) -> None:
        with self._lock:
            self.hosts = [h for h in self.hosts if h.get("hostId") != host.get("hostId")]
            self.hosts.insert(0, host)
            self._save()

    def update_ip(self, host_id: str, new_ip: str) -> None:
        if not host_id or not new_ip or new_ip.startswith("127."):
            return
        with self._lock:
            changed = False
            for h in self.hosts:
                if h.get("hostId") == host_id and h.get("ip") != new_ip:
                    h["ip"] = new_ip
                    changed = True
            if changed:
                self._save()

    def remove(self, host_id: str) -> None:
        with self._lock:
            self.hosts = [h for h in self.hosts if h.get("hostId") != host_id]
            self._save()


class FavoritesStore:
    """Persists favorite folders across all devices (PC, Laptop, Tablet, Fold, iPhone)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.path = CONFIG_DIR / "favorites.json"
        self.items: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.items = data
            except Exception:
                self.items = []

    def _save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.items, f, indent=2)
        os.replace(tmp, self.path)

    def list_all(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self.items)

    def toggle(self, item: dict[str, Any]) -> tuple[bool, list[dict[str, Any]]]:
        hid = str(item.get("hostId", ""))
        path = str(item.get("path", ""))
        if not hid or not path:
            raise ValueError("hostId and path are required")
        with self._lock:
            exists = any(x.get("hostId") == hid and x.get("path") == path for x in self.items)
            if exists:
                self.items = [x for x in self.items if not (x.get("hostId") == hid and x.get("path") == path)]
                added = False
            else:
                clean_name = str(item.get("name") or os.path.basename(path.rstrip("\\/")) or path)
                self.items.insert(0, {
                    "hostId": hid,
                    "hostName": str(item.get("hostName", "Device")),
                    "os": str(item.get("os", "Device")),
                    "path": path,
                    "name": clean_name,
                })
                added = True
            self._save()
            return added, list(self.items)


def detect_gdrive_environment(config_data: dict[str, Any]) -> dict[str, Any]:
    """Detect Google Drive for Desktop sync paths and configured rclone remotes."""
    detected_dirs: list[str] = []
    if os.name == "nt":
        for letter in "DEFGHIJKLMNOPQRSTUVWXYZ":
            cand = f"{letter}:\\My Drive"
            if os.path.isdir(cand):
                detected_dirs.append(cand)
        for base in [
            Path.home() / "Google Drive",
            Path.home() / "My Drive",
        ]:
            if base.is_dir() and str(base) not in detected_dirs:
                detected_dirs.append(str(base))

    rclone_exe = find_binary("rclone")
    rclone_remotes: list[str] = []
    if rclone_exe:
        try:
            proc = subprocess.run([rclone_exe, "listremotes"], capture_output=True, text=True, timeout=5, creationflags=SUBPROCESS_FLAGS)
            if proc.returncode == 0:
                rclone_remotes = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
        except Exception:
            pass

    saved_dir = str(config_data.get("gdrive_backup_dir", "") or "")
    saved_remote = str(config_data.get("gdrive_rclone_remote", "") or "")
    prefer_rclone = bool(config_data.get("gdrive_prefer_rclone", False))
    if not saved_dir and detected_dirs and not prefer_rclone:
        saved_dir = os.path.join(detected_dirs[0], "DeckVault Backup")

    drive_app_installed = os.path.isdir(r"C:\Program Files\Google\Drive File Stream") or bool(detected_dirs)
    return {
        "driveAppInstalled": drive_app_installed,
        "detectedDirs": detected_dirs,
        "savedDir": saved_dir,
        "rcloneAvailable": bool(rclone_exe),
        "rclonePath": rclone_exe or "",
        "rcloneRemotes": rclone_remotes,
        "savedRemote": saved_remote,
        "preferRclone": prefer_rclone,
    }


def _stat_cloud_usage(path: str) -> tuple[int, int]:
    try:
        u = shutil.disk_usage(path)
        return int(u.free), int(u.total)
    except OSError:
        return 0, 0


def detect_cloud_storage_providers(config_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Detect Google Drive, OneDrive, Dropbox, iCloud, MEGA & custom cloud/network folders."""
    providers: list[dict[str, Any]] = []
    seen_paths: set[str] = set()

    def add_entry(pid: str, name: str, provider_type: str, raw_path: str, custom: bool = False) -> None:
        if not raw_path:
            return
        norm = os.path.normpath(raw_path)
        if len(norm) == 2 and norm[1] == ":":
            norm += "\\"
        if not os.path.isdir(norm):
            return
        key = norm.lower()
        if key in seen_paths:
            return
        seen_paths.add(key)
        free_b, total_b = _stat_cloud_usage(norm)
        providers.append({
            "id": pid,
            "name": name,
            "provider": provider_type,
            "path": norm,
            "freeBytes": free_b,
            "totalBytes": total_b,
            "custom": custom,
            "online": True,
        })

    # 1. Google Drive (virtual mount X:\My Drive or Drive File Stream / Desktop)
    gd_env = detect_gdrive_environment(config_data)
    for idx, d in enumerate(gd_env.get("detectedDirs") or []):
        add_entry(f"gdrive_{idx}", "Google Drive", "gdrive", d)
    if os.name == "nt":
        for letter in "DEFGHIJKLMNOPQRSTUVWXYZ":
            root = f"{letter}:\\"
            if os.path.isdir(root) and "google" in get_drive_volume_label(root).lower():
                my_d = os.path.join(root, "My Drive")
                add_entry(f"gdrive_vol_{letter}", "Google Drive", "gdrive", my_d if os.path.isdir(my_d) else root)

    # 2. OneDrive / OneDrive for Business
    for env_k in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        val = os.environ.get(env_k, "")
        if val:
            lbl = "OneDrive" if env_k != "OneDriveCommercial" else "OneDrive Work"
            add_entry(f"onedrive_{env_k}", lbl, "onedrive", val)
    home = Path.home()
    add_entry("onedrive_home", "OneDrive", "onedrive", str(home / "OneDrive"))

    # 3. Dropbox (via info.json or ~\Dropbox)
    for info_base in (os.environ.get("LOCALAPPDATA", ""), os.environ.get("APPDATA", "")):
        if info_base:
            info_file = os.path.join(info_base, "Dropbox", "info.json")
            if os.path.isfile(info_file):
                try:
                    with open(info_file, "r", encoding="utf-8") as df:
                        dinfo = json.load(df)
                    for acct_k in ("personal", "business"):
                        p = (dinfo.get(acct_k) or {}).get("path", "")
                        if p:
                            add_entry(f"dropbox_{acct_k}", "Dropbox" if acct_k == "personal" else "Dropbox Business", "dropbox", p)
                except Exception:
                    pass
    add_entry("dropbox_home", "Dropbox", "dropbox", str(home / "Dropbox"))

    # 4. iCloud Drive / MEGA / Box / Nextcloud
    add_entry("icloud_home", "iCloud Drive", "icloud", str(home / "iCloudDrive"))
    add_entry("mega_home", "MEGA", "mega", str(home / "MEGA"))
    add_entry("box_home", "Box", "box", str(home / "Box"))
    add_entry("nextcloud_home", "Nextcloud", "nextcloud", str(home / "Nextcloud"))

    # 5. User-connected storage apps or custom network/cloud mounts
    for item in (config_data.get("cloud_providers", []) or []):
        if isinstance(item, dict) and item.get("path"):
            add_entry(
                str(item.get("id") or f"custom_{uuid.uuid4().hex[:8]}"),
                str(item.get("name") or "Cloud Folder"),
                str(item.get("provider") or "custom"),
                str(item.get("path")),
                custom=True,
            )

    return providers


DRAG_STAGING_DIR = CONFIG_DIR / "drag_staging"
OFFLOAD_STAGING_DIR = CONFIG_DIR / "offload_staging"


def _sanitize_stage_id(raw_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "", str(raw_id or "")).strip("_-")
    return cleaned or f"stage_{uuid.uuid4().hex[:10]}"


def _resolve_offload_stage_dir(stage_id: str, create: bool = True) -> Path:
    sid = _sanitize_stage_id(stage_id)
    base = OFFLOAD_STAGING_DIR.resolve()
    base.mkdir(parents=True, exist_ok=True)
    target = (base / sid).resolve()
    if os.path.commonpath([str(target).lower(), str(base).lower()]) != str(base).lower():
        raise PermissionError("Invalid offload stageId")
    if create:
        target.mkdir(parents=True, exist_ok=True)
    return target


def _cleanup_stale_offload_dirs(max_age_sec: int = 86400) -> None:
    try:
        if not OFFLOAD_STAGING_DIR.exists():
            return
        now = time.time()
        for entry in OFFLOAD_STAGING_DIR.iterdir():
            try:
                if entry.is_dir() and (now - entry.stat().st_mtime) > max_age_sec:
                    shutil.rmtree(entry, ignore_errors=True)
            except OSError:
                pass
    except OSError:
        pass


def _prepare_local_drag_files(rt: CompanionRuntime, host_id: str, paths: list[str]) -> list[str]:
    """Resolve local file paths or stage remote files locally so Explorer/Dropbox can accept drops."""
    local_id = rt.config.data["host_id"]
    out_paths: list[str] = []
    if not host_id or host_id == local_id:
        for raw_p in paths:
            safe = rt.config.resolve_safe_path(str(raw_p))
            if os.path.exists(safe):
                out_paths.append(safe)
        return out_paths

    host = rt.fleet.get(host_id)
    if not host:
        raise ValueError("Source paired device is not available")
    DRAG_STAGING_DIR.mkdir(parents=True, exist_ok=True)
    for raw_p in paths:
        src_p = str(raw_p)
        fname = os.path.basename(src_p.rstrip("\\/")) or f"file_{int(time.time())}"
        target = _resolve_unique_dest(str(DRAG_STAGING_DIR), fname, "overwrite")
        assert target is not None
        q = url_quote(src_p, safe="")
        req = urllib.request.Request(
            f"http://{host['ip']}:{host['port']}/api/stream?path={q}",
            headers={"X-DeckVault-Token": host["token"]},
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=180) as resp, open(target, "wb") as out:
            shutil.copyfileobj(resp, out)
        out_paths.append(target)
    return out_paths


def _set_windows_file_clipboard(local_paths: list[str]) -> None:
    """Copy real Windows FileDrop paths (CF_HDROP) onto the system clipboard."""
    if os.name != "nt" or not local_paths:
        return
    done = threading.Event()
    err_holder: list[Exception] = []

    def sta_worker() -> None:
        try:
            import clr
            clr.AddReference("System.Windows.Forms")
            import System
            from System.Windows.Forms import Clipboard
            from System.Collections.Specialized import StringCollection
            from System.Threading import ApartmentState, Thread

            def run_clip() -> None:
                try:
                    sc = StringCollection()
                    for p in local_paths:
                        sc.Add(os.path.abspath(p))
                    Clipboard.SetFileDropList(sc)
                except Exception as exc:
                    err_holder.append(exc)
                finally:
                    done.set()

            t = Thread(System.Threading.ThreadStart(run_clip))
            t.SetApartmentState(ApartmentState.STA)
            t.Start()
            t.Join(4000)
        except Exception as exc:
            err_holder.append(exc)
            done.set()

    sta_worker()
    done.wait(4.5)
    if err_holder:
        raise err_holder[0]


def discover_all_lan_hosts(self_host_id: str, http_port: int = DEFAULT_HTTP_PORT, udp_port: int = DEFAULT_UDP_PORT) -> list[dict[str, Any]]:
    """Find DeckVault devices over Wi-Fi via both UDP broadcast and fast TCP /24 ping sweep."""
    found: dict[str, dict[str, Any]] = {}
    lock = threading.Lock()

    def merge_host(item: dict[str, Any]) -> None:
        hid = str(item.get("hostId", ""))
        if not hid or hid == self_host_id or item.get("service") != "DeckVault":
            return
        with lock:
            prev = found.get(hid)
            if prev:
                ips = list(dict.fromkeys([*(item.get("ips") or []), *(prev.get("ips") or [])]))
                prev["ips"] = [i for i in ips if i and not i.startswith("127.")]
                if item.get("freeBytes", 0) > prev.get("freeBytes", 0):
                    prev["freeBytes"] = item["freeBytes"]
                    prev["totalBytes"] = item.get("totalBytes", 0)
            else:
                found[hid] = item

    def run_udp() -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.settimeout(0.45)
            targets = {"255.255.255.255"}
            for ip in get_local_ipv4_addresses():
                parts = ip.split(".")
                if len(parts) == 4:
                    targets.add(f"{parts[0]}.{parts[1]}.{parts[2]}.255")
            for _ in range(2):
                for tgt in targets:
                    try:
                        sock.sendto(DISCOVERY_MAGIC, (tgt, udp_port))
                    except OSError:
                        pass
                time.sleep(0.12)
            deadline = time.time() + 1.8
            while time.time() < deadline:
                try:
                    data, addr = sock.recvfrom(4096)
                    obj = json.loads(data.decode("utf-8"))
                    ips = [addr[0], *(obj.get("ips") or [])]
                    obj["ips"] = [i for i in dict.fromkeys(ips) if i and not i.startswith("127.")]
                    merge_host(obj)
                except socket.timeout:
                    pass
                except Exception:
                    pass
        finally:
            sock.close()

    def probe_ip(ip: str) -> None:
        try:
            with socket.create_connection((ip, http_port), timeout=0.32):
                pass
            req = urllib.request.Request(f"http://{ip}:{http_port}/api/ping", method="GET")
            with urllib.request.urlopen(req, timeout=0.65) as resp:
                if resp.status == 200:
                    ping = json.loads(resp.read().decode("utf-8"))
                    merge_host({
                        "service": ping.get("service", ""),
                        "version": ping.get("version", ""),
                        "hostId": ping.get("hostId", ""),
                        "deviceName": ping.get("deviceName", ip),
                        "port": http_port,
                        "ips": [ip],
                        "freeBytes": 0,
                        "totalBytes": 0,
                        "ffmpeg": bool(ping.get("ffmpeg", False)),
                        "os": ping.get("os", "Device"),
                    })
        except Exception:
            pass

    own_ips = set(get_local_ipv4_addresses())
    subnet_candidates: list[str] = []
    seen_prefixes: set[str] = set()
    for ip in own_ips:
        if ip.startswith(("192.168.", "10.", "172.")):
            parts = ip.split(".")
            if len(parts) == 4:
                pref = ".".join(parts[:3])
                if pref not in seen_prefixes:
                    seen_prefixes.add(pref)
                    for host_num in range(1, 255):
                        cand = f"{pref}.{host_num}"
                        if cand not in own_ips:
                            subnet_candidates.append(cand)

    with concurrent.futures.ThreadPoolExecutor(max_workers=64) as pool:
        f_udp = pool.submit(run_udp)
        futs = [pool.submit(probe_ip, cand) for cand in subnet_candidates]
        f_udp.result()
        concurrent.futures.wait(futs, timeout=2.5)

    return sorted(found.values(), key=lambda d: (0 if d.get("os") == "Windows" else 1, d.get("deviceName", "").lower()))


class JobManager:
    """Sequential background job queue with live FFmpeg progress and cancellation."""

    ROUTE_BY_TYPE = {
        "edit": "/api/video/edit",
        "image_edit": "/api/media/image-edit",
        "compress": "/api/media/compress",
        "upscale": "/api/media/upscale",
        "extract_audio": "/api/media/extract-audio",
        "gif": "/api/media/gif",
        "merge": "/api/media/merge",
    }

    def __init__(self, rt: "CompanionRuntime") -> None:
        self.rt = rt
        self._lock = threading.Lock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._order: list[str] = []
        self._proc_holders: dict[str, dict[str, Any]] = {}
        self._q: queue.Queue[tuple[str, str, dict[str, Any]]] = queue.Queue()
        self._worker = threading.Thread(target=self._run_worker, name="DeckVaultJobWorker", daemon=True)
        self._worker.start()

    @staticmethod
    def _build_title(job_type: str, payload: dict[str, Any]) -> str:
        name = os.path.basename(str(payload.get("path", "")).rstrip("\\/"))
        if job_type == "upscale":
            return f"Upscale ({str(payload.get('preset', '2x')).upper()}): {name}"
        if job_type == "compress":
            return f"Compress: {name}"
        if job_type == "edit":
            return f"Edit Studio: {name}"
        if job_type == "image_edit":
            return f"Pic Studio: {name}"
        if job_type == "extract_audio":
            return f"Extract Audio ({str(payload.get('format', 'm4a')).upper()}): {name}"
        if job_type == "gif":
            return f"GIF Clip: {name}"
        if job_type == "merge":
            cnt = len(payload.get("paths") or [])
            return f"Merge {cnt} Videos"
        return f"{job_type}: {name}"

    def enqueue(self, job_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        route = self.ROUTE_BY_TYPE.get(job_type)
        if not route:
            raise ValueError(f"Unsupported job type: {job_type}")
        job_id = f"job_{uuid.uuid4().hex[:10]}"
        src_path = str(payload.get("path") or ((payload.get("paths") or [""])[0]))
        local_id = self.rt.config.data["host_id"]
        host_id = str(payload.get("hostId") or local_id)
        exec_target = str(payload.get("execTarget") or "auto").strip().lower()
        target_note = "This PC"
        if host_id != local_id:
            peer = self.rt.fleet.get(host_id)
            peer_os = str((peer or {}).get("os", "")).lower()
            if exec_target != "local" and "android" not in peer_os and "ios" not in peer_os:
                target_note = f"Remote: {(peer or {}).get('label') or (peer or {}).get('name') or 'PC'}"
        rec = {
            "id": job_id,
            "type": job_type,
            "route": route,
            "title": str(payload.get("title") or self._build_title(job_type, payload)),
            "hostId": host_id,
            "execTarget": exec_target,
            "execNote": target_note,
            "sourcePath": src_path,
            "sourceName": os.path.basename(src_path.rstrip("\\/")) or "Media",
            "status": "queued",
            "progressPct": 0.0,
            "speed": "",
            "remainingSec": None,
            "message": f"Queued [{target_note}]",
            "createdAt": time.time(),
            "startedAt": None,
            "finishedAt": None,
            "outputPath": "",
            "outputDir": "",
            "outputName": "",
            "outputMediaType": "",
            "newSizeBytes": 0,
            "savedBytes": 0,
            "error": "",
            "payload": dict(payload),
        }
        with self._lock:
            self._jobs[job_id] = rec
            self._order.insert(0, job_id)
            self._proc_holders[job_id] = {"proc": None, "cancel": False, "remote_host": None, "remote_job_id": None}
            if len(self._order) > 60:
                for old_id in list(self._order[60:]):
                    old_j = self._jobs.get(old_id)
                    if old_j and old_j["status"] in ("done", "error", "cancelled"):
                        self._jobs.pop(old_id, None)
                        self._proc_holders.pop(old_id, None)
                        self._order.remove(old_id)
        self._q.put((job_id, route, dict(payload)))
        return dict(rec)

    def retry(self, job_id: str) -> dict[str, Any]:
        with self._lock:
            rec = self._jobs.get(job_id)
            if not rec:
                raise KeyError("Job not found")
            job_type = rec.get("type")
            payload = rec.get("payload")
        if not job_type or not isinstance(payload, dict):
            raise ValueError("Job payload unavailable for restart")
        return self.enqueue(str(job_type), dict(payload))

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            jobs = [dict(self._jobs[jid]) for jid in self._order if jid in self._jobs]
        active = [j for j in jobs if j["status"] == "running"]
        queued = [j for j in jobs if j["status"] == "queued"]
        overall = round(active[0]["progressPct"], 1) if active else (0.0 if queued else 100.0)
        return {
            "jobs": jobs,
            "runningCount": len(active),
            "queuedCount": len(queued),
            "activeCount": len(active) + len(queued),
            "overallPct": overall,
        }

    def cancel(self, job_id: str) -> dict[str, Any]:
        remote_host = None
        remote_job_id = None
        proc = None
        with self._lock:
            rec = self._jobs.get(job_id)
            holder = self._proc_holders.get(job_id)
            if not rec or not holder:
                raise KeyError("Job not found")
            if rec["status"] in ("done", "error", "cancelled"):
                return dict(rec)
            holder["cancel"] = True
            proc = holder.get("proc")
            remote_host = holder.get("remote_host")
            remote_job_id = holder.get("remote_job_id")
            if rec["status"] == "queued":
                rec["status"] = "cancelled"
                rec["finishedAt"] = time.time()
                rec["message"] = "Cancelled"
            else:
                rec["message"] = "Cancelling..."
        if proc is not None:
            _terminate_process_tree(proc)
        if remote_host and remote_job_id:
            def _cancel_remote() -> None:
                try:
                    creq = urllib.request.Request(
                        f"http://{remote_host['ip']}:{remote_host['port']}/api/jobs/cancel",
                        data=json.dumps({"id": remote_job_id}).encode("utf-8"),
                        headers={"X-DeckVault-Token": remote_host["token"], "Content-Type": "application/json"},
                        method="POST",
                    )
                    urllib.request.urlopen(creq, timeout=4).close()
                except Exception:
                    pass
            threading.Thread(target=_cancel_remote, daemon=True).start()
        return self.get(job_id) or {}

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            j = self._jobs.get(job_id)
            return dict(j) if j else None

    def clear_finished(self) -> int:
        removed = 0
        with self._lock:
            keep: list[str] = []
            for jid in self._order:
                j = self._jobs.get(jid)
                if j and j["status"] in ("done", "error", "cancelled"):
                    self._jobs.pop(jid, None)
                    self._proc_holders.pop(jid, None)
                    removed += 1
                else:
                    keep.append(jid)
            self._order = keep
        return removed

    def _run_worker(self) -> None:
        while True:
            job_id, route, payload = self._q.get()
            try:
                with self._lock:
                    rec = self._jobs.get(job_id)
                    holder = self._proc_holders.get(job_id)
                    if not rec or not holder or holder.get("cancel") or rec["status"] == "cancelled":
                        continue
                    rec["status"] = "running"
                    rec["startedAt"] = time.time()
                    rec["progressPct"] = 2.0
                    rec["message"] = f"Processing [{rec.get('execNote', 'This PC')}]..."

                def _on_prog(info: dict[str, Any]) -> None:
                    with self._lock:
                        r = self._jobs.get(job_id)
                        if not r or r["status"] != "running":
                            return
                        r["progressPct"] = float(info.get("progressPct", r["progressPct"]))
                        r["speed"] = str(info.get("speed", "") or "")
                        r["remainingSec"] = info.get("remainingSec")
                        spd_bit = f" • {r['speed']}" if r["speed"] else ""
                        eta_bit = f" • {int(round(r['remainingSec']))}s left" if r["remainingSec"] is not None else ""
                        where_bit = f"[{r.get('execNote', 'This PC')}] " if r.get("execNote") else ""
                        r["message"] = f"{where_bit}{r['progressPct']:.0f}%{spd_bit}{eta_bit}"

                res = self.rt.run_or_relay_media_op(route, payload, on_progress=_on_prog, proc_holder=holder)
                out_p = str(res.get("path", "") or "")
                with self._lock:
                    r = self._jobs.get(job_id)
                    if r:
                        r["status"] = "done"
                        r["progressPct"] = 100.0
                        r["remainingSec"] = 0
                        r["finishedAt"] = time.time()
                        r["outputPath"] = out_p
                        r["outputDir"] = os.path.dirname(out_p) if out_p else ""
                        r["outputName"] = str(res.get("name") or (os.path.basename(out_p) if out_p else ""))
                        r["outputMediaType"] = classify_media_type(out_p) if out_p else ""
                        r["newSizeBytes"] = int(res.get("newSizeBytes", 0) or 0)
                        r["savedBytes"] = int(res.get("savedBytes", 0) or 0)
                        r["message"] = "Completed"
            except InterruptedError:
                with self._lock:
                    r = self._jobs.get(job_id)
                    if r:
                        r["status"] = "cancelled"
                        r["finishedAt"] = time.time()
                        r["message"] = "Cancelled"
            except Exception as exc:
                self.rt.log(f"Queued job {job_id} error: {exc}")
                with self._lock:
                    r = self._jobs.get(job_id)
                    if r:
                        r["status"] = "error"
                        r["finishedAt"] = time.time()
                        r["error"] = str(exc)
                        r["message"] = "Failed"
            finally:
                self._q.task_done()


def resolve_host_ip_by_id(target_host_id: str, udp_port: int = DEFAULT_UDP_PORT, timeout_s: float = 0.9) -> str | None:
    """Fast UDP ping targeted at a single paired hostId when a phone/laptop IP changes over Wi-Fi."""
    if not target_host_id:
        return None
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.settimeout(0.25)
        targets = {"255.255.255.255"}
        for ip in get_local_ipv4_addresses():
            parts = ip.split(".")
            if len(parts) == 4:
                targets.add(f"{parts[0]}.{parts[1]}.{parts[2]}.255")
        deadline = time.time() + timeout_s
        for _ in range(2):
            for tgt in targets:
                try:
                    sock.sendto(DISCOVERY_MAGIC, (tgt, udp_port))
                except OSError:
                    pass
            while time.time() < deadline:
                try:
                    data, addr = sock.recvfrom(4096)
                    obj = json.loads(data.decode("utf-8"))
                    if obj.get("service") == "DeckVault" and str(obj.get("hostId", "")) == target_host_id:
                        cand_ips = [addr[0], *(obj.get("ips") or [])]
                        for c in cand_ips:
                            if c and not str(c).startswith("127."):
                                return str(c)
                except socket.timeout:
                    break
                except Exception:
                    continue
    except OSError:
        return None
    finally:
        sock.close()
    return None


class FleetHttpPool:
    """Thread-safe HTTP/1.1 Keep-Alive connection pool for snappy PC <-> Phone/Laptop proxying."""

    MAX_IDLE_AGE_SEC = 14.0

    def __init__(self, max_per_host: int = 8) -> None:
        self._max_per_host = max_per_host
        self._lock = threading.Lock()
        self._idle: dict[tuple[str, int], list[tuple[http.client.HTTPConnection, float]]] = {}

    def acquire(
        self,
        ip: str,
        port: int,
        timeout: float = 45.0,
        connect_timeout: float = 2.5,
    ) -> http.client.HTTPConnection:
        key = (ip, port)
        now = time.monotonic()
        stale: list[http.client.HTTPConnection] = []
        chosen: http.client.HTTPConnection | None = None
        with self._lock:
            bucket = self._idle.get(key)
            while bucket:
                conn, last_used = bucket.pop()
                if (now - last_used) <= self.MAX_IDLE_AGE_SEC and conn.sock is not None:
                    chosen = conn
                    break
                stale.append(conn)
        for old in stale:
            try:
                old.close()
            except Exception:
                pass
        if chosen is not None:
            chosen.timeout = timeout
            try:
                if chosen.sock is not None:
                    chosen.sock.settimeout(timeout)
                return chosen
            except Exception:
                try:
                    chosen.close()
                except Exception:
                    pass

        conn = http.client.HTTPConnection(ip, port, timeout=connect_timeout)
        conn.connect()
        conn.timeout = timeout
        if conn.sock is not None:
            conn.sock.settimeout(timeout)
        return conn

    def release(self, ip: str, port: int, conn: http.client.HTTPConnection, reusable: bool) -> None:
        if not reusable:
            try:
                conn.close()
            except Exception:
                pass
            return
        key = (ip, port)
        now = time.monotonic()
        with self._lock:
            bucket = self._idle.setdefault(key, [])
            if len(bucket) < self._max_per_host:
                bucket.append((conn, now))
                return
        try:
            conn.close()
        except Exception:
            pass


class CompanionRuntime:
    """Shared application state accessed by HTTP handlers and optional GUI."""

    def __init__(self) -> None:
        self.config = ServerConfig()
        self.fleet = FleetStore()
        self.fleet_pool = FleetHttpPool(max_per_host=8)
        self.favorites = FavoritesStore()
        self.desktop_token = secrets.token_urlsafe(32)
        self.cache = MetadataCache(CACHE_DB_PATH)
        self.indexer = DiskIndexer(self.config.get_roots)
        self.media = MediaService(self.cache)
        self.hls_manager = HlsSessionManager(self.media)
        self.ios_mp4_manager = IosMp4ExportManager(self.media)
        self.jobs = JobManager(self)
        self.active_clients: dict[str, float] = {}
        self._clients_lock = threading.Lock()
        self.events: queue.Queue[str] = queue.Queue(maxsize=200)
        self.update_lock = threading.Lock()
        self.update_cache: tuple[float, dict[str, Any]] | None = None
        self.update_status: dict[str, Any] = {
            "state": "idle",
            "progressPct": 0.0,
            "message": "",
            "targetVersion": "",
            "error": "",
        }

    def exec_local_media_op(
        self,
        route: str,
        path_str: str,
        body: dict[str, Any],
        force_copy: bool = False,
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if route == "/api/media/compress-estimate":
            return self.media.estimate_compression(
                path=path_str,
                target_height=int(body.get("targetHeight", 0) or 0),
                crf=int(body.get("crf", 24) or 24),
                codec=str(body.get("codec", "h264")),
                audio_kbps=int(body.get("audioKbps", 128) if body.get("audioKbps") is not None else 128),
                target_mb=float(body.get("targetMb", 0.0) or 0.0),
                sample_probe=bool(body.get("sampleProbe", False)),
                quality=int(body.get("quality", 82) or 82),
            )
        save_mode = "copy" if force_copy else str(body.get("saveMode", "copy"))
        recycle = bool(body.get("recycleOriginal", False))

        if route == "/api/media/image-edit":
            out_dir = os.path.join(os.path.dirname(path_str), "Edits") if bool(body.get("saveToEditsFolder", False)) else ""
            res = self.media.edit_image(
                path=path_str,
                crop=body.get("crop"),
                rotate=int(body.get("rotate", 0) or 0),
                flip_h=bool(body.get("flipH", False)),
                flip_v=bool(body.get("flipV", False)),
                brightness=float(body.get("brightness", 0.0) or 0.0),
                contrast=float(body.get("contrast", 1.0) if body.get("contrast") is not None else 1.0),
                saturation=float(body.get("saturation", 1.0) if body.get("saturation") is not None else 1.0),
                sharpen=float(body.get("sharpen", 0.0) or 0.0),
                out_format=str(body.get("format", "orig")),
                quality=int(body.get("quality", 94) or 94),
                save_mode=save_mode,
                recycle_original=recycle,
                output_dir=out_dir,
                on_progress=on_progress,
            )
            if not force_copy:
                self.indexer.adjust_ancestors(res["path"], res["sizeDeltaBytes"], 1 if res["saveMode"] == "copy" else 0, 0)
            return res

        if route == "/api/video/edit":
            out_dir = os.path.join(os.path.dirname(path_str), "Edits") if bool(body.get("saveToEditsFolder", False)) else ""
            res = self.media.edit_video(
                path=path_str,
                start_ms=int(body.get("startMs", 0) or 0),
                end_ms=int(body.get("endMs", 0) or 0),
                crop=body.get("crop"),
                rotate=int(body.get("rotate", 0) or 0),
                flip_h=bool(body.get("flipH", False)),
                flip_v=bool(body.get("flipV", False)),
                speed=float(body.get("speed", 1.0) or 1.0),
                mute_audio=bool(body.get("muteAudio", False)),
                mode=str(body.get("mode", "lossless")),
                crf=int(body.get("crf", 22) or 22),
                save_mode=str(body.get("saveMode", "overwrite")) if not force_copy else "copy",
                recycle_original=recycle,
                brightness=float(body.get("brightness", 0.0) or 0.0),
                contrast=float(body.get("contrast", 1.0) if body.get("contrast") is not None else 1.0),
                saturation=float(body.get("saturation", 1.0) if body.get("saturation") is not None else 1.0),
                sharpen=float(body.get("sharpen", 0.0) or 0.0),
                deband=bool(body.get("deband", False)),
                stabilize=bool(body.get("stabilize", False)),
                fade_sec=float(body.get("fadeSec", 0.0) or 0.0),
                normalize_audio=bool(body.get("normalizeAudio", False)),
                output_dir=out_dir,
                segments=body.get("segments"),
                on_progress=on_progress,
                proc_holder=proc_holder,
            )
            if not force_copy:
                self.indexer.adjust_ancestors(res["path"], res["sizeDeltaBytes"], 1 if res.get("saveMode") == "copy" else 0, 0)
                res["totalSpaceSavedBytes"] = self.config.add_space_saved(res["savedBytes"])
            return res

        if route == "/api/media/compress":
            res = self.media.compress_media(
                path=path_str,
                target_height=int(body.get("targetHeight", 0) or 0),
                crf=int(body.get("crf", 24) or 24),
                codec=str(body.get("codec", "h264")),
                audio_kbps=int(body.get("audioKbps", 128) if body.get("audioKbps") is not None else 128),
                target_mb=float(body.get("targetMb", 0.0) or 0.0),
                save_mode=save_mode,
                recycle_original=recycle,
                quality=int(body.get("quality", 82) or 82),
                on_progress=on_progress,
                proc_holder=proc_holder,
            )
            if not force_copy:
                self.indexer.adjust_ancestors(res["path"], res["sizeDeltaBytes"], 1 if res["saveMode"] == "copy" else 0, 0)
                res["totalSpaceSavedBytes"] = self.config.add_space_saved(res["savedBytes"])
            return res

        if route == "/api/media/extract-audio":
            res = self.media.extract_audio(
                path=path_str,
                fmt=str(body.get("format", "m4a")),
                bitrate_kbps=int(body.get("bitrateKbps", 192) or 192),
                normalize=bool(body.get("normalize", False)),
                start_ms=int(body.get("startMs", 0) or 0),
                end_ms=int(body.get("endMs", 0) or 0),
                on_progress=on_progress,
                proc_holder=proc_holder,
            )
            if not force_copy:
                self.indexer.adjust_ancestors(res["path"], res["newSizeBytes"], 1, 0)
            return res

        if route == "/api/media/gif":
            res = self.media.export_gif(
                path=path_str,
                start_ms=int(body.get("startMs", 0) or 0),
                end_ms=int(body.get("endMs", 0) or 0),
                fps=int(body.get("fps", 15) or 15),
                width=int(body.get("width", 640) or 640),
                crop=body.get("crop"),
                rotate=int(body.get("rotate", 0) or 0),
                flip_h=bool(body.get("flipH", False)),
                flip_v=bool(body.get("flipV", False)),
                speed=float(body.get("speed", 1.0) or 1.0),
                on_progress=on_progress,
                proc_holder=proc_holder,
            )
            if not force_copy:
                self.indexer.adjust_ancestors(res["path"], res["newSizeBytes"], 1, 1)
            return res

        res = self.media.upscale_media(
            path=path_str,
            preset=str(body.get("preset", "2x")),
            sharpen=float(body.get("sharpen", 0.9) if body.get("sharpen") is not None else 0.9),
            denoise=bool(body.get("denoise", False)),
            fps60=bool(body.get("fps60", False)),
            crf=int(body.get("crf", 19) or 19),
            save_mode=save_mode,
            recycle_original=recycle,
            mode=str(body.get("mode", "cas")),
            denoise_mode=str(body.get("denoiseMode", "off")),
            deband=bool(body.get("deband", False)),
            stabilize=bool(body.get("stabilize", False)),
            on_progress=on_progress,
            proc_holder=proc_holder,
        )
        if not force_copy:
            self.indexer.adjust_ancestors(res["path"], res["sizeDeltaBytes"], 1 if res["saveMode"] == "copy" else 0, 0)
        return res

    def run_or_relay_media_op(
        self,
        route: str,
        body: dict[str, Any],
        on_progress: Any = None,
        proc_holder: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        local_id = self.config.data["host_id"]
        host_id = str(body.get("hostId") or local_id)

        if route == "/api/media/merge":
            raw_paths = [str(p) for p in (body.get("paths") or []) if str(p).strip()]
            out_dir_raw = str(body.get("outDir", "") or "")
            out_name = str(body.get("outputName", "Merged_Video.mp4") or "Merged_Video.mp4")
            crf = int(body.get("crf", 20) or 20)
            if host_id == local_id:
                safe_paths = [self.config.resolve_safe_path(p) for p in raw_paths]
                safe_dir = self.config.resolve_safe_path(out_dir_raw) if out_dir_raw else ""
                res = self.media.merge_videos(safe_paths, safe_dir, out_name, crf, on_progress, proc_holder)
                self.indexer.adjust_ancestors(res["path"], res["newSizeBytes"], 1, 1)
                self.log(f"Merged {len(safe_paths)} videos -> {os.path.basename(res['path'])}")
                return res

        raw_path = str(body.get("path", ""))
        if host_id == local_id:
            safe = self.config.resolve_safe_path(raw_path)
            res = self.exec_local_media_op(route, safe, body, force_copy=False, on_progress=on_progress, proc_holder=proc_holder)
            if route != "/api/media/compress-estimate":
                self.log(f"{route.rsplit('/', 1)[-1].title()} {os.path.basename(res['path'])}")
            return res

        host = self.fleet.get(host_id)
        if not host:
            raise ValueError("Paired device not found")

        exec_target = str(body.get("execTarget") or "auto").strip().lower()
        host_os_l = str(host.get("os", "")).lower()
        is_mobile_peer = ("android" in host_os_l) or ("ios" in host_os_l)
        route_to_job_type = {
            "/api/video/edit": "edit",
            "/api/media/image-edit": "image_edit",
            "/api/media/compress": "compress",
            "/api/media/upscale": "upscale",
            "/api/media/extract-audio": "extract_audio",
            "/api/media/gif": "gif",
            "/api/media/merge": "merge",
        }

        if route == "/api/media/compress-estimate":
            try:
                req = urllib.request.Request(
                    f"http://{host['ip']}:{host['port']}{route}",
                    data=json.dumps(body).encode("utf-8"),
                    headers={"X-DeckVault-Token": host["token"], "Content-Type": "application/json"},
                    method="POST",
                )
                timeout_s = 35 if bool(body.get("sampleProbe", False)) else 10
                with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                err_txt = exc.read().decode("utf-8", errors="replace")
                if exc.code != 404 and "Unknown route" not in err_txt:
                    raise RuntimeError(err_txt or f"HTTP {exc.code}")
        elif exec_target in ("remote", "auto") and not is_mobile_peer and route in route_to_job_type:
            job_type = route_to_job_type[route]
            remote_body = dict(body)
            remote_body["hostId"] = host["hostId"]
            remote_body["execTarget"] = "local"
            try:
                enq_req = urllib.request.Request(
                    f"http://{host['ip']}:{host['port']}/api/jobs/enqueue",
                    data=json.dumps({"type": job_type, "payload": remote_body}).encode("utf-8"),
                    headers={"X-DeckVault-Token": host["token"], "Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(enq_req, timeout=30) as eresp:
                    enq_data = json.loads(eresp.read().decode("utf-8"))
                remote_job_id = str(((enq_data.get("job") or {}).get("id")) or "")
                if remote_job_id:
                    if proc_holder is not None:
                        proc_holder["remote_host"] = host
                        proc_holder["remote_job_id"] = remote_job_id
                    try:
                        while True:
                            if proc_holder is not None and proc_holder.get("cancel"):
                                try:
                                    creq = urllib.request.Request(
                                        f"http://{host['ip']}:{host['port']}/api/jobs/cancel",
                                        data=json.dumps({"id": remote_job_id}).encode("utf-8"),
                                        headers={"X-DeckVault-Token": host["token"], "Content-Type": "application/json"},
                                        method="POST",
                                    )
                                    urllib.request.urlopen(creq, timeout=4).close()
                                except Exception:
                                    pass
                                raise InterruptedError("Cancelled by user")
                            jreq = urllib.request.Request(
                                f"http://{host['ip']}:{host['port']}/api/jobs",
                                headers={"X-DeckVault-Token": host["token"]},
                                method="GET",
                            )
                            with urllib.request.urlopen(jreq, timeout=15) as jresp:
                                snap = json.loads(jresp.read().decode("utf-8"))
                            rj = next((x for x in (snap.get("jobs") or []) if x.get("id") == remote_job_id), None)
                            if rj:
                                st_s = str(rj.get("status", ""))
                                if st_s in ("queued", "running"):
                                    if on_progress is not None:
                                        on_progress({
                                            "progressPct": float(rj.get("progressPct", 2.0) or 2.0),
                                            "speed": str(rj.get("speed", "") or ""),
                                            "remainingSec": rj.get("remainingSec"),
                                        })
                                elif st_s == "done":
                                    out_p = str(rj.get("outputPath", "") or "")
                                    return {
                                        "ok": True,
                                        "path": out_p,
                                        "name": str(rj.get("outputName") or os.path.basename(out_p)),
                                        "newSizeBytes": int(rj.get("newSizeBytes", 0) or 0),
                                        "savedBytes": int(rj.get("savedBytes", 0) or 0),
                                    }
                                elif st_s == "cancelled":
                                    raise InterruptedError("Cancelled by user")
                                elif st_s == "error":
                                    raise RuntimeError(str(rj.get("error") or "Remote job failed"))
                            time.sleep(0.5)
                    finally:
                        if proc_holder is not None:
                            proc_holder["remote_host"] = None
                            proc_holder["remote_job_id"] = None
            except urllib.error.HTTPError as exc:
                err_txt = exc.read().decode("utf-8", errors="replace")
                if exc.code != 404 and "Unknown route" not in err_txt:
                    raise RuntimeError(err_txt or f"HTTP {exc.code}")

        if route == "/api/media/compress-estimate" and not bool(body.get("sampleProbe", False)):
            old_sz = int(body.get("sizeBytes") or 0)
            ow = int(body.get("width") or 1920)
            oh = int(body.get("height") or 1080)
            dur_ms = int(body.get("durationMs") or 10000)
            dur_s = max(0.5, dur_ms / 1000.0)
            th = int(body.get("targetHeight", 0) or 0)
            crf = int(body.get("crf", 24) or 24)
            codec = str(body.get("codec", "h264"))
            audio_kbps = int(body.get("audioKbps", 128) if body.get("audioKbps") is not None else 128)
            target_mb = float(body.get("targetMb", 0.0) or 0.0)
            use_hevc = (codec.lower() in ("h265", "hevc")) and self.media.has_encoder("libx265")
            scale = (th / oh) if (th > 0 and th < oh) else 1.0
            nw = max(2, int(round(ow * scale)) // 2 * 2)
            nh = max(2, int(round(oh * scale)) // 2 * 2)
            if target_mb > 0:
                est_bytes = max(32 * 1024, int(target_mb * 1024 * 1024))
                method = "target_size"
            else:
                pix_ratio = (nw * nh) / max(1, ow * oh)
                crf_factor = 2.0 ** ((23.0 - float(crf)) / 6.0)
                codec_factor = 0.66 if use_hevc else 1.0
                src_bps = int((old_sz * 8) / dur_s) if old_sz > 0 else 4_000_000
                base_v_bps = min(max(src_bps * 0.85, 400_000), max(3_500_000 * pix_ratio, src_bps * 0.92))
                est_v_bps = max(160_000, base_v_bps * (pix_ratio ** 0.82) * crf_factor * codec_factor)
                est_bytes = max(32 * 1024, int(((est_v_bps + max(0, audio_kbps) * 1000) / 8.0) * dur_s))
                method = "analytical"
            return {
                "mediaType": classify_media_type(raw_path),
                "oldSizeBytes": old_sz,
                "estimatedBytes": est_bytes,
                "oldWidth": ow,
                "oldHeight": oh,
                "newWidth": nw,
                "newHeight": nh,
                "durationMs": dur_ms,
                "method": method,
                "encoderUsed": "libx265" if use_hevc else "libx264",
            }

        stage_dir = DRAG_STAGING_DIR / uuid.uuid4().hex
        stage_dir.mkdir(parents=True, exist_ok=True)
        try:
            def _check_cancel() -> None:
                if proc_holder is not None and proc_holder.get("cancel"):
                    raise InterruptedError("Cancelled by user")

            def _dl_remote(rpath: str, base_pct: float = 2.0, weight_pct: float = 16.0) -> str:
                _check_cancel()
                base = rpath.rsplit("\\", 1)[-1].rsplit("/", 1)[-1] or f"media_{uuid.uuid4().hex[:6]}.mp4"
                dest = str(stage_dir / base)
                q = url_quote(rpath, safe="")
                sreq = urllib.request.Request(
                    f"http://{host['ip']}:{host['port']}/api/stream?path={q}",
                    headers={"X-DeckVault-Token": host["token"]},
                    method="GET",
                )
                with urllib.request.urlopen(sreq, timeout=600) as resp, open(dest, "wb") as out:
                    total_len = int(resp.headers.get("Content-Length") or 0)
                    done_len = 0
                    last_dl_emit = 0.0
                    while True:
                        _check_cancel()
                        chunk = resp.read(256 * 1024)
                        if not chunk:
                            break
                        out.write(chunk)
                        done_len += len(chunk)
                        if on_progress is not None and total_len > 0:
                            now = time.monotonic()
                            if (now - last_dl_emit) >= 0.25 or done_len >= total_len:
                                last_dl_emit = now
                                frac = min(1.0, done_len / total_len)
                                on_progress({
                                    "progressPct": round(base_pct + frac * weight_pct, 1),
                                    "speed": "Fetch",
                                    "remainingSec": None,
                                })
                return dest

            def _scaled_local_progress(info: dict[str, Any]) -> None:
                if on_progress is None:
                    return
                sub_pct = float(info.get("progressPct", 0.0) or 0.0)
                scaled = dict(info)
                scaled["progressPct"] = round(18.0 + (sub_pct * 0.70), 1)
                on_progress(scaled)

            if route == "/api/media/merge":
                raw_paths = [str(p) for p in (body.get("paths") or []) if str(p).strip()]
                local_paths = [
                    _dl_remote(rp, 2.0 + (idx * 16.0 / max(1, len(raw_paths))), 16.0 / max(1, len(raw_paths)))
                    for idx, rp in enumerate(raw_paths)
                ]
                first_rp = raw_paths[0]
                sep = "\\" if "\\" in first_rp else "/"
                remote_dir = first_rp.rsplit(sep, 1)[0] if sep in first_rp else ""
                res = self.media.merge_videos(
                    local_paths, str(stage_dir), str(body.get("outputName", "Merged_Video.mp4")),
                    int(body.get("crf", 20) or 20), _scaled_local_progress, proc_holder,
                )
            else:
                sep = "\\" if "\\" in raw_path else "/"
                remote_dir = raw_path.rsplit(sep, 1)[0] if sep in raw_path else ""
                local_src = _dl_remote(raw_path, 2.0, 16.0)
                _check_cancel()
                res = self.exec_local_media_op(
                    route, local_src, body,
                    force_copy=(route != "/api/media/compress-estimate"),
                    on_progress=_scaled_local_progress, proc_holder=proc_holder,
                )
                if route == "/api/media/compress-estimate":
                    return res

            _check_cancel()
            out_local = res["path"]
            out_name = os.path.basename(out_local)
            out_sz = os.path.getsize(out_local)
            if on_progress is not None:
                on_progress({"progressPct": 90.0, "speed": "Upload", "remainingSec": None})
            up_q = f"/api/file/upload?dir={url_quote(remote_dir, safe='')}&name={url_quote(out_name, safe='')}&conflict=rename"
            conn = http.client.HTTPConnection(host["ip"], int(host["port"]), timeout=600)
            try:
                conn.putrequest("POST", up_q)
                conn.putheader("X-DeckVault-Token", host["token"])
                conn.putheader("Content-Type", "application/octet-stream")
                conn.putheader("Content-Length", str(out_sz))
                conn.endheaders()
                sent = 0
                with open(out_local, "rb") as uf:
                    while True:
                        _check_cancel()
                        buf = uf.read(256 * 1024)
                        if not buf:
                            break
                        conn.send(buf)
                        sent += len(buf)
                        if on_progress is not None and out_sz > 0:
                            on_progress({"progressPct": round(90.0 + min(9.0, (sent / out_sz) * 9.0), 1), "speed": "Upload", "remainingSec": None})
                uresp = conn.getresponse()
                uresp.read()
                if uresp.status >= 400:
                    raise OSError(f"Remote upload failed: HTTP {uresp.status}")
            finally:
                try:
                    conn.close()
                except Exception:
                    pass

            want_overwrite = str(body.get("saveMode", "copy")) == "overwrite" and route != "/api/media/merge"
            if want_overwrite:
                dreq = urllib.request.Request(
                    f"http://{host['ip']}:{host['port']}/api/file/delete",
                    data=json.dumps({"paths": [raw_path], "recycle": bool(body.get("recycleOriginal", False))}).encode("utf-8"),
                    headers={"X-DeckVault-Token": host["token"], "Content-Type": "application/json"},
                    method="POST",
                )
                urllib.request.urlopen(dreq, timeout=30).close()

            res["path"] = f"{remote_dir}{sep}{out_name}" if remote_dir else out_name
            res["savedBytes"] = max(0, res["oldSizeBytes"] - res["newSizeBytes"]) if want_overwrite else 0
            res["relayedViaLocal"] = True
            return res
        finally:
            shutil.rmtree(stage_dir, ignore_errors=True)

    def record_client_activity(self, ip: str) -> None:
        with self._clients_lock:
            self.active_clients[ip] = time.time()

    def log(self, msg: str) -> None:
        stamp = time.strftime("%H:%M:%S")
        line = f"[{stamp}] {msg}"
        try:
            self.events.put_nowait(line)
        except queue.Full:
            try:
                self.events.get_nowait()
                self.events.put_nowait(line)
            except queue.Empty:
                pass
        print(line, flush=True)


def _parse_version_tuple(raw: str) -> tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", str(raw or ""))]
    return tuple(nums) if nums else (0,)


def _check_latest_pc_release(rt: CompanionRuntime, force: bool = False) -> dict[str, Any]:
    now = time.monotonic()
    with rt.update_lock:
        if not force and rt.update_cache is not None and (now - rt.update_cache[0]) < 120.0:
            return dict(rt.update_cache[1])

    url = f"https://api.github.com/repos/{GITHUB_REPO}/releases?per_page=25"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"DeckVault/{APP_VERSION}",
        },
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        releases = json.loads(resp.read().decode("utf-8"))

    cur_tuple = _parse_version_tuple(APP_VERSION)
    pc_rel = None
    pc_asset = None
    apk_rel = None
    apk_asset = None
    rel_items: list[dict[str, Any]] = []
    for rel in releases:
        if rel.get("draft"):
            continue
        assets = rel.get("assets") or []
        rel_pc = next((a for a in assets if a.get("name") == "DeckVault-app.zip"), None)
        rel_apk = next((a for a in assets if str(a.get("name", "")).lower().endswith(".apk")), None)
        if pc_asset is None and rel_pc is not None:
            pc_rel = rel
            pc_asset = rel_pc
        if apk_asset is None and rel_apk is not None:
            apk_rel = rel
            apk_asset = rel_apk

        r_tag = str(rel.get("tag_name") or "")
        r_ver = r_tag.lstrip("vV")
        rel_items.append({
            "tag": r_tag,
            "version": r_ver,
            "name": str(rel.get("name") or r_tag),
            "publishedAt": str(rel.get("published_at") or ""),
            "notes": str(rel.get("body") or ""),
            "isNewer": _parse_version_tuple(r_ver) > cur_tuple,
            "hasPcZip": rel_pc is not None,
            "pcAssetSize": int((rel_pc or {}).get("size", 0) or 0),
            "pcUrl": str((rel_pc or {}).get("browser_download_url", "")),
            "hasApk": rel_apk is not None,
            "apkUrl": str((rel_apk or {}).get("browser_download_url", "")),
            "htmlUrl": str(rel.get("html_url") or ""),
        })

    changelog_md = ""
    try:
        cl_req = urllib.request.Request(
            f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/CHANGELOG.md",
            headers={"User-Agent": f"DeckVault/{APP_VERSION}"},
        )
        with urllib.request.urlopen(cl_req, timeout=6) as cl_resp:
            changelog_md = cl_resp.read().decode("utf-8", errors="replace")[:64_000]
    except Exception:
        local_cl = Path(__file__).resolve().parent.parent / "CHANGELOG.md"
        if local_cl.is_file():
            changelog_md = local_cl.read_text(encoding="utf-8", errors="replace")[:64_000]

    latest_tag = str((pc_rel or {}).get("tag_name") or f"v{APP_VERSION}")
    latest_ver = latest_tag.lstrip("vV")
    update_available = _parse_version_tuple(latest_ver) > cur_tuple
    is_frozen = bool(getattr(sys, "frozen", False))
    install_dir = (
        os.path.dirname(os.path.abspath(sys.executable))
        if is_frozen
        else str(Path(__file__).resolve().parent.parent / "app")
    )
    info = {
        "ok": True,
        "currentVersion": APP_VERSION,
        "latestVersion": latest_ver,
        "latestTag": latest_tag,
        "updateAvailable": bool(update_available and pc_asset is not None),
        "downloadUrl": str((pc_asset or {}).get("browser_download_url", "")),
        "assetSize": int((pc_asset or {}).get("size", 0) or 0),
        "releaseNotes": str((pc_rel or {}).get("body", ""))[:2400],
        "releasePage": str((pc_rel or {}).get("html_url", f"https://github.com/{GITHUB_REPO}/releases")),
        "latestApkVersion": str((apk_rel or {}).get("tag_name", "")).lstrip("vV"),
        "latestApkUrl": str((apk_asset or {}).get("browser_download_url", "")),
        "releases": rel_items,
        "changelogMarkdown": changelog_md,
        "packagedExe": is_frozen,
        "installDir": install_dir,
        "repoUrl": f"https://github.com/{GITHUB_REPO}",
    }
    with rt.update_lock:
        rt.update_cache = (now, dict(info))
    return info


def _find_extracted_app_dir(extract_root: Path) -> Path | None:
    if (extract_root / "DeckVault.exe").is_file():
        return extract_root
    if (extract_root / "app" / "DeckVault.exe").is_file():
        return extract_root / "app"
    for p in extract_root.rglob("DeckVault.exe"):
        return p.parent
    return None


def _start_pc_self_update(rt: CompanionRuntime, target_tag: str = "") -> dict[str, Any]:
    with rt.update_lock:
        cur_state = rt.update_status.get("state", "idle")
        if cur_state in ("downloading", "extracting", "restarting"):
            return {"ok": True, "alreadyRunning": True, "status": dict(rt.update_status)}
        rt.update_status = {
            "state": "downloading",
            "progressPct": 1.0,
            "message": f"Checking GitHub release {target_tag}..." if target_tag else "Checking GitHub release...",
            "targetVersion": target_tag.lstrip("vV") if target_tag else "",
            "error": "",
        }

    def _worker() -> None:
        import tempfile
        work_dir = Path(tempfile.gettempdir()) / f"deckvault_selfupdate_{os.getpid()}_{int(time.time())}"
        try:
            info = _check_latest_pc_release(rt, force=True)
            dl_url = ""
            target_ver = ""
            expected_bytes = 1
            if target_tag:
                want_ver = target_tag.lstrip("vV")
                match = next(
                    (r for r in (info.get("releases") or [])
                     if r.get("hasPcZip") and (r.get("tag") == target_tag or r.get("version") == want_ver)),
                    None,
                )
                if not match or not match.get("pcUrl"):
                    raise RuntimeError(f"Release {target_tag} does not have a DeckVault-app.zip asset on GitHub.")
                dl_url = str(match.get("pcUrl") or "")
                target_ver = str(match.get("version") or want_ver)
                expected_bytes = max(1, int(match.get("pcAssetSize") or 0))
            else:
                dl_url = info.get("downloadUrl", "")
                if not dl_url:
                    raise RuntimeError("No DeckVault-app.zip release asset found on GitHub.")
                target_ver = str(info.get("latestVersion") or "")
                expected_bytes = max(1, int(info.get("assetSize") or 0))

            work_dir.mkdir(parents=True, exist_ok=True)
            zip_path = work_dir / "DeckVault-app.zip"
            extract_dir = work_dir / "extracted"

            with rt.update_lock:
                rt.update_status.update({
                    "state": "downloading",
                    "progressPct": 3.0,
                    "targetVersion": target_ver,
                    "message": f"Downloading v{target_ver}...",
                })

            req = urllib.request.Request(dl_url, headers={"User-Agent": f"DeckVault/{APP_VERSION}"})
            downloaded = 0
            with urllib.request.urlopen(req, timeout=180) as resp, open(zip_path, "wb") as out_f:
                hdr_len = int(resp.headers.get("Content-Length") or expected_bytes or 0)
                total = max(1, hdr_len)
                while True:
                    chunk = resp.read(128 * 1024)
                    if not chunk:
                        break
                    out_f.write(chunk)
                    downloaded += len(chunk)
                    frac = min(1.0, downloaded / total)
                    pct = 3.0 + frac * 72.0
                    mb_done = downloaded / (1024 * 1024)
                    mb_tot = total / (1024 * 1024)
                    with rt.update_lock:
                        rt.update_status.update({
                            "progressPct": round(pct, 1),
                            "message": f"Downloading v{target_ver} ({mb_done:.1f} / {mb_tot:.1f} MB)...",
                        })

            with rt.update_lock:
                rt.update_status.update({
                    "state": "extracting",
                    "progressPct": 78.0,
                    "message": "Extracting update package...",
                })

            extract_dir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_dir)

            src_app_dir = _find_extracted_app_dir(extract_dir)
            if src_app_dir is None or not (src_app_dir / "DeckVault.exe").is_file():
                raise RuntimeError("Downloaded archive did not contain DeckVault.exe")

            is_frozen = bool(getattr(sys, "frozen", False))
            if is_frozen:
                target_app_dir = Path(sys.executable).resolve().parent
                relaunch_cmd = f'start "" "{target_app_dir / "DeckVault.exe"}" --app'
            else:
                repo_root = Path(__file__).resolve().parent.parent
                target_app_dir = repo_root / "app"
                comp_dir = Path(__file__).resolve().parent
                internal_dir = src_app_dir / "_internal"
                for py_name in ("deckvault_server.py", "desktop_ui.py"):
                    cand = internal_dir / py_name
                    if cand.is_file():
                        shutil.copy2(cand, comp_dir / py_name)
                if (target_app_dir / "DeckVault.exe").is_file():
                    relaunch_cmd = f'start "" "{target_app_dir / "DeckVault.exe"}" --app'
                else:
                    relaunch_cmd = f'start "" "{sys.executable}" "{Path(__file__).resolve()}" --app'

            target_app_dir.mkdir(parents=True, exist_ok=True)
            bat_path = work_dir / "apply_update.bat"
            bat_text = (
                "@echo off\r\n"
                "timeout /t 2 /nobreak >nul\r\n"
                "taskkill /F /IM DeckVault.exe /T >nul 2>&1\r\n"
                "timeout /t 1 /nobreak >nul\r\n"
                f'robocopy "{src_app_dir}" "{target_app_dir}" /E /R:6 /W:1 /NFL /NDL /NJH /NJS /NC /NS >nul\r\n'
                "if %ERRORLEVEL% GEQ 8 exit /b 1\r\n"
                f"{relaunch_cmd}\r\n"
                "timeout /t 2 /nobreak >nul\r\n"
                f'rmdir /S /Q "{work_dir}" >nul 2>&1\r\n'
            )
            bat_path.write_text(bat_text, encoding="utf-8")

            with rt.update_lock:
                rt.update_status = {
                    "state": "restarting",
                    "progressPct": 100.0,
                    "targetVersion": target_ver,
                    "message": f"Installing v{target_ver} & restarting DeckVault...",
                    "error": "",
                }
            rt.log(f"Self-updating DeckVault to v{target_ver} in {target_app_dir}...")
            time.sleep(0.95)

            det_flags = (
                getattr(subprocess, "CREATE_NO_WINDOW", 0)
                | getattr(subprocess, "DETACHED_PROCESS", 0)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            )
            subprocess.Popen(["cmd.exe", "/c", str(bat_path)], creationflags=det_flags, close_fds=True)
            time.sleep(0.25)
            _kill_all_deckvault_processes(os.getpid())
            os._exit(0)
        except Exception as exc:
            rt.log(f"PC self-update error: {exc}")
            with rt.update_lock:
                rt.update_status = {
                    "state": "error",
                    "progressPct": 0.0,
                    "targetVersion": "",
                    "message": f"Update failed: {exc}",
                    "error": str(exc),
                }
            shutil.rmtree(work_dir, ignore_errors=True)

    threading.Thread(target=_worker, daemon=True, name="DeckVaultSelfUpdate").start()
    return {"ok": True, "started": True}


def make_handler(rt: CompanionRuntime):
    """Create the HTTP/1.1 request handler bound to CompanionRuntime."""

    class DeckVaultHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args: Any) -> None:
            # Suppress noisy per-thumbnail stderr logs
            return

        def _send_json(self, status: int, payload: Any) -> None:
            raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_file(self, file_path: Path | str, content_type: str | None = None, cache_seconds: int = 0) -> None:
            path_str = str(file_path)
            if not os.path.isfile(path_str):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found"})
                return

            file_size = os.path.getsize(path_str)
            if not content_type:
                ext_lower = os.path.splitext(path_str)[1].lower()
                content_type = _MEDIA_MIME_MAP.get(ext_lower)
                if not content_type:
                    guessed, _ = mimetypes.guess_type(path_str)
                    content_type = guessed or "application/octet-stream"

            range_header = self.headers.get("Range")
            start = 0
            end = file_size - 1
            status = HTTPStatus.OK

            if range_header and range_header.startswith("bytes=") and file_size > 0:
                spec = range_header[6:].split(",")[0].strip()
                parts = spec.split("-", 1)
                try:
                    if parts[0]:
                        start = int(parts[0])
                        if parts[1]:
                            end = int(parts[1])
                        elif content_type.startswith(("video/", "audio/")) and file_size > 8 * 1024 * 1024:
                            # Cap open-ended media range requests to 4 MB so WebView2 streams on demand
                            # instead of buffering an entire multi-hundred-MB file over localhost at once.
                            end = min(file_size - 1, start + 4 * 1024 * 1024 - 1)
                        else:
                            end = file_size - 1
                    elif parts[1]:
                        suffix = int(parts[1])
                        start = max(0, file_size - suffix)
                        end = file_size - 1
                    start = max(0, min(start, file_size - 1))
                    end = max(start, min(end, file_size - 1))
                    status = HTTPStatus.PARTIAL_CONTENT
                except ValueError:
                    start = 0
                    end = file_size - 1

            length = max(0, (end - start + 1) if file_size > 0 else 0)
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(length))
            if status == HTTPStatus.PARTIAL_CONTENT:
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            if cache_seconds > 0:
                self.send_header("Cache-Control", f"public, max-age={cache_seconds}")
            self.end_headers()

            if self.command == "HEAD" or length == 0:
                return

            chunk_size = 512 * 1024
            try:
                with open(path_str, "rb") as f:
                    f.seek(start)
                    remaining = length
                    while remaining > 0:
                        data = f.read(min(chunk_size, remaining))
                        if not data:
                            break
                        self.wfile.write(data)
                        remaining -= len(data)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                return

        def _read_json_body(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 2_000_000:
                return {}
            raw = self.rfile.read(length)
            return json.loads(raw.decode("utf-8"))

        def _check_auth(self, qs: dict[str, list[str]]) -> bool:
            token = self.headers.get("X-DeckVault-Token")
            if not token:
                token = (qs.get("token") or [None])[0]
            if token == rt.desktop_token or rt.config.is_valid_token(token):
                rt.record_client_activity(self.client_address[0])
                return True
            self._send_json(HTTPStatus.UNAUTHORIZED, {"error": "Unauthorized"})
            return False

        def _is_loopback(self) -> bool:
            return self.client_address[0] in ("127.0.0.1", "::1", "::ffff:127.0.0.1")

        def do_HEAD(self) -> None:
            self.do_GET()

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            route = parsed.path

            if route in ("/", "/index.html", "/web", "/desktop"):
                raw = DESKTOP_APP_HTML.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(raw)
                return

            if route.startswith("/lumen/"):
                rel = route[len("/lumen/"):].lstrip("/").replace("\\", "/")
                if ".." in rel.split("/") or not rel:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid asset path"})
                    return
                lumen_roots = []
                if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
                    lumen_roots.append(Path(sys._MEIPASS) / "assets" / "lumen")
                lumen_roots.append(Path(__file__).resolve().parent / "assets" / "lumen")
                asset_path = None
                for base in lumen_roots:
                    cand = (base / rel).resolve()
                    try:
                        cand.relative_to(base.resolve())
                    except ValueError:
                        continue
                    if cand.is_file():
                        asset_path = cand
                        break
                if asset_path is None:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Asset not found"})
                    return
                ext = asset_path.suffix.lower()
                ctype = {
                    ".woff2": "font/woff2",
                    ".svg": "image/svg+xml",
                    ".css": "text/css; charset=utf-8",
                    ".js": "application/javascript; charset=utf-8",
                    ".txt": "text/plain; charset=utf-8",
                }.get(ext, "application/octet-stream")
                raw = asset_path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "public, max-age=86400")
                self.end_headers()
                self.wfile.write(raw)
                return

            if route == "/player":
                raw = POPOUT_PLAYER_HTML.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(raw)
                return

            if route == "/api/desktop/bootstrap":
                if not self._is_loopback():
                    self._send_json(HTTPStatus.FORBIDDEN, {"error": "Desktop bootstrap restricted to localhost"})
                    return
                self._send_json(HTTPStatus.OK, {
                    "token": rt.desktop_token,
                    "localHostId": rt.config.data["host_id"],
                    "deviceName": rt.config.data["device_name"],
                    "pin": rt.config.data["pin"],
                    "ips": get_local_ipv4_addresses(),
                    "fleetHosts": rt.fleet.public_list(),
                    "favorites": rt.favorites.list_all(),
                    "gdrive": detect_gdrive_environment(rt.config.data),
                    "cloudProviders": detect_cloud_storage_providers(rt.config.data),
                    "jobs": rt.jobs.snapshot(),
                })
                return

            if route == "/DeckVault.apk":
                apk_path = Path(r"C:\DeckVault\android\app\build\outputs\apk\release\app-release.apk")
                if not apk_path.is_file():
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "APK not built yet"})
                    return
                self._send_file(apk_path, "application/vnd.android.package-archive", cache_seconds=0)
                return

            if route == "/api/ping":
                self._send_json(HTTPStatus.OK, {
                    "service": "DeckVault",
                    "version": APP_VERSION,
                    "videoEditOrder": "transform_first",
                    "desktop": _get_current_desktop_name(),
                    "hostId": rt.config.data["host_id"],
                    "deviceName": rt.config.data["device_name"],
                    "os": "Windows",
                    "ffmpeg": bool(rt.media.ffmpeg),
                    "spaceSavedBytes": int(rt.config.data.get("space_saved_bytes", 0)),
                    "indexer": rt.indexer.status(),
                })
                return

            if not self._check_auth(qs):
                return

            try:
                if route == "/api/roots":
                    self._handle_roots()
                elif route == "/api/tree":
                    self._handle_tree(qs)
                elif route == "/api/list":
                    self._handle_list(qs)
                elif route == "/api/search":
                    self._handle_search(qs)
                elif route == "/api/video/thumbnail":
                    raw_path = (qs.get("path") or [""])[0]
                    width = int((qs.get("w") or ["480"])[0])
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    thumb = rt.media.get_or_build_thumbnail(safe, width)
                    self._send_file(thumb, "image/jpeg", cache_seconds=86400)
                elif route == "/api/video/storyboard":
                    raw_path = (qs.get("path") or [""])[0]
                    cols = int((qs.get("cols") or ["4"])[0])
                    rows = int((qs.get("rows") or ["4"])[0])
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    sb_path, _info = rt.media.get_or_build_storyboard(safe, cols, rows)
                    self._send_file(sb_path, "image/jpeg", cache_seconds=86400)
                elif route == "/api/video/storyboard-info":
                    raw_path = (qs.get("path") or [""])[0]
                    cols = int((qs.get("cols") or ["4"])[0])
                    rows = int((qs.get("rows") or ["4"])[0])
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    _sb_path, info = rt.media.get_or_build_storyboard(safe, cols, rows)
                    self._send_json(HTTPStatus.OK, info)
                elif route == "/api/video/frame":
                    raw_path = (qs.get("path") or [""])[0]
                    ms = int((qs.get("ms") or ["0"])[0])
                    width = int((qs.get("w") or ["640"])[0])
                    fast_scrub = (qs.get("fast") or ["0"])[0] == "1"
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    if fast_scrub:
                        raw_jpg = rt.media.extract_scrub_frame_bytes(safe, ms, width)
                        self.send_response(HTTPStatus.OK)
                        self.send_header("Content-Type", "image/jpeg")
                        self.send_header("Content-Length", str(len(raw_jpg)))
                        self.send_header("Cache-Control", "public, max-age=300")
                        self.end_headers()
                        if self.command != "HEAD":
                            self.wfile.write(raw_jpg)
                    else:
                        frame = rt.media.extract_frame(safe, ms, width)
                        self._send_file(frame, "image/jpeg", cache_seconds=3600)
                elif route == "/api/image":
                    raw_path = (qs.get("path") or [""])[0]
                    width = int((qs.get("w") or ["0"])[0])
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    if width > 0 and rt.media.ffmpeg:
                        try:
                            thumb = rt.media.get_or_build_thumbnail(safe, width)
                            self._send_file(thumb, "image/jpeg", cache_seconds=86400)
                        except Exception:
                            self._send_file(safe, cache_seconds=3600)
                    else:
                        self._send_file(safe, cache_seconds=3600)
                elif route == "/api/largest":
                    self._handle_largest(qs)
                elif route == "/api/gallery":
                    self._handle_gallery(qs)
                elif route == "/api/search/global":
                    self._handle_global_search(qs)
                elif route == "/api/scan/media-folders":
                    self._handle_scan_media_folders(qs)
                elif route == "/api/scan/duplicates":
                    self._handle_scan_duplicates(qs)
                elif route == "/api/fleet/discover":
                    devices = discover_all_lan_hosts(
                        rt.config.data["host_id"],
                        int(rt.config.data["http_port"]),
                        int(rt.config.data["udp_port"]),
                    )
                    self._send_json(HTTPStatus.OK, {"devices": devices})
                elif route == "/api/fleet/sync":
                    self._send_json(HTTPStatus.OK, {"fleetHosts": rt.fleet.sync_list()})
                elif route == "/api/fleet/proxy":
                    self._handle_fleet_proxy(qs, method="GET")
                elif route == "/api/favorites":
                    self._send_json(HTTPStatus.OK, {"favorites": rt.favorites.list_all()})
                elif route == "/api/gdrive/status":
                    self._send_json(HTTPStatus.OK, detect_gdrive_environment(rt.config.data))
                elif route == "/api/gdrive/rclone/folders":
                    self._handle_rclone_list_folders(qs)
                elif route == "/api/cloud/list":
                    self._send_json(HTTPStatus.OK, {"cloudProviders": detect_cloud_storage_providers(rt.config.data)})
                elif route == "/api/jobs":
                    self._send_json(HTTPStatus.OK, rt.jobs.snapshot())
                elif route == "/api/desktop/update/check":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    force = (qs.get("force") or ["0"])[0] == "1"
                    self._send_json(HTTPStatus.OK, _check_latest_pc_release(rt, force=force))
                elif route == "/api/desktop/update/status":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    with rt.update_lock:
                        self._send_json(HTTPStatus.OK, dict(rt.update_status))
                elif route == "/api/video/probe":
                    raw_path = (qs.get("path") or [""])[0]
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    if not os.path.isfile(safe):
                        raise FileNotFoundError(safe)
                    st_res = os.stat(safe)
                    meta = rt.media.probe_video(safe, st_res, priority=True)
                    self._send_json(HTTPStatus.OK, {"path": safe, "sizeBytes": st_res.st_size, "meta": meta})
                elif route == "/api/player/context":
                    raw_path = (qs.get("path") or [""])[0]
                    host_id = (qs.get("hostId") or [rt.config.data["host_id"]])[0] or rt.config.data["host_id"]
                    if host_id == rt.config.data["host_id"]:
                        safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                        if not os.path.isfile(safe):
                            raise FileNotFoundError(safe)
                        st_res = os.stat(safe)
                        ext = os.path.splitext(safe)[1].lstrip(".").lower()
                        meta = rt.media.probe_video(safe, st_res, priority=True)
                        f_obj = {
                            "name": os.path.basename(safe),
                            "path": safe,
                            "sizeBytes": st_res.st_size,
                            "modifiedMs": int(st_res.st_mtime * 1000),
                            "extension": ext,
                            "mediaType": "video",
                            "meta": meta,
                        }
                        parent_dir = os.path.dirname(safe)
                        siblings: list[dict[str, str]] = []
                        try:
                            with os.scandir(parent_dir) as it:
                                for entry in it:
                                    if entry.is_file() and classify_media_type(entry.name) == "video":
                                        siblings.append({"name": entry.name, "path": entry.path})
                        except OSError:
                            pass
                        siblings.sort(key=lambda x: x["name"].lower())
                        norm_safe = os.path.normcase(os.path.abspath(safe))
                        idx = next((i for i, x in enumerate(siblings) if os.path.normcase(os.path.abspath(x["path"])) == norm_safe), -1)
                        self._send_json(HTTPStatus.OK, {"file": f_obj, "siblings": siblings, "index": idx})
                    else:
                        host = rt.fleet.get(host_id)
                        if not host:
                            raise ValueError("Paired device not found")
                        sep = "\\" if "\\" in raw_path else "/"
                        parent_dir = raw_path.rsplit(sep, 1)[0] if sep in raw_path else ""
                        f_obj: dict[str, Any] = {
                            "name": raw_path.rsplit(sep, 1)[-1],
                            "path": raw_path,
                            "extension": os.path.splitext(raw_path)[1].lstrip(".").lower(),
                            "mediaType": "video",
                            "meta": {},
                        }
                        siblings = []
                        idx = -1
                        try:
                            lreq = urllib.request.Request(
                                f"http://{host['ip']}:{host['port']}/api/list?path={url_quote(parent_dir, safe='')}&sort=name&order=asc&filter=video",
                                headers={"X-DeckVault-Token": host["token"]},
                                method="GET",
                            )
                            with urllib.request.urlopen(lreq, timeout=8) as lresp:
                                ldata = json.loads(lresp.read().decode("utf-8"))
                            v_files = [x for x in (ldata.get("files") or []) if x.get("mediaType") == "video"]
                            siblings = [{"name": x.get("name", ""), "path": x.get("path", "")} for x in v_files]
                            idx = next((i for i, x in enumerate(v_files) if x.get("path") == raw_path), -1)
                            if idx >= 0:
                                f_obj = v_files[idx]
                        except Exception:
                            pass
                        cur_dur = int(((f_obj.get("meta") or {}).get("durationMs")) or 0)
                        if cur_dur <= 0:
                            try:
                                preq = urllib.request.Request(
                                    f"http://{host['ip']}:{host['port']}/api/video/probe?path={url_quote(raw_path, safe='')}",
                                    headers={"X-DeckVault-Token": host["token"]},
                                    method="GET",
                                )
                                with urllib.request.urlopen(preq, timeout=10) as presp:
                                    pdata = json.loads(presp.read().decode("utf-8"))
                                if (pdata.get("meta") or {}).get("durationMs", 0) > 0:
                                    f_obj["meta"] = pdata["meta"]
                                    cur_dur = int(pdata["meta"]["durationMs"])
                            except Exception:
                                pass
                        if cur_dur <= 0 and rt.media.ffprobe:
                            remote_stream = f"http://{host['ip']}:{host['port']}/api/stream?path={url_quote(raw_path, safe='')}&token={url_quote(host['token'], safe='')}"
                            rmeta = rt.media.probe_remote_url(remote_stream, int(f_obj.get("sizeBytes") or 0))
                            if rmeta.get("durationMs", 0) > 0:
                                f_obj["meta"] = {**(f_obj.get("meta") or {}), **rmeta}
                        self._send_json(HTTPStatus.OK, {"file": f_obj, "siblings": siblings, "index": idx})
                elif route == "/api/system/file-assoc/status":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    self._send_json(HTTPStatus.OK, _check_windows_video_associations())
                elif route == "/api/stream/playable":
                    raw_path = (qs.get("path") or [""])[0]
                    start_s = float((qs.get("start") or ["0"])[0] or "0")
                    force_tc = (qs.get("forceTranscode") or ["0"])[0] == "1"
                    loop_stream = (qs.get("loop") or ["0"])[0] == "1"
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    self._stream_transcoded_playable(safe, start_s, force_transcode=force_tc, loop_stream=loop_stream)
                elif route == "/api/stream/ios-mp4":
                    raw_path = (qs.get("path") or [""])[0]
                    safe = rt.config.resolve_safe_path(raw_path)
                    self._handle_ios_mp4(safe)
                elif route.startswith("/api/stream/hls/"):
                    self._handle_hls_stream(route, qs)
                elif route == "/api/stream" or route.startswith("/api/stream/"):
                    raw_path = (qs.get("path") or [""])[0]
                    safe = rt.config.resolve_safe_path(raw_path, allow_unc=self._is_loopback())
                    self._send_file(safe)
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown route"})
            except PermissionError as exc:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
            except FileNotFoundError as exc:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
            except Exception as exc:
                rt.log(f"GET {route} error: {exc}")
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            route = parsed.path

            if route == "/api/pair":
                body = self._read_json_body()
                pin = str(body.get("pin", ""))
                client_name = str(body.get("clientName", "Samsung Device"))
                token = rt.config.verify_pin_and_issue_token(pin, client_name)
                if not token:
                    rt.log(f"Failed pairing attempt from {self.client_address[0]} ({client_name})")
                    self._send_json(HTTPStatus.UNAUTHORIZED, {"error": "Invalid PIN"})
                    return
                rt.record_client_activity(self.client_address[0])
                rt.log(f"Paired '{client_name}' at {self.client_address[0]}")
                self._send_json(HTTPStatus.OK, {
                    "token": token,
                    "hostId": rt.config.data["host_id"],
                    "deviceName": rt.config.data["device_name"],
                    "os": "Windows",
                    "ffmpeg": bool(rt.media.ffmpeg),
                    "spaceSavedBytes": int(rt.config.data.get("space_saved_bytes", 0)),
                })
                return

            if route == "/api/desktop/focus":
                self._read_json_body()
                if not self._is_loopback():
                    self._send_json(HTTPStatus.FORBIDDEN, {"error": "Localhost only"})
                    return
                focused = _focus_existing_desktop_window()
                if not focused:
                    last_spawn = float(getattr(self.server, "_last_window_spawn_ts", 0.0))
                    if time.time() - last_spawn < 2.5:
                        for _ in range(6):
                            time.sleep(0.25)
                            if _focus_existing_desktop_window():
                                focused = True
                                break
                if not focused:
                    _kill_zombie_window_processes(os.getpid())
                    exe_dir_cmd = [sys.executable, "--window"] if getattr(sys, "frozen", False) else [sys.executable, __file__, "--window"]
                    setattr(self.server, "_last_window_spawn_ts", time.time())
                    subprocess.Popen(exe_dir_cmd, creationflags=SUBPROCESS_FLAGS)
                self._send_json(HTTPStatus.OK, {"focused": focused, "launched": not focused})
                return

            if route == "/api/desktop/quit":
                self._read_json_body()
                if not self._is_loopback():
                    self._send_json(HTTPStatus.FORBIDDEN, {"error": "Localhost only"})
                    return
                self._send_json(HTTPStatus.OK, {"quitting": True})
                def _bye():
                    time.sleep(0.15)
                    _kill_zombie_window_processes(0)
                    os._exit(0)
                t = threading.Thread(target=_bye, daemon=True)
                t.start()
                return

            if not self._check_auth(qs):
                return

            try:
                if route == "/api/file/upload":
                    self._handle_upload(qs)
                    return
                if route == "/api/offload/stage":
                    self._handle_offload_stage(qs)
                    return
                if route == "/api/fleet/proxy":
                    self._handle_fleet_proxy(qs, method="POST")
                    return

                body = self._read_json_body()
                if route == "/api/fleet/pair":
                    ip = str(body.get("ip", "")).strip()
                    port = int(body.get("port", DEFAULT_HTTP_PORT))
                    pin = str(body.get("pin", "")).strip()
                    label = str(body.get("label", "")).strip()
                    if not ip or not pin:
                        raise ValueError("IP and PIN are required")
                    req = urllib.request.Request(
                        f"http://{ip}:{port}/api/pair",
                        data=json.dumps({"pin": pin, "clientName": f"{rt.config.data['device_name']} (Desktop)"}).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        pair_data = json.loads(resp.read().decode("utf-8"))
                    host_entry = {
                        "hostId": pair_data["hostId"],
                        "name": pair_data.get("deviceName", ip),
                        "label": label or pair_data.get("deviceName", ip),
                        "ip": ip,
                        "port": port,
                        "token": pair_data["token"],
                        "os": pair_data.get("os", "Device"),
                    }
                    rt.fleet.upsert(host_entry)
                    self._send_json(HTTPStatus.OK, {
                        "host": {k: v for k, v in host_entry.items() if k != "token"},
                        "fleetHosts": rt.fleet.public_list(),
                    })
                    return
                if route == "/api/fleet/remove":
                    hid = str(body.get("hostId", ""))
                    rt.fleet.remove(hid)
                    self._send_json(HTTPStatus.OK, {"fleetHosts": rt.fleet.public_list()})
                    return
                if route == "/api/fleet/relay":
                    self._handle_fleet_relay(body)
                    return

                if route == "/api/rescan":
                    raw_path = body.get("path")
                    target = rt.config.resolve_safe_path(raw_path) if raw_path else None
                    rt.indexer.start_background_scan(target)
                    self._send_json(HTTPStatus.OK, {"started": True, "indexer": rt.indexer.status()})
                elif route == "/api/folder/create":
                    safe_parent = rt.config.resolve_safe_path(str(body.get("parentDir", "")))
                    if not os.path.isdir(safe_parent):
                        raise NotADirectoryError(safe_parent)
                    folder_name = os.path.basename(str(body.get("name", "")).strip())
                    if not folder_name or folder_name in (".", ".."):
                        raise ValueError("Invalid folder name")
                    new_dir = os.path.join(safe_parent, folder_name)
                    rt.config.resolve_safe_path(new_dir)
                    os.makedirs(new_dir, exist_ok=True)
                    rt.log(f"Created folder: {new_dir}")
                    self._send_json(HTTPStatus.OK, {"ok": True, "path": new_dir, "name": folder_name})
                elif route == "/api/file/transfer":
                    self._handle_local_transfer(body)
                elif route == "/api/organize/preview":
                    self._handle_organize_preview(body)
                elif route == "/api/organize/apply":
                    self._handle_organize_apply(body)
                elif route == "/api/file/pull":
                    self._handle_remote_pull(body)
                elif route == "/api/video/trim":
                    safe = rt.config.resolve_safe_path(str(body.get("path", "")))
                    start_ms = int(body.get("startMs", 0))
                    end_ms = int(body.get("endMs", 0))
                    mode = str(body.get("mode", "lossless"))
                    crf = int(body.get("crf", 23))
                    recycle = bool(body.get("recycleOriginal", False))
                    rt.log(f"Trimming ({mode}) {os.path.basename(safe)} [{start_ms}ms..{end_ms}ms]")
                    result = rt.media.trim_and_replace(safe, start_ms, end_ms, mode, crf, recycle)
                    rt.indexer.adjust_ancestors(safe, result["sizeDeltaBytes"], 0, 0)
                    total_saved = rt.config.add_space_saved(result["savedBytes"])
                    result["totalSpaceSavedBytes"] = total_saved
                    rt.log(
                        f"Saved over {os.path.basename(safe)}: "
                        f"reclaimed {result['savedBytes'] / (1024*1024):.1f} MB"
                    )
                    self._send_json(HTTPStatus.OK, result)
                elif route == "/api/video/edit":
                    result = rt.run_or_relay_media_op("/api/video/edit", body)
                    self._send_json(HTTPStatus.OK, result)
                elif route == "/api/video/snapshot":
                    safe = rt.config.resolve_safe_path(str(body.get("path", "")))
                    ms = int(body.get("ms", 0))
                    snap_path = rt.media.save_snapshot(safe, ms)
                    self._send_json(HTTPStatus.OK, {"ok": True, "path": snap_path, "name": os.path.basename(snap_path)})
                elif route == "/api/system/reveal":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    safe = rt.config.resolve_safe_path(str(body.get("path", "")))
                    subprocess.Popen(["explorer", f"/select,{safe}"], creationflags=SUBPROCESS_FLAGS)
                    self._send_json(HTTPStatus.OK, {"ok": True})
                elif route == "/api/system/open":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    raw_url = str(body.get("url", "") or "").strip()
                    if raw_url:
                        if not (raw_url.startswith("http://127.0.0.1:") or raw_url.startswith("http://localhost:")):
                            raise ValueError("Only local DeckVault stream URLs are allowed")
                        target_arg = raw_url
                    else:
                        target_arg = rt.config.resolve_safe_path(str(body.get("path", "")))
                    vlc_candidates = [
                        r"C:\Program Files\VideoLAN\VLC\vlc.exe",
                        r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
                    ]
                    vlc = next((c for c in vlc_candidates if os.path.isfile(c)), None)
                    if vlc:
                        subprocess.Popen([vlc, target_arg], creationflags=SUBPROCESS_FLAGS)
                        self._send_json(HTTPStatus.OK, {"ok": True, "player": "VLC"})
                    elif raw_url:
                        raise FileNotFoundError("VLC not found in Program Files")
                    else:
                        os.startfile(target_arg)
                        self._send_json(HTTPStatus.OK, {"ok": True, "player": "System Default"})
                elif route == "/api/system/popout-player":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    raw_p = str(body.get("path", "") or "").strip()
                    hid = str(body.get("hostId", "") or "").strip()
                    if raw_p and (not hid or hid == rt.config.data["host_id"]):
                        raw_p = rt.config.resolve_safe_path(raw_p)
                    cmd = [sys.executable, "--player", raw_p] if getattr(sys, "frozen", False) else [sys.executable, __file__, "--player", raw_p]
                    if hid and hid != rt.config.data["host_id"]:
                        cmd.extend(["--host-id", hid])
                    subprocess.Popen(cmd, creationflags=SUBPROCESS_FLAGS)
                    self._send_json(HTTPStatus.OK, {"ok": True})
                elif route == "/api/system/file-assoc/register":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    res = _register_windows_video_associations(open_settings=bool(body.get("openSettings", False)))
                    self._send_json(HTTPStatus.OK, res)
                elif route == "/api/favorites/toggle":
                    added, favs = rt.favorites.toggle(body)
                    self._send_json(HTTPStatus.OK, {"added": added, "favorites": favs})
                elif route == "/api/gdrive/configure":
                    if "savedDir" in body:
                        rt.config.data["gdrive_backup_dir"] = str(body.get("savedDir", "")).strip()
                    if "savedRemote" in body:
                        rt.config.data["gdrive_rclone_remote"] = str(body.get("savedRemote", "")).strip()
                    if "preferRclone" in body:
                        rt.config.data["gdrive_prefer_rclone"] = bool(body.get("preferRclone"))
                    rt.config.save()
                    self._send_json(HTTPStatus.OK, detect_gdrive_environment(rt.config.data))
                elif route == "/api/gdrive/rclone/mkdir":
                    self._handle_rclone_mkdir(body)
                elif route == "/api/gdrive/rclone/setup":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    self._handle_rclone_setup(body)
                elif route == "/api/gdrive/backup":
                    self._handle_gdrive_backup(body)
                elif route == "/api/desktop/pin/new":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    new_pin = rt.config.rotate_pin()
                    rt.log(f"Generated new PIN: {new_pin}")
                    self._send_json(HTTPStatus.OK, {"pin": new_pin})
                elif route == "/api/desktop/firewall":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    ok_fw, msg_fw = add_windows_firewall_rule(int(rt.config.data["http_port"]), int(rt.config.data["udp_port"]))
                    self._send_json(HTTPStatus.OK, {"ok": ok_fw, "message": msg_fw})
                elif route == "/api/desktop/update/apply":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    target_tag = str(body.get("tag", "") or "").strip()
                    self._send_json(HTTPStatus.OK, _start_pc_self_update(rt, target_tag=target_tag))
                elif route == "/api/file/rename":
                    safe = rt.config.resolve_safe_path(str(body.get("path", "")))
                    new_name = os.path.basename(str(body.get("newName", "")).strip())
                    if not new_name:
                        raise ValueError("newName cannot be empty")
                    target = os.path.join(os.path.dirname(safe), new_name)
                    rt.config.resolve_safe_path(target)
                    os.replace(safe, target)
                    rt.media.invalidate_media_caches(safe)
                    self._send_json(HTTPStatus.OK, {"ok": True, "oldPath": safe, "newPath": target, "name": new_name})
                elif route == "/api/cloud/connect":
                    raw_path = str(body.get("path", "")).strip()
                    name = str(body.get("name", "")).strip()
                    provider = str(body.get("provider", "custom")).strip() or "custom"
                    if not raw_path:
                        raise ValueError("Folder or drive path is required")
                    norm = os.path.normpath(raw_path)
                    if len(norm) == 2 and norm[1] == ":":
                        norm += "\\"
                    if not os.path.isdir(norm):
                        raise NotADirectoryError(f"Folder not found: {norm}")
                    if not name:
                        name = os.path.basename(norm.rstrip("\\/")) or norm
                    list_p = list(rt.config.data.get("cloud_providers", []) or [])
                    list_p = [x for x in list_p if os.path.normpath(str(x.get("path", ""))).lower() != norm.lower()]
                    list_p.insert(0, {
                        "id": f"cloud_{uuid.uuid4().hex[:8]}",
                        "name": name,
                        "provider": provider,
                        "path": norm,
                    })
                    rt.config.data["cloud_providers"] = list_p
                    roots_cur = list(rt.config.data.get("roots", []) or [])
                    if not any(os.path.normpath(r).lower() == norm.lower() for r in roots_cur):
                        roots_cur.append(norm)
                        rt.config.data["roots"] = roots_cur
                    rt.config.save()
                    self._send_json(HTTPStatus.OK, {"cloudProviders": detect_cloud_storage_providers(rt.config.data)})
                elif route == "/api/cloud/remove":
                    cid = str(body.get("id", ""))
                    list_p = [x for x in (rt.config.data.get("cloud_providers", []) or []) if str(x.get("id", "")) != cid]
                    rt.config.data["cloud_providers"] = list_p
                    rt.config.save()
                    self._send_json(HTTPStatus.OK, {"cloudProviders": detect_cloud_storage_providers(rt.config.data)})
                elif route in (
                    "/api/media/compress-estimate",
                    "/api/media/image-edit",
                    "/api/media/compress",
                    "/api/media/upscale",
                    "/api/media/extract-audio",
                    "/api/media/gif",
                    "/api/media/merge",
                ):
                    res = rt.run_or_relay_media_op(route, body)
                    self._send_json(HTTPStatus.OK, res)
                elif route == "/api/jobs/enqueue":
                    job_type = str(body.get("type", "")).strip()
                    batch = body.get("batch")
                    if isinstance(batch, list) and batch:
                        created = [rt.jobs.enqueue(job_type, item) for item in batch]
                        self._send_json(HTTPStatus.OK, {"ok": True, "jobs": created, "snapshot": rt.jobs.snapshot()})
                    else:
                        job = rt.jobs.enqueue(job_type, dict(body.get("payload") or body))
                        self._send_json(HTTPStatus.OK, {"ok": True, "job": job, "snapshot": rt.jobs.snapshot()})
                elif route == "/api/jobs/cancel":
                    job_id = str(body.get("id", "")).strip()
                    job = rt.jobs.cancel(job_id)
                    self._send_json(HTTPStatus.OK, {"ok": True, "job": job, "snapshot": rt.jobs.snapshot()})
                elif route == "/api/jobs/retry":
                    job_id = str(body.get("id") or body.get("jobId") or "").strip()
                    job = rt.jobs.retry(job_id)
                    self._send_json(HTTPStatus.OK, {"ok": True, "job": job, "snapshot": rt.jobs.snapshot()})
                elif route == "/api/jobs/clear":
                    removed = rt.jobs.clear_finished()
                    self._send_json(HTTPStatus.OK, {"ok": True, "removed": removed, "snapshot": rt.jobs.snapshot()})
                elif route == "/api/offload/enqueue":
                    stage_dir = _resolve_offload_stage_dir(str(body.get("stageId", "")), create=False)
                    if not stage_dir.is_dir():
                        raise FileNotFoundError("Offload staging folder not found")
                    job_type = str(body.get("type", "")).strip()
                    raw_payload = dict(body.get("payload") or body)
                    raw_payload.pop("type", None)
                    raw_payload.pop("stageId", None)
                    base_str = str(stage_dir.resolve())
                    if job_type == "merge":
                        staged_names = [str(n) for n in (body.get("stagedNames") or raw_payload.get("stagedNames") or []) if str(n).strip()]
                        resolved_paths: list[str] = []
                        for sname in staged_names:
                            cand = (stage_dir / os.path.basename(sname)).resolve()
                            if os.path.commonpath([str(cand).lower(), base_str.lower()]) != base_str.lower() or not cand.is_file():
                                raise FileNotFoundError(f"Staged file missing: {os.path.basename(sname)}")
                            resolved_paths.append(str(cand))
                        if len(resolved_paths) < 2:
                            raise ValueError("Select at least 2 staged clips to merge")
                        raw_payload["paths"] = resolved_paths
                        raw_payload["outDir"] = base_str
                    else:
                        sname = os.path.basename(str(body.get("stagedName") or raw_payload.get("stagedName") or "").strip())
                        if not sname:
                            raise ValueError("stagedName is required")
                        cand = (stage_dir / sname).resolve()
                        if os.path.commonpath([str(cand).lower(), base_str.lower()]) != base_str.lower() or not cand.is_file():
                            raise FileNotFoundError(f"Staged file missing: {sname}")
                        raw_payload["path"] = str(cand)
                    raw_payload["hostId"] = rt.config.data["host_id"]
                    raw_payload["saveMode"] = "copy"
                    raw_payload["recycleOriginal"] = False
                    job = rt.jobs.enqueue(job_type, raw_payload)
                    self._send_json(HTTPStatus.OK, {"ok": True, "job": job, "snapshot": rt.jobs.snapshot()})
                elif route == "/api/offload/cleanup":
                    stage_dir = _resolve_offload_stage_dir(str(body.get("stageId", "")), create=False)
                    if stage_dir.exists():
                        shutil.rmtree(stage_dir, ignore_errors=True)
                    _cleanup_stale_offload_dirs()
                    self._send_json(HTTPStatus.OK, {"ok": True})
                elif route == "/api/system/prepare-drag":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    host_id = str(body.get("hostId", rt.config.data["host_id"]))
                    paths = [str(p) for p in (body.get("paths") or []) if str(p).strip()]
                    local_paths = _prepare_local_drag_files(rt, host_id, paths)
                    self._send_json(HTTPStatus.OK, {"ok": True, "localPaths": local_paths})
                elif route == "/api/system/copy-files-clipboard":
                    if not self._is_loopback():
                        raise PermissionError("Localhost only")
                    host_id = str(body.get("hostId", rt.config.data["host_id"]))
                    paths = [str(p) for p in (body.get("paths") or []) if str(p).strip()]
                    local_paths = _prepare_local_drag_files(rt, host_id, paths)
                    if not local_paths:
                        raise FileNotFoundError("No files found to copy")
                    _set_windows_file_clipboard(local_paths)
                    self._send_json(HTTPStatus.OK, {"ok": True, "count": len(local_paths), "localPaths": local_paths})
                elif route == "/api/file/delete":
                    paths = body.get("paths") or []
                    recycle = bool(body.get("recycle", True))
                    freed = 0
                    deleted = 0
                    errors: list[str] = []
                    for raw_p in paths:
                        raw_str = str(raw_p or "").strip()
                        if not raw_str:
                            continue
                        try:
                            safe = rt.config.resolve_safe_path(raw_str)
                            if not os.path.exists(safe):
                                errors.append(f"{os.path.basename(safe) or safe}: File no longer exists")
                                continue
                            if os.path.isfile(safe):
                                sz = os.path.getsize(safe)
                                is_media = 1 if classify_media_type(safe) in ("video", "image") else 0
                                rt.media.invalidate_media_caches(safe)
                                last_err: Exception | None = None
                                for attempt in range(3):
                                    try:
                                        if recycle:
                                            send_to_recycle_bin(safe)
                                        else:
                                            os.remove(safe)
                                        last_err = None
                                        break
                                    except Exception as exc:
                                        last_err = exc
                                        if attempt < 2:
                                            gc.collect()
                                            time.sleep(0.15)
                                if last_err is not None:
                                    raise last_err
                                rt.indexer.adjust_ancestors(safe, -sz, -1, -is_media)
                                freed += sz
                                deleted += 1
                            elif os.path.isdir(safe):
                                dir_stats = rt.indexer.get_dir_stats(safe) or {"size": 0, "files": 0, "media": 0}
                                last_err = None
                                for attempt in range(3):
                                    try:
                                        if recycle:
                                            send_to_recycle_bin(safe)
                                        else:
                                            shutil.rmtree(safe)
                                        last_err = None
                                        break
                                    except Exception as exc:
                                        last_err = exc
                                        if attempt < 2:
                                            gc.collect()
                                            time.sleep(0.15)
                                if last_err is not None:
                                    raise last_err
                                rt.indexer.adjust_ancestors(
                                    safe, -dir_stats["size"], -dir_stats["files"], -dir_stats["media"]
                                )
                                freed += dir_stats["size"]
                                deleted += 1
                            else:
                                errors.append(f"{safe}: Unsupported item type")
                        except Exception as item_exc:
                            errors.append(f"{os.path.basename(raw_str) or raw_str}: {item_exc}")
                    total_saved = rt.config.add_space_saved(freed)
                    self._send_json(HTTPStatus.OK, {
                        "deletedCount": deleted,
                        "freedBytes": freed,
                        "totalSpaceSavedBytes": total_saved,
                        "errors": errors,
                    })
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown route"})
            except PermissionError as exc:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
            except Exception as exc:
                rt.log(f"POST {route} error: {exc}")
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

        def _handle_fleet_proxy(self, qs: dict[str, list[str]], method: str) -> None:
            host_id = (qs.get("hostId") or [""])[0]
            sub_route = (qs.get("route") or [""])[0]
            host = rt.fleet.get(host_id)
            if not host:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Paired device not found"})
                return

            sub_parsed = urlparse(sub_route)
            if (
                method == "GET"
                and sub_parsed.path == "/api/video/probe"
                and str(host.get("os", "")).lower() in ("ios", "android")
            ):
                sub_qs = parse_qs(sub_parsed.query)
                raw_rpath = (sub_qs.get("path") or [""])[0]
                remote_stream = f"http://{host['ip']}:{host['port']}/api/stream?path={url_quote(raw_rpath, safe='')}&token={url_quote(host['token'], safe='')}"
                rmeta = rt.media.probe_remote_url(remote_stream)
                self._send_json(HTTPStatus.OK, {"path": raw_rpath, "meta": rmeta})
                return
            if (
                method in ("GET", "HEAD")
                and sub_parsed.path == "/api/stream/playable"
                and rt.media.ffmpeg
                and str(host.get("os", "")).lower() in ("ios", "android")
            ):
                self._stream_remote_transcoded_playable(host, sub_parsed.query)
                return
            if not sub_route.startswith("/api/"):
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Only /api/* routes allowed"})
                return

            headers = {
                "X-DeckVault-Token": host["token"],
                "Connection": "keep-alive",
            }
            rng = self.headers.get("Range")
            if rng:
                headers["Range"] = rng
            ctype = self.headers.get("Content-Type")
            if ctype:
                headers["Content-Type"] = ctype

            req_body = None
            if method == "POST":
                clen = int(self.headers.get("Content-Length", "0"))
                if clen > 0:
                    req_body = self.rfile.read(clen)
                    headers["Content-Length"] = str(len(req_body))

            ip = str(host["ip"])
            port = int(host["port"])
            if "/api/stream" in sub_route or method == "POST":
                timeout_s = 120.0
            elif any(sub_route.startswith(p) for p in ("/api/list", "/api/gallery", "/api/tree", "/api/scan/")):
                timeout_s = 60.0
            else:
                timeout_s = 18.0

            def _do_pooled_call(target_ip: str, target_port: int) -> tuple[http.client.HTTPConnection, http.client.HTTPResponse]:
                last_exc: Exception | None = None
                for attempt in range(2):
                    conn = rt.fleet_pool.acquire(target_ip, target_port, timeout=timeout_s, connect_timeout=2.5)
                    try:
                        conn.request(method, sub_route, body=req_body, headers=headers)
                        resp = conn.getresponse()
                        return conn, resp
                    except (http.client.HTTPException, OSError) as exc:
                        last_exc = exc
                        rt.fleet_pool.release(target_ip, target_port, conn, reusable=False)
                assert last_exc is not None
                raise last_exc

            conn: http.client.HTTPConnection | None = None
            resp: http.client.HTTPResponse | None = None
            active_ip, active_port = ip, port
            try:
                try:
                    conn, resp = _do_pooled_call(active_ip, active_port)
                except OSError:
                    healed = resolve_host_ip_by_id(host_id)
                    if healed and healed != active_ip:
                        rt.fleet.update_ip(host_id, healed)
                        active_ip = healed
                        conn, resp = _do_pooled_call(active_ip, active_port)
                    else:
                        raise

                has_len = resp.getheader("Content-Length") is not None
                use_chunked = (
                    self.command != "HEAD"
                    and resp.status not in (204, 304)
                    and not has_len
                )
                self.send_response(resp.status)
                for hname in ("Content-Type", "Content-Length", "Content-Range", "Accept-Ranges", "Cache-Control"):
                    val = resp.getheader(hname)
                    if val is not None:
                        self.send_header(hname, val)
                if use_chunked:
                    self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()

                completed_cleanly = True
                if self.command != "HEAD":
                    chunk_idx = 0
                    while True:
                        read_sz = 16 * 1024 if (use_chunked and chunk_idx < 8) else 128 * 1024
                        chunk = resp.read(read_sz)
                        if not chunk:
                            break
                        try:
                            if use_chunked:
                                self.wfile.write(f"{len(chunk):X}\r\n".encode("ascii") + chunk + b"\r\n")
                                if chunk_idx < 8:
                                    self.wfile.flush()
                            else:
                                self.wfile.write(chunk)
                            chunk_idx += 1
                        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                            completed_cleanly = False
                            break
                    if use_chunked and completed_cleanly:
                        try:
                            self.wfile.write(b"0\r\n\r\n")
                            self.wfile.flush()
                        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                            completed_cleanly = False
                else:
                    # Drain any empty HEAD response safely
                    resp.read()

                reusable = completed_cleanly and (not resp.will_close)
                rt.fleet_pool.release(active_ip, active_port, conn, reusable=reusable)
                conn = None
            except Exception as exc:
                if conn is not None:
                    rt.fleet_pool.release(active_ip, active_port, conn, reusable=False)
                self._send_json(HTTPStatus.BAD_GATEWAY, {"error": f"Peer connection error: {exc}"})

        def _handle_fleet_relay(self, body: dict[str, Any]) -> None:
            local_id = rt.config.data["host_id"]
            src_id = str(body.get("sourceHostId", ""))
            dst_id = str(body.get("targetHostId", ""))
            paths = [str(p) for p in (body.get("paths") or [])]
            dest_dir = str(body.get("destinationDir", ""))
            move = bool(body.get("move", False))

            src_host = None if src_id == local_id else rt.fleet.get(src_id)
            dst_host = None if dst_id == local_id else rt.fleet.get(dst_id)
            if (src_id != local_id and not src_host) or (dst_id != local_id and not dst_host):
                raise ValueError("Source or destination device is not paired")

            def _ensure_dst_folder(parent_dir: str, folder_name: str) -> str:
                clean = os.path.basename(folder_name.rstrip("\\/")) or "Folder"
                if dst_host is None:
                    safe_p = rt.config.resolve_safe_path(parent_dir)
                    sub = os.path.join(safe_p, clean)
                    rt.config.resolve_safe_path(sub)
                    os.makedirs(sub, exist_ok=True)
                    return sub
                creq = urllib.request.Request(
                    f"http://{dst_host['ip']}:{dst_host['port']}/api/folder/create",
                    data=json.dumps({"parentDir": parent_dir, "name": clean}).encode("utf-8"),
                    headers={"X-DeckVault-Token": dst_host["token"], "Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(creq, timeout=30) as cresp:
                        cdata = json.loads(cresp.read().decode("utf-8"))
                        if cdata.get("path"):
                            return str(cdata["path"])
                except Exception:
                    pass
                sep = "\\" if "\\" in parent_dir and "/" not in parent_dir else "/"
                return parent_dir.rstrip("\\/") + sep + clean

            def _relay_single_file(src_file_path: str, dst_parent_dir: str, fname: str) -> None:
                if src_host is None:
                    safe_src = rt.config.resolve_safe_path(src_file_path)
                    file_size = os.path.getsize(safe_src)
                    if dst_host is None:
                        safe_dest = rt.config.resolve_safe_path(dst_parent_dir)
                        target = _resolve_unique_dest(safe_dest, fname, "rename")
                        if target:
                            with open(safe_src, "rb") as rf, open(target, "wb") as wf:
                                shutil.copyfileobj(rf, wf, 256 * 1024)
                        return
                    up_q = (
                        f"/api/file/upload?dir={url_quote(dst_parent_dir, safe='')}"
                        f"&name={url_quote(fname, safe='')}&conflict=rename"
                    )
                    conn = http.client.HTTPConnection(dst_host["ip"], int(dst_host["port"]), timeout=600)
                    try:
                        conn.putrequest("POST", up_q)
                        conn.putheader("X-DeckVault-Token", dst_host["token"])
                        conn.putheader("Content-Type", "application/octet-stream")
                        conn.putheader("Content-Length", str(file_size))
                        conn.endheaders()
                        with open(safe_src, "rb") as rf:
                            while True:
                                buf = rf.read(256 * 1024)
                                if not buf:
                                    break
                                conn.send(buf)
                        uresp = conn.getresponse()
                        uresp.read()
                        if uresp.status >= 400:
                            raise OSError(f"Upload failed: HTTP {uresp.status}")
                    finally:
                        try:
                            conn.close()
                        except Exception:
                            pass
                    return

                # Source is remote -> stream to local or remote dst
                q = url_quote(src_file_path, safe="")
                sreq = urllib.request.Request(
                    f"http://{src_host['ip']}:{src_host['port']}/api/stream?path={q}",
                    headers={"X-DeckVault-Token": src_host["token"]},
                    method="GET",
                )
                with urllib.request.urlopen(sreq, timeout=600) as resp:
                    if dst_host is None:
                        safe_dest = rt.config.resolve_safe_path(dst_parent_dir)
                        target = _resolve_unique_dest(safe_dest, fname, "rename")
                        if target:
                            with open(target, "wb") as wf:
                                shutil.copyfileobj(resp, wf, 256 * 1024)
                        return
                    clen = resp.headers.get("Content-Length")
                    if clen and clen.isdigit():
                        up_q = (
                            f"/api/file/upload?dir={url_quote(dst_parent_dir, safe='')}"
                            f"&name={url_quote(fname, safe='')}&conflict=rename"
                        )
                        conn = http.client.HTTPConnection(dst_host["ip"], int(dst_host["port"]), timeout=600)
                        try:
                            conn.putrequest("POST", up_q)
                            conn.putheader("X-DeckVault-Token", dst_host["token"])
                            conn.putheader("Content-Type", "application/octet-stream")
                            conn.putheader("Content-Length", clen)
                            conn.endheaders()
                            while True:
                                buf = resp.read(256 * 1024)
                                if not buf:
                                    break
                                conn.send(buf)
                            uresp = conn.getresponse()
                            uresp.read()
                            if uresp.status >= 400:
                                raise OSError(f"Upload failed: HTTP {uresp.status}")
                        finally:
                            try:
                                conn.close()
                            except Exception:
                                pass
                    else:
                        data = resp.read()
                        up_url = (
                            f"http://{dst_host['ip']}:{dst_host['port']}/api/file/upload"
                            f"?dir={url_quote(dst_parent_dir, safe='')}&name={url_quote(fname, safe='')}&conflict=rename"
                        )
                        ureq = urllib.request.Request(
                            up_url,
                            data=data,
                            headers={"X-DeckVault-Token": dst_host["token"], "Content-Type": "application/octet-stream"},
                            method="POST",
                        )
                        with urllib.request.urlopen(ureq, timeout=600) as uresp:
                            if uresp.status >= 400:
                                raise OSError(f"Upload failed: HTTP {uresp.status}")

            def _relay_entry(src_path: str, dst_parent_dir: str, depth: int = 0) -> int:
                if depth > 20:
                    return 0
                fname = os.path.basename(src_path.rstrip("\\/")) or f"item_{int(time.time())}"
                if src_host is None:
                    safe_src = rt.config.resolve_safe_path(src_path)
                    if os.path.isdir(safe_src):
                        sub_dst = _ensure_dst_folder(dst_parent_dir, fname)
                        cnt = 0
                        with os.scandir(safe_src) as it:
                            for entry in it:
                                if entry.name in DiskIndexer.SKIP_NAMES:
                                    continue
                                cnt += _relay_entry(entry.path, sub_dst, depth + 1)
                        return cnt
                    _relay_single_file(safe_src, dst_parent_dir, fname)
                    return 1

                # Check if remote src_path is a folder via /api/list
                list_data = None
                try:
                    lq = url_quote(src_path, safe="")
                    lreq = urllib.request.Request(
                        f"http://{src_host['ip']}:{src_host['port']}/api/list?path={lq}",
                        headers={"X-DeckVault-Token": src_host["token"]},
                        method="GET",
                    )
                    with urllib.request.urlopen(lreq, timeout=30) as lresp:
                        if lresp.status == 200:
                            list_data = json.loads(lresp.read().decode("utf-8"))
                except Exception:
                    list_data = None

                if isinstance(list_data, dict) and ("folders" in list_data or "files" in list_data):
                    sub_dst = _ensure_dst_folder(dst_parent_dir, fname)
                    cnt = 0
                    for sub_f in (list_data.get("folders") or []):
                        sp = str(sub_f.get("path") or "")
                        if sp:
                            cnt += _relay_entry(sp, sub_dst, depth + 1)
                    for sub_item in (list_data.get("files") or []):
                        sp = str(sub_item.get("path") or "")
                        sn = str(sub_item.get("name") or os.path.basename(sp.rstrip("\\/")))
                        if sp:
                            _relay_single_file(sp, sub_dst, sn)
                            cnt += 1
                    return cnt

                _relay_single_file(src_path, dst_parent_dir, fname)
                return 1

            transferred = 0
            for src_path in paths:
                transferred += _relay_entry(src_path, dest_dir)
                if move:
                    if src_host is None:
                        send_to_recycle_bin(rt.config.resolve_safe_path(src_path))
                    else:
                        dreq = urllib.request.Request(
                            f"http://{src_host['ip']}:{src_host['port']}/api/file/delete",
                            data=json.dumps({"paths": [src_path], "recycle": True}).encode("utf-8"),
                            headers={"X-DeckVault-Token": src_host["token"], "Content-Type": "application/json"},
                            method="POST",
                        )
                        urllib.request.urlopen(dreq, timeout=30).close()

            self._send_json(HTTPStatus.OK, {"transferredCount": transferred})

        def _stream_transcoded_playable(self, file_path: str, start_s: float = 0.0, force_transcode: bool = False, loop_stream: bool = False) -> None:
            if not rt.media.ffmpeg:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "FFmpeg required for live transcode"})
                return
            if not os.path.isfile(file_path):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found"})
                return
            st_file = os.stat(file_path)
            meta = rt.media.probe_video(file_path, st_file, priority=True)
            dur_ms_hdr = str(int(meta.get("durationMs") or 0))
            if self.command == "HEAD":
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("X-DeckVault-Duration-Ms", dur_ms_hdr)
                self.send_header("Access-Control-Expose-Headers", "X-DeckVault-Duration-Ms")
                self.end_headers()
                return

            vcodec = str(meta.get("videoCodec") or "").lower()
            acodec = str(meta.get("audioCodec") or "").lower()
            fps = float(meta.get("fps") or 0.0)
            ext = os.path.splitext(file_path)[1].lower()
            can_copy_video = (
                (not force_transcode)
                and (not loop_stream)
                and vcodec in ("h264", "avc1", "avc")
                and fps <= 90.0
                and ext in (".mp4", ".m4v", ".mov", ".mkv", ".ts", ".m2ts", ".mts", ".flv")
            )
            can_copy_audio = (not force_transcode) and (not loop_stream) and acodec in ("aac", "mp4a", "mp3")

            ts_dur_ms = 0
            ts_monotonic = True
            ts_stride = 0
            ts_base = 0
            if ext in (".ts", ".m2ts", ".mts"):
                ts_dur_ms, ts_monotonic, ts_stride, ts_base = _fast_ts_info(file_path, st_file.st_size)

            use_ts_byte_seek = (
                ext in (".ts", ".m2ts", ".mts")
                and (not ts_monotonic)
                and start_s > 0.05
                and ts_dur_ms > 500
                and ts_stride in (188, 192)
            )
            need_igndts = loop_stream or (ext in (".ts", ".m2ts", ".mts") and not ts_monotonic)
            fflags = "+genpts+igndts+nobuffer" if need_igndts else "+genpts+nobuffer"
            cmd = [rt.media.ffmpeg, "-y", "-err_detect", "ignore_err", "-fflags", fflags]

            if use_ts_byte_seek:
                frac = max(0.0, min(0.995, start_s / max(0.5, ts_dur_ms / 1000.0)))
                raw_off = int(st_file.st_size * frac)
                aligned_off = ts_base + ((max(ts_base, raw_off) - ts_base) // ts_stride) * ts_stride
                aligned_off = max(0, min(max(0, st_file.st_size - ts_stride * 32), aligned_off))
                subfile_uri = f"subfile,,start,{aligned_off},end,{st_file.st_size},,:{file_path}"
                cmd.extend(["-probesize", "2000000", "-analyzeduration", "1000000", "-f", "mpegts", "-i", subfile_uri, "-map", "0:v:0", "-map", "0:a:0?"])
            else:
                if loop_stream and start_s <= 0.05:
                    cmd.extend(["-stream_loop", "-1"])
                elif start_s > 0.05:
                    cmd.extend(["-ss", f"{start_s:.3f}"])
                    if can_copy_video and ext in (".ts", ".m2ts", ".mts"):
                        cmd.append("-noaccurate_seek")
                if can_copy_video and ext in (".ts", ".m2ts", ".mts"):
                    cmd.extend(["-probesize", "2000000", "-analyzeduration", "1000000"])
                cmd.extend(["-i", file_path, "-map", "0:v:0", "-map", "0:a:0?"])

            if can_copy_video:
                cmd.extend(["-c:v", "copy", "-avoid_negative_ts", "make_zero"])
            else:
                vf = "scale=trunc(iw/2)*2:trunc(ih/2)*2"
                if fps > 90.0:
                    vf += ",fps=60"
                cmd.extend([
                    "-threads", "0", "-vf", vf,
                    "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
                    "-crf", "23", "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p",
                    "-avoid_negative_ts", "make_zero",
                ])
            if can_copy_audio:
                cmd.extend(["-c:a", "copy"])
                if acodec in ("aac", "mp4a"):
                    cmd.extend(["-bsf:a", "aac_adtstoasc"])
            else:
                cmd.extend(["-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000"])
            cmd.extend([
                "-f", "mp4", "-movflags", "frag_keyframe+empty_moov+default_base_moof",
                "pipe:1",
            ])
            proc = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                bufsize=32 * 1024,
                creationflags=SUBPROCESS_FLAGS,
            )
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("X-DeckVault-Duration-Ms", dur_ms_hdr)
            self.send_header("Access-Control-Expose-Headers", "X-DeckVault-Duration-Ms")
            self.send_header("Transfer-Encoding", "chunked")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                assert proc.stdout is not None
                chunk_idx = 0
                while True:
                    read_sz = 16 * 1024 if chunk_idx < 8 else 64 * 1024
                    chunk = proc.stdout.read(read_sz)
                    if not chunk:
                        break
                    self.wfile.write(f"{len(chunk):X}\r\n".encode("ascii") + chunk + b"\r\n")
                    if chunk_idx < 8:
                        self.wfile.flush()
                    chunk_idx += 1
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                pass
            finally:
                try:
                    if proc.stdout is not None:
                        proc.stdout.close()
                except Exception:
                    pass
                try:
                    proc.terminate()
                    proc.wait(timeout=2)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass

        def _handle_hls_stream(self, route: str, qs: dict[str, list[str]]) -> None:
            parts = [p for p in route[len("/api/stream/hls/"):].split("/") if p]
            if len(parts) != 2:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Invalid HLS route"})
                return
            key, item = parts
            if item == "index.m3u8":
                raw_path = (qs.get("path") or [""])[0]
                safe = rt.config.resolve_safe_path(raw_path)
                playlist = rt.hls_manager.ensure_playlist(key, safe)
                txt = playlist.read_text(encoding="utf-8", errors="replace")
                token = self.headers.get("X-DeckVault-Token") or (qs.get("token") or [""])[0]
                if token:
                    tok_q = url_quote(token, safe="")
                    out_lines = []
                    for line in txt.splitlines():
                        stripped = line.strip()
                        if stripped.endswith(".ts") and "?" not in stripped:
                            out_lines.append(f"{stripped}?token={tok_q}")
                        else:
                            out_lines.append(line)
                    txt = "\n".join(out_lines) + "\n"
                raw = txt.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/vnd.apple.mpegurl")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(raw)
                return

            seg_path = rt.hls_manager.get_segment(key, item)
            if not seg_path:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "HLS segment not found"})
                return
            self._send_file(seg_path, content_type="video/mp2t", cache_seconds=60)

        def _handle_ios_mp4(self, file_path: str) -> None:
            if not rt.media.ffmpeg:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "FFmpeg required for iOS MP4 conversion"})
                return
            if not os.path.isfile(file_path):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found"})
                return
            out_path = rt.ios_mp4_manager.ensure_ios_mp4(file_path)
            self._send_file(out_path, content_type="video/mp4")

        def _stream_remote_transcoded_playable(self, host: dict[str, Any], query_str: str) -> None:
            if not rt.media.ffmpeg:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "FFmpeg required for live transcode"})
                return
            if self.command == "HEAD":
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return
            sub_qs = parse_qs(query_str)
            raw_path = (sub_qs.get("path") or [""])[0]
            start_s = float((sub_qs.get("start") or ["0"])[0] or "0")
            loop_stream = (sub_qs.get("loop") or ["0"])[0] == "1"
            if not raw_path:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Missing path"})
                return
            remote_url = (
                f"http://{host['ip']}:{host['port']}/api/stream"
                f"?path={url_quote(raw_path, safe='')}&token={url_quote(host['token'], safe='')}"
            )
            fflags = "+genpts+igndts+nobuffer" if loop_stream else "+genpts+nobuffer"
            cmd = [
                rt.media.ffmpeg, "-y", "-err_detect", "ignore_err",
                "-fflags", fflags,
                "-reconnect", "1", "-reconnect_streamed", "1", "-reconnect_delay_max", "2",
            ]
            if loop_stream and start_s <= 0.05:
                cmd.extend(["-stream_loop", "-1"])
            elif start_s > 0.05:
                cmd.extend(["-ss", f"{start_s:.3f}"])
            cmd.extend([
                "-i", remote_url,
                "-map", "0:v:0", "-map", "0:a:0?",
                "-threads", "0",
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
                "-crf", "23", "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
                "-avoid_negative_ts", "make_zero",
                "-f", "mp4", "-movflags", "frag_keyframe+empty_moov+default_base_moof",
                "pipe:1",
            ])
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                bufsize=32 * 1024,
                creationflags=SUBPROCESS_FLAGS,
            )
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Transfer-Encoding", "chunked")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                assert proc.stdout is not None
                chunk_idx = 0
                while True:
                    read_sz = 16 * 1024 if chunk_idx < 8 else 64 * 1024
                    chunk = proc.stdout.read(read_sz)
                    if not chunk:
                        break
                    self.wfile.write(f"{len(chunk):X}\r\n".encode("ascii") + chunk + b"\r\n")
                    if chunk_idx < 8:
                        self.wfile.flush()
                    chunk_idx += 1
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                pass
            finally:
                try:
                    if proc.stdout is not None:
                        proc.stdout.close()
                except Exception:
                    pass
                try:
                    proc.terminate()
                    proc.wait(timeout=2)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass

        @staticmethod
        def _normalize_rclone_remote(raw: str) -> str:
            r = (raw or "").strip()
            if not r:
                return ""
            if ":" not in r:
                r = f"{r}:"
            return r.rstrip("/")

        def _handle_rclone_list_folders(self, qs: dict[str, list[str]]) -> None:
            rclone_exe = find_binary("rclone")
            if not rclone_exe:
                self._send_json(HTTPStatus.OK, {"ok": False, "error": "rclone not installed", "folders": []})
                return
            env = detect_gdrive_environment(rt.config.data)
            remotes = env.get("rcloneRemotes") or []
            raw_remote = (qs.get("remote") or [env.get("savedRemote") or (remotes[0] if remotes else "")])[0]
            remote_root = self._normalize_rclone_remote(raw_remote)
            if not remote_root:
                self._send_json(HTTPStatus.OK, {"ok": False, "error": "No rclone remote configured", "folders": []})
                return
            base_name = remote_root.split(":", 1)[0] + ":"
            proc = subprocess.run(
                [rclone_exe, "lsf", "--dirs-only", "--max-depth", "2", base_name],
                capture_output=True, text=True, timeout=25, creationflags=SUBPROCESS_FLAGS,
            )
            if proc.returncode != 0:
                self._send_json(HTTPStatus.OK, {
                    "ok": False,
                    "remote": base_name,
                    "error": (proc.stderr or proc.stdout or "rclone list failed").strip()[-300:],
                    "folders": [],
                })
                return
            folders = [f"{base_name}{ln.strip().rstrip('/')}" for ln in proc.stdout.splitlines() if ln.strip()]
            self._send_json(HTTPStatus.OK, {"ok": True, "remote": base_name, "folders": folders})

        def _handle_rclone_mkdir(self, body: dict[str, Any]) -> None:
            rclone_exe = find_binary("rclone")
            if not rclone_exe:
                raise RuntimeError("rclone not installed")
            env = detect_gdrive_environment(rt.config.data)
            remotes = env.get("rcloneRemotes") or []
            base_raw = str(body.get("remote") or env.get("savedRemote") or (remotes[0] if remotes else "")).strip()
            folder_name = str(body.get("folder") or "").strip().strip("/\\")
            if not base_raw:
                raise ValueError("Connect a Google Drive rclone remote first")
            if not folder_name:
                raise ValueError("Enter a folder name to create on Google Drive")
            base_name = base_raw.split(":", 1)[0].strip() + ":"
            if ":" in base_raw and base_raw.split(":", 1)[1].strip("/\\") and "/" not in folder_name:
                parent_sub = base_raw.split(":", 1)[1].strip("/\\")
                target = f"{base_name}{folder_name}" if bool(body.get("fromRoot", True)) else f"{base_name}{parent_sub}/{folder_name}"
            else:
                target = f"{base_name}{folder_name.replace(chr(92), '/')}"
            proc = subprocess.run(
                [rclone_exe, "mkdir", target],
                capture_output=True, text=True, timeout=30, creationflags=SUBPROCESS_FLAGS,
            )
            if proc.returncode != 0:
                raise RuntimeError((proc.stderr or proc.stdout or "rclone mkdir failed").strip()[-300:])
            if body.get("saveAsTarget", True):
                rt.config.data["gdrive_rclone_remote"] = target
                rt.config.data["gdrive_prefer_rclone"] = True
                rt.config.save()
            rt.log(f"Created Google Drive folder via rclone: {target}")
            self._send_json(HTTPStatus.OK, {"ok": True, "destination": target, "gdrive": detect_gdrive_environment(rt.config.data)})

        def _handle_rclone_setup(self, body: dict[str, Any]) -> None:
            rclone_exe = find_binary("rclone")
            if not rclone_exe:
                raise RuntimeError("rclone not installed. Install with: winget install Rclone.Rclone")
            remote_name = re.sub(r"[^A-Za-z0-9_-]", "", str(body.get("name") or "gdrive").strip()) or "gdrive"
            client_id = str(body.get("clientId") or rt.config.data.get("gdrive_rclone_client_id") or "").strip()
            client_secret = str(body.get("clientSecret") or rt.config.data.get("gdrive_rclone_client_secret") or "").strip()
            if body.get("clientId") and body.get("clientSecret"):
                rt.config.data["gdrive_rclone_client_id"] = client_id
                rt.config.data["gdrive_rclone_client_secret"] = client_secret
                rt.config.save()
            if os.name == "nt":
                CONFIG_DIR.mkdir(parents=True, exist_ok=True)
                bat_path = CONFIG_DIR / "rclone_setup.bat"
                extra_oauth = ""
                if client_id and client_secret:
                    extra_oauth = f' client_id="{client_id}" client_secret="{client_secret}"'
                bat_content = "\r\n".join([
                    "@echo off",
                    f"title DeckVault - Google Drive Sign-In ({remote_name}:)",
                    "echo ========================================================",
                    f"echo   Connecting Google Drive remote '{remote_name}:' via rclone",
                    "echo   Your web browser will open to sign in to Google.",
                    "echo   (If Google shows 'unverified app', click Advanced -^> Go to DeckVault)",
                    "echo ========================================================",
                    "echo.",
                    f'"{rclone_exe}" config create {remote_name} drive scope=drive config_is_local=true{extra_oauth}',
                    "set RC=%ERRORLEVEL%",
                    "echo.",
                    'if not "%RC%"=="0" (',
                    "  echo [ERROR] rclone sign-in failed (exit code %RC%). See message above.",
                    "  pause",
                    "  exit /b %RC%",
                    ")",
                    "echo Connected remotes:",
                    f'"{rclone_exe}" listremotes',
                    "echo.",
                    "echo SUCCESS! You can close this window and return to DeckVault.",
                    "pause",
                    "",
                ])
                bat_path.write_text(bat_content, encoding="utf-8")
                subprocess.Popen(
                    [str(bat_path)],
                    creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
                )
                self._send_json(HTTPStatus.OK, {
                    "ok": True,
                    "remoteName": f"{remote_name}:",
                    "customOAuth": bool(client_id and client_secret),
                    "message": f"Opened Google Drive sign-in window for '{remote_name}:'. Complete login in your browser, then refresh in DeckVault.",
                })
                return
            raise RuntimeError("Automatic rclone sign-in window is currently Windows-only")

        def _handle_gdrive_backup(self, body: dict[str, Any]) -> None:
            env = detect_gdrive_environment(rt.config.data)
            explicit_remote = str(body.get("targetRemote") or "").strip()
            explicit_dir = str(body.get("targetDir") or "").strip()
            saved_dir = str(env.get("savedDir") or "").strip()
            saved_remote = str(env.get("savedRemote") or "").strip()
            prefer_rclone = bool(body.get("preferRclone", env.get("preferRclone", False)))

            target_remote = explicit_remote or saved_remote
            target_dir = explicit_dir or saved_dir
            use_rclone = bool(explicit_remote) or (prefer_rclone and bool(target_remote)) or (bool(target_remote) and not explicit_dir and not saved_dir)

            src_host_id = str(body.get("sourceHostId") or rt.config.data["host_id"])
            paths = [str(p) for p in (body.get("paths") or [])]
            if not paths:
                raise ValueError("No files selected for backup")

            local_id = rt.config.data["host_id"]
            src_host = None if src_host_id == local_id else rt.fleet.get(src_host_id)
            if src_host_id != local_id and not src_host:
                raise ValueError("Source device not paired")

            if not target_dir and not target_remote:
                raise ValueError("No Google Drive folder or rclone remote configured yet")

            backed_up = 0
            if not use_rclone and target_dir:
                os.makedirs(target_dir, exist_ok=True)
                for p in paths:
                    fname = os.path.basename(p.rstrip("\\/")) or f"backup_{int(time.time())}"
                    dst = _resolve_unique_dest(target_dir, fname, "rename")
                    if not dst:
                        continue
                    if src_host is None:
                        safe_src = rt.config.resolve_safe_path(p)
                        _safe_copy_or_move_item(safe_src, dst, move=False)
                    else:
                        q = url_quote(p, safe="")
                        sreq = urllib.request.Request(
                            f"http://{src_host['ip']}:{src_host['port']}/api/stream?path={q}",
                            headers={"X-DeckVault-Token": src_host["token"]},
                        )
                        with urllib.request.urlopen(sreq, timeout=600) as resp, open(dst, "wb") as out:
                            while True:
                                chunk = resp.read(128 * 1024)
                                if not chunk:
                                    break
                                out.write(chunk)
                    backed_up += 1
                rt.log(f"Backed up {backed_up} item(s) to Google Drive folder: {target_dir}")
                self._send_json(HTTPStatus.OK, {"backedUpCount": backed_up, "destination": target_dir})
                return

            rclone_exe = find_binary("rclone")
            if not rclone_exe:
                raise RuntimeError("rclone not installed (install via: winget install Rclone.Rclone)")
            norm_remote = self._normalize_rclone_remote(target_remote)
            remote_name, _, remote_sub = norm_remote.partition(":")
            remote_sub = remote_sub.strip("/\\")
            # Respect user-specified Drive folder; only default to DeckVault Backup if bare remote like "gdrive:"
            remote_dest = f"{remote_name}:{remote_sub}" if remote_sub else f"{remote_name}:DeckVault Backup"
            import tempfile
            for p in paths:
                fname = os.path.basename(p.rstrip("\\/")) or f"backup_{int(time.time())}"
                if src_host is None:
                    safe_src = rt.config.resolve_safe_path(p)
                    is_dir = os.path.isdir(safe_src)
                    dest_for_item = f"{remote_dest}/{fname}" if is_dir else remote_dest
                    proc = subprocess.run([rclone_exe, "copy", safe_src, dest_for_item], capture_output=True, text=True, timeout=600, creationflags=SUBPROCESS_FLAGS)
                    if proc.returncode != 0:
                        raise RuntimeError((proc.stderr or proc.stdout or "rclone upload failed").strip()[-300:])
                else:
                    with tempfile.TemporaryDirectory() as td:
                        tmp_f = os.path.join(td, fname)
                        q = url_quote(p, safe="")
                        sreq = urllib.request.Request(
                            f"http://{src_host['ip']}:{src_host['port']}/api/stream?path={q}",
                            headers={"X-DeckVault-Token": src_host["token"]},
                        )
                        with urllib.request.urlopen(sreq, timeout=600) as resp, open(tmp_f, "wb") as out:
                            shutil.copyfileobj(resp, out)
                        proc = subprocess.run([rclone_exe, "copy", tmp_f, remote_dest], capture_output=True, text=True, timeout=600, creationflags=SUBPROCESS_FLAGS)
                        if proc.returncode != 0:
                            raise RuntimeError((proc.stderr or proc.stdout or "rclone upload failed").strip()[-300:])
                backed_up += 1
            rt.log(f"Backed up {backed_up} item(s) to rclone remote: {remote_dest}")
            self._send_json(HTTPStatus.OK, {"backedUpCount": backed_up, "destination": remote_dest, "mode": "rclone"})

        def _receive_file_into_dir(self, safe_dir: str, raw_name: str, conflict: str = "rename") -> tuple[str, int, bool]:
            target = _resolve_unique_dest(safe_dir, raw_name, conflict)
            if target is None:
                return os.path.join(safe_dir, os.path.basename(raw_name)), 0, True

            content_length = int(self.headers.get("Content-Length", "0"))
            tmp_path = os.path.join(safe_dir, f".deckvault_upload_{uuid.uuid4().hex}")
            written = 0
            try:
                remaining = content_length
                chunk_size = 512 * 1024
                with open(tmp_path, "wb") as out:
                    while remaining > 0:
                        data = self.rfile.read(min(chunk_size, remaining))
                        if not data:
                            break
                        out.write(data)
                        written += len(data)
                        remaining -= len(data)
                if content_length > 0 and written < content_length:
                    raise OSError(f"Incomplete upload ({written}/{content_length} bytes)")
                os.replace(tmp_path, target)
            except Exception:
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass
                raise
            return target, written, False

        def _handle_upload(self, qs: dict[str, list[str]]) -> None:
            raw_dir = (qs.get("dir") or [""])[0]
            raw_name = (qs.get("name") or [self.headers.get("X-File-Name", "")])[0]
            conflict = (qs.get("conflict") or ["rename"])[0]
            safe_dir = rt.config.resolve_safe_path(raw_dir)
            if not os.path.isdir(safe_dir):
                raise NotADirectoryError(f"Destination is not a directory: {safe_dir}")

            target, written, skipped = self._receive_file_into_dir(safe_dir, raw_name, conflict)
            if skipped:
                self._send_json(HTTPStatus.OK, {"ok": True, "skipped": True, "path": target, "sizeBytes": 0})
                return

            rt.config.resolve_safe_path(target)
            is_media = 1 if classify_media_type(target) in ("video", "image") else 0
            rt.indexer.adjust_ancestors(target, written, 1, is_media)
            rt.log(f"Uploaded {os.path.basename(target)} ({written / (1024*1024):.1f} MB) -> {safe_dir}")
            self._send_json(HTTPStatus.OK, {
                "ok": True,
                "path": target,
                "name": os.path.basename(target),
                "sizeBytes": written,
            })

        def _handle_offload_stage(self, qs: dict[str, list[str]]) -> None:
            _cleanup_stale_offload_dirs()
            stage_id = (qs.get("stageId") or [""])[0]
            raw_name = (qs.get("name") or [self.headers.get("X-File-Name", "clip.mp4")])[0]
            stage_dir = _resolve_offload_stage_dir(stage_id, create=True)
            target, written, _ = self._receive_file_into_dir(str(stage_dir), raw_name, "rename")
            rt.log(f"Staged offload media {os.path.basename(target)} ({written / (1024*1024):.1f} MB) [{stage_dir.name}]")
            self._send_json(HTTPStatus.OK, {
                "ok": True,
                "stageId": stage_dir.name,
                "stagedName": os.path.basename(target),
                "path": target,
                "sizeBytes": written,
            })

        def _handle_local_transfer(self, body: dict[str, Any]) -> None:
            paths = body.get("paths") or []
            dest_dir = rt.config.resolve_safe_path(str(body.get("destinationDir", "")))
            mode = str(body.get("mode", "move")).lower()
            move = mode != "copy"
            conflict = str(body.get("conflict", "rename")).lower()

            if not os.path.isdir(dest_dir):
                raise NotADirectoryError(f"Destination is not a directory: {dest_dir}")

            transferred: list[dict[str, Any]] = []
            total_bytes = 0
            errors: list[str] = []

            for raw_p in paths:
                try:
                    safe_src = rt.config.resolve_safe_path(str(raw_p))
                    if not os.path.exists(safe_src):
                        raise FileNotFoundError(safe_src)

                    src_norm = os.path.normcase(os.path.abspath(safe_src))
                    dst_dir_norm = os.path.normcase(os.path.abspath(dest_dir))
                    if os.path.isdir(safe_src):
                        if dst_dir_norm == src_norm or dst_dir_norm.startswith(src_norm + os.sep):
                            raise ValueError(f"Cannot {mode} folder into itself: {safe_src}")

                    if os.path.normcase(os.path.abspath(os.path.dirname(safe_src))) == dst_dir_norm:
                        if move:
                            continue

                    target = _resolve_unique_dest(dest_dir, os.path.basename(safe_src), conflict)
                    if target is None:
                        continue
                    rt.config.resolve_safe_path(target)

                    if os.path.isdir(safe_src):
                        sz, fcount, mcount = _count_tree_stats(safe_src)
                    else:
                        sz = os.path.getsize(safe_src)
                        fcount = 1
                        mcount = 1 if classify_media_type(safe_src) in ("video", "image") else 0

                    _safe_copy_or_move_item(safe_src, target, move=move)
                    if move:
                        rt.media.invalidate_media_caches(safe_src)
                        rt.indexer.adjust_ancestors(safe_src, -sz, -fcount, -mcount)
                    rt.indexer.adjust_ancestors(target, sz, fcount, mcount)

                    total_bytes += sz
                    transferred.append({"src": safe_src, "dest": target, "sizeBytes": sz})
                except Exception as item_exc:
                    errors.append(f"{raw_p}: {item_exc}")

            verb = "Moved" if move else "Copied"
            rt.log(f"{verb} {len(transferred)} item(s) -> {dest_dir}")
            self._send_json(HTTPStatus.OK, {
                "transferredCount": len(transferred),
                "transferredBytes": total_bytes,
                "results": transferred,
                "errors": errors,
            })

        def _handle_remote_pull(self, body: dict[str, Any]) -> None:
            source_base = str(body.get("sourceBaseUrl", "")).rstrip("/")
            source_token = str(body.get("sourceToken", ""))
            paths = body.get("paths") or []
            dest_dir = rt.config.resolve_safe_path(str(body.get("destinationDir", "")))
            conflict = str(body.get("conflict", "rename")).lower()

            if not source_base or not source_token:
                raise ValueError("sourceBaseUrl and sourceToken are required")
            if not os.path.isdir(dest_dir):
                raise NotADirectoryError(f"Destination is not a directory: {dest_dir}")

            transferred: list[dict[str, Any]] = []
            total_bytes = 0
            errors: list[str] = []

            for raw_p in paths:
                src_path = str(raw_p)
                tmp_path = os.path.join(dest_dir, f".deckvault_pull_{uuid.uuid4().hex}")
                try:
                    stream_url = f"{source_base}/api/stream?path={url_quote(src_path)}"
                    req = urllib.request.Request(stream_url, headers={"X-DeckVault-Token": source_token})
                    target = _resolve_unique_dest(dest_dir, os.path.basename(src_path), conflict)
                    if target is None:
                        continue
                    rt.config.resolve_safe_path(target)

                    written = 0
                    with urllib.request.urlopen(req, timeout=30) as resp, open(tmp_path, "wb") as out:
                        while True:
                            chunk = resp.read(256 * 1024)
                            if not chunk:
                                break
                            out.write(chunk)
                            written += len(chunk)

                    os.replace(tmp_path, target)
                    is_media = 1 if classify_media_type(target) in ("video", "image") else 0
                    rt.indexer.adjust_ancestors(target, written, 1, is_media)
                    total_bytes += written
                    transferred.append({"src": src_path, "dest": target, "sizeBytes": written})
                except Exception as item_exc:
                    if os.path.exists(tmp_path):
                        try:
                            os.remove(tmp_path)
                        except OSError:
                            pass
                    errors.append(f"{src_path}: {item_exc}")

            rt.log(f"Pulled {len(transferred)} remote file(s) -> {dest_dir}")
            self._send_json(HTTPStatus.OK, {
                "transferredCount": len(transferred),
                "transferredBytes": total_bytes,
                "results": transferred,
                "errors": errors,
            })

        def _handle_roots(self) -> None:
            roots_payload = []
            quick_folders = []
            user_profile = str(Path.home())
            for label, sub in [
                ("Desktop", "Desktop"),
                ("Downloads", "Downloads"),
                ("Videos", "Videos"),
                ("Pictures", "Pictures"),
                ("Documents", "Documents"),
            ]:
                p = os.path.join(user_profile, sub)
                if os.path.isdir(p):
                    stats = rt.indexer.get_dir_stats(p)
                    quick_folders.append({
                        "name": label,
                        "path": p,
                        "sizeBytes": stats["size"] if stats else -1,
                        "fileCount": stats["files"] if stats else -1,
                        "mediaCount": stats["media"] if stats else -1,
                    })

            seen_drives: set[str] = set()
            drive_roots: list[str] = []
            for raw_root in rt.config.get_roots():
                norm = os.path.normpath(str(raw_root))
                if os.name == "nt":
                    if len(norm) == 2 and norm[1] == ":":
                        norm += "\\"
                    if not (len(norm) == 3 and norm[1:3] == ":\\" and norm[0].isalpha()):
                        continue
                else:
                    if norm != "/" and not os.path.ismount(norm):
                        continue
                key = norm.lower()
                if key not in seen_drives and os.path.exists(norm):
                    seen_drives.add(key)
                    drive_roots.append(norm)
            if not drive_roots:
                drive_roots = detect_windows_drives()

            for root in drive_roots:
                try:
                    usage = shutil.disk_usage(root)
                    total_b, used_b, free_b = usage.total, usage.used, usage.free
                except OSError:
                    total_b, used_b, free_b = 0, 0, 0
                stats = rt.indexer.get_dir_stats(root)
                label = get_drive_volume_label(root)
                display = f"{root[:2]} ({label})" if label else root[:2]
                roots_payload.append({
                    "name": display,
                    "path": root,
                    "totalBytes": total_b,
                    "usedBytes": used_b,
                    "freeBytes": free_b,
                    "indexedSizeBytes": stats["size"] if stats else -1,
                    "fileCount": stats["files"] if stats else -1,
                    "mediaCount": stats["media"] if stats else -1,
                })

            self._send_json(HTTPStatus.OK, {
                "deviceName": rt.config.data["device_name"],
                "hostId": rt.config.data["host_id"],
                "os": "Windows",
                "ffmpeg": bool(rt.media.ffmpeg),
                "spaceSavedBytes": int(rt.config.data.get("space_saved_bytes", 0)),
                "indexer": rt.indexer.status(),
                "drives": roots_payload,
                "quickFolders": quick_folders,
                "cloudProviders": detect_cloud_storage_providers(rt.config.data),
            })

        def _handle_tree(self, qs: dict[str, list[str]]) -> None:
            raw_path = (qs.get("path") or [""])[0]
            sort_by = (qs.get("sort") or ["size"])[0]
            safe = rt.config.resolve_safe_path(raw_path)
            if not os.path.isdir(safe):
                raise FileNotFoundError(safe)

            parent_stats = rt.indexer.get_dir_stats(safe)
            parent_size = max(1, parent_stats["size"]) if parent_stats else 1
            children = []
            raw_dirs = []
            try:
                with os.scandir(safe) as it:
                    for entry in it:
                        if entry.name in DiskIndexer.SKIP_NAMES:
                            continue
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                raw_dirs.append(entry)
                        except OSError:
                            continue
            except OSError:
                pass

            fast_sub_check = len(raw_dirs) <= 48
            for entry in raw_dirs:
                c_stats = rt.indexer.get_dir_stats(entry.path)
                sz = c_stats["size"] if c_stats else -1
                pct = round((sz / parent_size) * 100.0, 1) if (sz >= 0 and parent_stats) else 0.0
                has_sub = True
                if fast_sub_check:
                    try:
                        with os.scandir(entry.path) as sub_it:
                            has_sub = any(
                                s.is_dir(follow_symlinks=False)
                                for s in sub_it
                                if s.name not in DiskIndexer.SKIP_NAMES
                            )
                    except OSError:
                        has_sub = False
                try:
                    own_mod_ms = int(entry.stat(follow_symlinks=False).st_mtime * 1000)
                except OSError:
                    own_mod_ms = 0
                mod_ms = max(own_mod_ms, int(c_stats.get("latestMtimeMs", 0)) if c_stats else 0)
                children.append({
                    "name": entry.name,
                    "path": entry.path,
                    "sizeBytes": sz,
                    "modifiedMs": mod_ms,
                    "percentOfParent": min(100.0, pct),
                    "fileCount": c_stats["files"] if c_stats else -1,
                    "mediaCount": c_stats["media"] if c_stats else -1,
                    "hasSubfolders": has_sub,
                })

            if sort_by == "name":
                children.sort(key=lambda d: d["name"].lower())
            elif sort_by == "date":
                children.sort(key=lambda d: (-int(d["modifiedMs"]), d["name"].lower()))
            else:
                children.sort(key=lambda d: (-int(d["sizeBytes"]), d["name"].lower()))

            self._send_json(HTTPStatus.OK, {
                "path": safe,
                "sizeBytes": parent_stats["size"] if parent_stats else 0,
                "children": children,
            })

        def _handle_list(self, qs: dict[str, list[str]]) -> None:
            raw_path = (qs.get("path") or [""])[0]
            sort_by = (qs.get("sort") or ["size"])[0]
            order = (qs.get("order") or ["desc"])[0]
            media_filter = (qs.get("filter") or ["all"])[0]
            query = (qs.get("q") or [""])[0].strip().lower()
            recursive = (qs.get("recursive") or ["0"])[0] == "1"

            safe = rt.config.resolve_safe_path(raw_path)
            if not os.path.isdir(safe):
                raise FileNotFoundError(safe)

            dir_stats = rt.indexer.get_dir_stats(safe)
            if dir_stats is None and not rt.indexer.status().get("scanning"):
                rt.indexer.start_background_scan(safe)
            parent_size = max(1, dir_stats["size"]) if dir_stats else 1
            drive_root = os.path.splitdrive(safe)[0] + "\\"
            try:
                usage = shutil.disk_usage(drive_root if os.path.exists(drive_root) else safe)
                disk_free = usage.free
                disk_total = usage.total
            except OSError:
                disk_free = 0
                disk_total = 0

            folders: list[dict[str, Any]] = []
            files: list[dict[str, Any]] = []
            uncached_videos: list[tuple[str, os.stat_result]] = []
            immediate_bytes = 0
            immediate_media = 0
            fast_native_deadline = time.perf_counter() + 0.12

            def _append_file_entry(fpath: str, name: str, st: os.stat_result) -> None:
                nonlocal immediate_bytes, immediate_media
                mtype = classify_media_type(name)
                immediate_bytes += st.st_size
                if mtype in ("video", "image"):
                    immediate_media += 1
                if media_filter == "video" and mtype != "video":
                    return
                if media_filter == "image" and mtype != "image":
                    return
                if media_filter == "audio" and mtype != "audio":
                    return
                if media_filter == "media" and mtype not in ("video", "image"):
                    return
                if media_filter == "large" and st.st_size < 100 * 1024 * 1024:
                    return

                ext_dot = os.path.splitext(name)[1].lower()
                cached_meta = None
                if mtype == "video":
                    cached_meta = rt.cache.get(fpath, st.st_mtime_ns, st.st_size)
                    healthy = (
                        cached_meta is not None
                        and MediaService._is_cached_duration_healthy(ext_dot, st.st_size, int(cached_meta.get("durationMs") or 0))
                    )
                    if not healthy:
                        if len(uncached_videos) < 128:
                            uncached_videos.append((fpath, st))
                        if time.perf_counter() < fast_native_deadline:
                            fast_dur = _fast_native_duration_ms(fpath, st.st_size)
                            if fast_dur > 0:
                                base_m = dict(cached_meta) if cached_meta else {
                                    "width": 0, "height": 0, "fps": 0.0,
                                    "videoCodec": "", "audioCodec": "", "bitrate": 0,
                                }
                                base_m["durationMs"] = fast_dur
                                if not base_m.get("bitrate") and st.st_size > 0:
                                    base_m["bitrate"] = int((st.st_size * 8000) / max(1, fast_dur))
                                cached_meta = base_m

                files.append({
                    "name": name,
                    "path": fpath,
                    "sizeBytes": st.st_size,
                    "modifiedMs": int(st.st_mtime * 1000),
                    "mediaType": mtype,
                    "extension": ext_dot.lstrip("."),
                    "meta": cached_meta,
                })

            try:
                with os.scandir(safe) as it:
                    for entry in it:
                        name = entry.name
                        if name in DiskIndexer.SKIP_NAMES:
                            continue
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                if query and query not in name.lower():
                                    continue
                                c_stats = rt.indexer.get_dir_stats(entry.path)
                                sz = c_stats["size"] if c_stats else -1
                                pct = round((sz / parent_size) * 100.0, 1) if (sz >= 0 and dir_stats) else 0.0
                                try:
                                    own_mod_ms = int(entry.stat(follow_symlinks=False).st_mtime * 1000)
                                except OSError:
                                    own_mod_ms = 0
                                mod_ms = max(own_mod_ms, int(c_stats.get("latestMtimeMs", 0)) if c_stats else 0)
                                folders.append({
                                    "name": name,
                                    "path": entry.path,
                                    "sizeBytes": sz,
                                    "modifiedMs": mod_ms,
                                    "percentOfParent": min(100.0, pct),
                                    "fileCount": c_stats["files"] if c_stats else -1,
                                    "mediaCount": c_stats["media"] if c_stats else -1,
                                })
                            elif not recursive and entry.is_file(follow_symlinks=False):
                                if query and query not in name.lower():
                                    continue
                                st = entry.stat(follow_symlinks=False)
                                _append_file_entry(entry.path, name, st)
                        except OSError:
                            continue

                if recursive:
                    max_files = 5000
                    for root, dirnames, filenames in os.walk(safe):
                        dirnames[:] = [d for d in dirnames if d not in DiskIndexer.SKIP_NAMES]
                        for name in filenames:
                            if name in DiskIndexer.SKIP_NAMES:
                                continue
                            if query and query not in name.lower():
                                continue
                            fpath = os.path.join(root, name)
                            try:
                                st = os.stat(fpath, follow_symlinks=False)
                            except OSError:
                                continue
                            _append_file_entry(fpath, name, st)
                            if len(files) >= max_files:
                                break
                        if len(files) >= max_files:
                            break
            except OSError as exc:
                raise PermissionError(str(exc))

            # Queue uncached video metadata probes strictly asynchronously so folder opens in <10ms
            if uncached_videos and rt.media.ffprobe:
                for vp, vst in uncached_videos:
                    rt.media.queue_background_probe(vp, vst)

            reverse = order != "asc"
            if sort_by == "date":
                folders.sort(
                    key=lambda d: (int(d.get("modifiedMs", 0)), d["name"].lower()),
                    reverse=reverse,
                )
            elif sort_by == "size":
                folders.sort(
                    key=lambda d: (int(d.get("sizeBytes", -1)), d["name"].lower()),
                    reverse=reverse,
                )
            else:
                folders.sort(key=lambda d: d["name"].lower(), reverse=(reverse if sort_by == "name" else False))

            if sort_by == "name":
                files.sort(key=lambda f: f["name"].lower(), reverse=reverse)
            elif sort_by == "date":
                files.sort(key=lambda f: f["modifiedMs"], reverse=reverse)
            elif sort_by == "duration":
                files.sort(
                    key=lambda f: (f["meta"]["durationMs"] if f["meta"] else 0, f["sizeBytes"]),
                    reverse=reverse,
                )
            elif sort_by == "type":
                files.sort(key=lambda f: (f["mediaType"], f["name"].lower()), reverse=reverse)
            else:
                files.sort(key=lambda f: (f["sizeBytes"], f["name"].lower()), reverse=reverse)

            parent_dir = os.path.dirname(safe.rstrip("\\"))
            if len(parent_dir) == 2 and parent_dir[1] == ":":
                parent_dir += "\\"
            if parent_dir == safe or len(safe) <= 3:
                parent_dir = ""

            self._send_json(HTTPStatus.OK, {
                "path": safe,
                "name": os.path.basename(safe.rstrip("\\")) or safe,
                "parentPath": parent_dir,
                "totalSizeBytes": dir_stats["size"] if dir_stats else immediate_bytes,
                "fileCount": dir_stats["files"] if dir_stats else len(files),
                "mediaCount": dir_stats["media"] if dir_stats else immediate_media,
                "diskFreeBytes": disk_free,
                "diskTotalBytes": disk_total,
                "indexer": rt.indexer.status(),
                "folders": folders,
                "files": files,
            })

        @staticmethod
        def _enrich_video_items_fast(items: list[dict[str, Any]], budget_sec: float = 0.08) -> None:
            deadline = time.perf_counter() + budget_sec
            for it in items:
                if time.perf_counter() >= deadline:
                    break
                if it.get("mediaType") != "video":
                    continue
                m = it.get("meta")
                ext_dot = "." + str(it.get("extension") or "").lower().lstrip(".")
                sz = int(it.get("sizeBytes") or 0)
                if m is not None and MediaService._is_cached_duration_healthy(ext_dot, sz, int(m.get("durationMs") or 0)):
                    continue
                fdur = _fast_native_duration_ms(str(it.get("path") or ""), sz)
                if fdur > 0:
                    nm = dict(m) if isinstance(m, dict) else {
                        "width": 0, "height": 0, "fps": 0.0,
                        "videoCodec": "", "audioCodec": "", "bitrate": 0,
                    }
                    nm["durationMs"] = fdur
                    if not nm.get("bitrate") and sz > 0:
                        nm["bitrate"] = int((sz * 8000) / max(1, fdur))
                    it["meta"] = nm

        def _handle_search(self, qs: dict[str, list[str]]) -> None:
            raw_path = (qs.get("path") or [""])[0]
            q = (qs.get("q") or [""])[0].strip().lower()
            if not q:
                self._send_json(HTTPStatus.OK, {"files": []})
                return
            safe = rt.config.resolve_safe_path(raw_path)
            matches: list[dict[str, Any]] = []
            for root_dir, _dirs, filenames in os.walk(safe):
                if any(skip in root_dir for skip in DiskIndexer.SKIP_NAMES):
                    continue
                for fn in filenames:
                    if q in fn.lower():
                        full = os.path.join(root_dir, fn)
                        try:
                            st = os.stat(full)
                            mtype = classify_media_type(fn)
                            matches.append({
                                "name": fn,
                                "path": full,
                                "sizeBytes": st.st_size,
                                "modifiedMs": int(st.st_mtime * 1000),
                                "mediaType": mtype,
                                "extension": os.path.splitext(fn)[1].lower().lstrip("."),
                                "meta": rt.cache.get(full, st.st_mtime_ns, st.st_size) if mtype == "video" else None,
                            })
                            if len(matches) >= 120:
                                break
                        except OSError:
                            continue
                if len(matches) >= 120:
                    break
            matches.sort(key=lambda x: x["sizeBytes"], reverse=True)
            self._enrich_video_items_fast(matches)
            self._send_json(HTTPStatus.OK, {"files": matches})

        def _handle_largest(self, qs: dict[str, list[str]]) -> None:
            raw_path = (qs.get("path") or [""])[0]
            limit = max(10, min(200, int((qs.get("limit") or ["60"])[0])))
            media_filter = (qs.get("filter") or ["all"])[0]
            safe = rt.config.resolve_safe_path(raw_path)

            heap: list[tuple[int, int, dict[str, Any]]] = []
            seq = 0
            import heapq
            for root_dir, dirs, filenames in os.walk(safe):
                dirs[:] = [d for d in dirs if d not in DiskIndexer.SKIP_NAMES]
                for fn in filenames:
                    mtype = classify_media_type(fn)
                    if media_filter == "video" and mtype != "video":
                        continue
                    if media_filter == "media" and mtype not in ("video", "image"):
                        continue
                    full = os.path.join(root_dir, fn)
                    try:
                        st = os.stat(full, follow_symlinks=False)
                        item = {
                            "name": fn,
                            "path": full,
                            "sizeBytes": st.st_size,
                            "modifiedMs": int(st.st_mtime * 1000),
                            "mediaType": mtype,
                            "extension": os.path.splitext(fn)[1].lower().lstrip("."),
                            "meta": rt.cache.get(full, st.st_mtime_ns, st.st_size) if mtype == "video" else None,
                        }
                        seq += 1
                        if len(heap) < limit:
                            heapq.heappush(heap, (st.st_size, seq, item))
                        elif st.st_size > heap[0][0]:
                            heapq.heapreplace(heap, (st.st_size, seq, item))
                    except OSError:
                        continue

            items = [entry[2] for entry in sorted(heap, key=lambda x: x[0], reverse=True)]
            self._enrich_video_items_fast(items)
            self._send_json(HTTPStatus.OK, {"path": safe, "files": items})

        def _handle_global_search(self, qs: dict[str, list[str]]) -> None:
            query = (qs.get("q") or [""])[0].strip().lower()
            media_filter = (qs.get("filter") or ["all"])[0]
            raw_root = (qs.get("root") or [""])[0].strip()
            limit = max(20, min(300, int((qs.get("limit") or ["120"])[0] or "120")))
            min_mb = max(0.0, float((qs.get("minSizeMb") or ["0"])[0] or "0"))
            min_bytes = int(min_mb * 1024 * 1024)
            tokens = [t for t in query.split() if t]

            if raw_root:
                scan_roots = [rt.config.resolve_safe_path(raw_root)]
            else:
                scan_roots = []
                seen_r: set[str] = set()
                home = Path.home()
                for sub in ("Downloads", "Videos", "Pictures", "Desktop", "Documents", "Music"):
                    p = str(home / sub)
                    if os.path.isdir(p) and p.lower() not in seen_r:
                        seen_r.add(p.lower())
                        scan_roots.append(p)
                for r in rt.config.get_roots():
                    nr = os.path.normpath(r)
                    if os.path.isdir(nr) and nr.lower() not in seen_r:
                        seen_r.add(nr.lower())
                        scan_roots.append(nr)

            files_out: list[dict[str, Any]] = []
            folders_out: list[dict[str, Any]] = []
            seen_files: set[str] = set()
            seen_folders: set[str] = set()
            deadline = time.monotonic() + 7.5
            truncated = False

            for root in scan_roots:
                if time.monotonic() > deadline or len(files_out) >= limit:
                    truncated = True
                    break
                for root_dir, dirs, filenames in os.walk(root):
                    if time.monotonic() > deadline or len(files_out) >= limit:
                        truncated = True
                        break
                    dirs[:] = [d for d in dirs if d not in DiskIndexer.SKIP_NAMES and not d.startswith(".")]
                    if tokens and len(folders_out) < 40:
                        for dn in dirs:
                            dnl = dn.lower()
                            if all(tok in dnl for tok in tokens):
                                dp = os.path.join(root_dir, dn)
                                if dp.lower() not in seen_folders:
                                    seen_folders.add(dp.lower())
                                    st_d = rt.indexer.get_dir_stats(dp)
                                    folders_out.append({
                                        "name": dn,
                                        "path": dp,
                                        "sizeBytes": st_d["size"] if st_d else -1,
                                        "fileCount": st_d["files"] if st_d else -1,
                                        "mediaCount": st_d["media"] if st_d else -1,
                                    })
                    for fn in filenames:
                        fnl = fn.lower()
                        if tokens and not all(tok in fnl for tok in tokens):
                            continue
                        mtype = classify_media_type(fn)
                        if media_filter == "video" and mtype != "video":
                            continue
                        if media_filter == "image" and mtype != "image":
                            continue
                        if media_filter == "audio" and mtype != "audio":
                            continue
                        if media_filter == "media" and mtype not in ("video", "image"):
                            continue
                        full = os.path.join(root_dir, fn)
                        if full.lower() in seen_files:
                            continue
                        try:
                            st = os.stat(full, follow_symlinks=False)
                        except OSError:
                            continue
                        if min_bytes > 0 and st.st_size < min_bytes:
                            continue
                        seen_files.add(full.lower())
                        files_out.append({
                            "name": fn,
                            "path": full,
                            "sizeBytes": st.st_size,
                            "modifiedMs": int(st.st_mtime * 1000),
                            "mediaType": mtype,
                            "extension": os.path.splitext(fn)[1].lower().lstrip("."),
                            "meta": rt.cache.get(full, st.st_mtime_ns, st.st_size) if mtype == "video" else None,
                        })
                        if len(files_out) >= limit:
                            truncated = True
                            break

            files_out.sort(key=lambda x: x["sizeBytes"], reverse=True)
            self._enrich_video_items_fast(files_out)
            self._send_json(HTTPStatus.OK, {
                "query": query,
                "rootsScanned": scan_roots,
                "folders": folders_out,
                "files": files_out,
                "truncated": truncated,
            })

        @staticmethod
        def _extract_organize_prefix(filename: str) -> str:
            stem = os.path.splitext(filename)[0].strip()
            # Strip trailing date/time stamps or numeric suffixes (e.g. _2026-12-10_21-32-40_043 or -01)
            cleaned = re.sub(r"([_\-\s]+(20\d{2}|19\d{2})[_\-\d]+.*|[_\-\s]+part\s*\d+|[_\-\s]+\d{2,})$", "", stem, flags=re.IGNORECASE).strip(" _-.")
            if not cleaned:
                cleaned = stem
            parts = [p for p in re.split(r"[\s_\-]+", cleaned) if p]
            if len(parts) >= 2:
                candidate = "_".join(parts[:3]) if len(parts[0]) <= 4 and len(parts) >= 3 else "_".join(parts[:2])
                if len(parts) == 3 and not parts[2].isdigit() and len(candidate) < 20:
                    candidate = "_".join(parts)
            elif parts:
                candidate = parts[0]
            else:
                candidate = "Misc"
            candidate = re.sub(r'[<>:"/\\|?*]+', "_", candidate).strip(" ._-")
            return candidate[:48] if candidate else "Misc"

        def _handle_organize_preview(self, body: dict[str, Any]) -> None:
            raw_path = str(body.get("path", "") or "")
            strategy = str(body.get("strategy", "prefix") or "prefix").lower()
            safe = rt.config.resolve_safe_path(raw_path)
            if not os.path.isdir(safe):
                raise NotADirectoryError(safe)

            buckets: dict[str, list[dict[str, Any]]] = {}
            with os.scandir(safe) as it:
                for entry in it:
                    if not entry.is_file(follow_symlinks=False):
                        continue
                    try:
                        st = entry.stat(follow_symlinks=False)
                    except OSError:
                        continue
                    mtype = classify_media_type(entry.name)
                    if strategy == "date":
                        key = time.strftime("%Y-%m", time.localtime(st.st_mtime))
                    elif strategy == "type":
                        ext = os.path.splitext(entry.name)[1].lower()
                        if mtype == "video":
                            key = "Videos"
                        elif mtype == "image":
                            key = "Photos"
                        elif mtype == "audio":
                            key = "Audio"
                        elif ext in (".zip", ".rar", ".7z", ".tar", ".gz"):
                            key = "Archives"
                        else:
                            key = "Documents"
                    else:
                        key = self._extract_organize_prefix(entry.name)
                    buckets.setdefault(key, []).append({
                        "name": entry.name,
                        "path": entry.path,
                        "sizeBytes": st.st_size,
                        "mediaType": mtype,
                    })

            groups: list[dict[str, Any]] = []
            for folder_name, items in buckets.items():
                if strategy == "prefix" and len(items) < 2:
                    continue
                if len(items) == 0:
                    continue
                total_b = sum(i["sizeBytes"] for i in items)
                groups.append({
                    "folderName": folder_name,
                    "count": len(items),
                    "totalBytes": total_b,
                    "files": sorted(items, key=lambda x: x["name"].lower()),
                })
            groups.sort(key=lambda g: (g["count"], g["totalBytes"]), reverse=True)
            self._send_json(HTTPStatus.OK, {"path": safe, "strategy": strategy, "groups": groups})

        def _handle_organize_apply(self, body: dict[str, Any]) -> None:
            raw_path = str(body.get("path", "") or "")
            safe = rt.config.resolve_safe_path(raw_path)
            if not os.path.isdir(safe):
                raise NotADirectoryError(safe)
            groups = body.get("groups") or []
            moved_total = 0
            created_folders: list[str] = []
            for grp in groups:
                fname = re.sub(r'[<>:"/\\|?*]+', "_", str(grp.get("folderName", "") or "").strip()).strip(" .")
                if not fname or fname in (".", ".."):
                    continue
                dest_dir = os.path.join(safe, fname)
                rt.config.resolve_safe_path(dest_dir)
                os.makedirs(dest_dir, exist_ok=True)
                created_folders.append(fname)
                for p in (grp.get("paths") or []):
                    try:
                        sp = rt.config.resolve_safe_path(str(p))
                        if not os.path.isfile(sp):
                            continue
                        target = _resolve_unique_dest(dest_dir, os.path.basename(sp), "rename")
                        if target:
                            sz = os.path.getsize(sp)
                            shutil.move(sp, target)
                            rt.indexer.adjust_ancestors(sp, -sz, -1, -1 if classify_media_type(sp) in ("video", "image") else 0)
                            rt.indexer.adjust_ancestors(target, sz, 1, 1 if classify_media_type(target) in ("video", "image") else 0)
                            moved_total += 1
                    except Exception:
                        continue
            self._send_json(HTTPStatus.OK, {"ok": True, "movedCount": moved_total, "foldersCreated": created_folders})

        _SCAN_SKIP_DIRS = {
            "windows", "program files", "program files (x86)", "programdata",
            "appdata", "$recycle.bin", "system volume information", "recovery",
            "perflogs", "msocache", "node_modules", ".git", "venv", ".venv",
            "__pycache__", "site-packages", "windowsapps",
        }

        def _get_scan_roots(self, raw_path: str) -> list[str]:
            if raw_path:
                return [rt.config.resolve_safe_path(raw_path)]
            scan_roots: list[str] = []
            seen_r: set[str] = set()
            home = Path.home()
            for sub in ("Downloads", "Videos", "Pictures", "Desktop", "Documents"):
                p = str(home / sub)
                if os.path.isdir(p) and p.lower() not in seen_r:
                    seen_r.add(p.lower())
                    scan_roots.append(p)
            for r in rt.config.get_roots():
                nr = os.path.normpath(r)
                if os.path.isdir(nr) and nr.lower() not in seen_r:
                    seen_r.add(nr.lower())
                    scan_roots.append(nr)
            return scan_roots

        @staticmethod
        def _fast_content_sig(file_path: str, sz: int) -> str:
            h = hashlib.sha256()
            h.update(str(sz).encode("ascii"))
            chunk = 262144  # 256 KB head + mid + tail (or full file <= 4 MB)
            with open(file_path, "rb") as fh:
                if sz <= 4 * 1024 * 1024:
                    while True:
                        buf = fh.read(chunk)
                        if not buf:
                            break
                        h.update(buf)
                else:
                    h.update(fh.read(chunk))
                    mid_off = max(0, (sz // 2) - (chunk // 2))
                    fh.seek(mid_off)
                    h.update(fh.read(chunk))
                    fh.seek(max(0, sz - chunk))
                    h.update(fh.read(chunk))
            return h.hexdigest()

        def _handle_scan_media_folders(self, qs: dict[str, list[str]]) -> None:
            raw_path = (qs.get("path") or [""])[0].strip()
            raw_limit = int((qs.get("limit") or ["0"])[0] or "0")
            limit = 0 if raw_limit <= 0 else max(20, raw_limit)
            min_media = max(1, int((qs.get("minMedia") or ["1"])[0] or "1"))

            scan_roots = self._get_scan_roots(raw_path)
            folders_out: list[dict[str, Any]] = []
            seen_dirs: set[str] = set()
            deadline = time.monotonic() + 120.0
            truncated = False
            scanned_dirs = 0

            queue: deque[str] = deque()
            for r in scan_roots:
                nr = os.path.normpath(r)
                if nr.lower() not in seen_dirs:
                    seen_dirs.add(nr.lower())
                    queue.append(nr)

            while queue:
                if time.monotonic() > deadline or (limit > 0 and len(folders_out) >= limit):
                    truncated = True
                    break
                root_dir = queue.popleft()
                scanned_dirs += 1
                try:
                    with os.scandir(root_dir) as it:
                        entries = list(it)
                except OSError:
                    continue

                v_cnt = 0
                i_cnt = 0
                m_bytes = 0
                samples: list[str] = []
                media_paths: list[str] = []
                media_items: list[dict[str, Any]] = []

                for entry in entries:
                    name = entry.name
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            nl = name.lower()
                            if name in DiskIndexer.SKIP_NAMES or nl in self._SCAN_SKIP_DIRS or name.startswith("."):
                                continue
                            sub_path = entry.path
                            if sub_path.lower() not in seen_dirs:
                                seen_dirs.add(sub_path.lower())
                                queue.append(sub_path)
                            continue
                        if not entry.is_file(follow_symlinks=False):
                            continue
                    except OSError:
                        continue

                    mt = classify_media_type(name)
                    if mt not in ("video", "image"):
                        continue
                    try:
                        st = entry.stat(follow_symlinks=False)
                        sz = st.st_size
                        mod_ms = int(st.st_mtime_ns // 1_000_000)
                    except OSError:
                        continue
                    full = entry.path
                    if mt == "video":
                        v_cnt += 1
                    else:
                        i_cnt += 1
                    m_bytes += sz
                    media_paths.append(full)
                    media_items.append({
                        "name": name,
                        "path": full,
                        "sizeBytes": sz,
                        "modifiedMs": mod_ms,
                        "mediaType": mt,
                    })
                    if len(samples) < 3:
                        samples.append(name)

                if (v_cnt + i_cnt) >= min_media:
                    folders_out.append({
                        "name": os.path.basename(root_dir.rstrip("\\/")) or root_dir,
                        "path": root_dir,
                        "videoCount": v_cnt,
                        "imageCount": i_cnt,
                        "mediaCount": v_cnt + i_cnt,
                        "mediaBytes": m_bytes,
                        "samples": samples,
                        "mediaPaths": media_paths,
                        "mediaItems": media_items,
                    })

            folders_out.sort(key=lambda x: (x["mediaBytes"], x["mediaCount"]), reverse=True)
            self._send_json(HTTPStatus.OK, {
                "path": raw_path,
                "folders": folders_out,
                "truncated": truncated,
                "scannedDirs": scanned_dirs,
            })

        def _handle_scan_duplicates(self, qs: dict[str, list[str]]) -> None:
            raw_path = (qs.get("path") or [""])[0].strip()
            match_by = (qs.get("matchBy") or ["exact"])[0].strip().lower()
            if match_by not in ("exact", "name_size", "name"):
                match_by = "exact"

            scan_roots = self._get_scan_roots(raw_path)
            seen_dirs: set[str] = set()
            deadline = time.monotonic() + 120.0
            truncated = False
            buckets: dict[Any, list[dict[str, Any]]] = {}

            q: deque[str] = deque()
            for r in scan_roots:
                nr = os.path.normpath(r)
                if nr.lower() not in seen_dirs:
                    seen_dirs.add(nr.lower())
                    q.append(nr)

            while q:
                if time.monotonic() > deadline:
                    truncated = True
                    break
                cur = q.popleft()
                try:
                    with os.scandir(cur) as it:
                        entries = list(it)
                except OSError:
                    continue

                for entry in entries:
                    name = entry.name
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            nl = name.lower()
                            if name in DiskIndexer.SKIP_NAMES or nl in self._SCAN_SKIP_DIRS or name.startswith("."):
                                continue
                            sub = entry.path
                            if sub.lower() not in seen_dirs:
                                seen_dirs.add(sub.lower())
                                q.append(sub)
                            continue
                        if not entry.is_file(follow_symlinks=False):
                            continue
                    except OSError:
                        continue

                    mt = classify_media_type(name)
                    if mt not in ("video", "image"):
                        continue
                    try:
                        st = entry.stat(follow_symlinks=False)
                        sz = st.st_size
                        if sz <= 0:
                            continue
                        mod_ms = int(st.st_mtime_ns // 1_000_000)
                    except OSError:
                        continue

                    rec = {
                        "name": name,
                        "path": entry.path,
                        "folder": cur,
                        "sizeBytes": sz,
                        "modifiedMs": mod_ms,
                        "mediaType": mt,
                    }
                    if match_by == "name":
                        key: Any = name.lower()
                    elif match_by == "name_size":
                        key = (name.lower(), sz)
                    else:
                        key = sz
                    buckets.setdefault(key, []).append(rec)

            groups_out: list[dict[str, Any]] = []
            for key, items in buckets.items():
                if len(items) < 2:
                    continue
                if match_by == "exact":
                    by_sig: dict[str, list[dict[str, Any]]] = {}
                    for it in items:
                        if time.monotonic() > deadline:
                            truncated = True
                            break
                        try:
                            sig = self._fast_content_sig(it["path"], it["sizeBytes"])
                        except OSError:
                            continue
                        by_sig.setdefault(sig, []).append(it)
                    for sig, sub_items in by_sig.items():
                        if len(sub_items) < 2:
                            continue
                        sub_items.sort(key=lambda x: (x["modifiedMs"], x["path"]))
                        sz = sub_items[0]["sizeBytes"]
                        wasted = sz * (len(sub_items) - 1)
                        groups_out.append({
                            "id": sig[:16],
                            "matchType": "Exact Content",
                            "sizeBytes": sz,
                            "wastedBytes": wasted,
                            "count": len(sub_items),
                            "name": sub_items[0]["name"],
                            "mediaType": sub_items[0]["mediaType"],
                            "files": sub_items,
                        })
                else:
                    items.sort(key=lambda x: (-x["sizeBytes"], x["modifiedMs"], x["path"]))
                    wasted = sum(x["sizeBytes"] for x in items[1:])
                    groups_out.append({
                        "id": str(abs(hash(key))),
                        "matchType": "Same Name + Size" if match_by == "name_size" else "Same Name",
                        "sizeBytes": items[0]["sizeBytes"],
                        "wastedBytes": wasted,
                        "count": len(items),
                        "name": items[0]["name"],
                        "mediaType": items[0]["mediaType"],
                        "files": items,
                    })

            groups_out.sort(key=lambda g: (g["wastedBytes"], g["count"]), reverse=True)
            total_extra = sum(max(0, g["count"] - 1) for g in groups_out)
            total_wasted = sum(g["wastedBytes"] for g in groups_out)
            self._send_json(HTTPStatus.OK, {
                "path": raw_path,
                "matchBy": match_by,
                "groups": groups_out,
                "totalGroups": len(groups_out),
                "totalExtraFiles": total_extra,
                "totalWastedBytes": total_wasted,
                "truncated": truncated,
            })

        def _handle_gallery(self, qs: dict[str, list[str]]) -> None:
            raw_path = (qs.get("path") or [""])[0].strip()
            sort_by = (qs.get("sort") or ["date"])[0]
            order = (qs.get("order") or ["desc"])[0]
            media_filter = (qs.get("filter") or ["all"])[0]
            query = (qs.get("q") or [""])[0].strip().lower()
            limit = max(50, min(5000, int((qs.get("limit") or ["1500"])[0] or "1500")))

            if raw_path:
                scan_roots = [rt.config.resolve_safe_path(raw_path)]
            else:
                candidates: list[str] = []
                home = Path.home()
                for sub in ("Desktop", "Downloads", "Videos", "Pictures", "Documents", "Music"):
                    p = home / sub
                    if p.is_dir():
                        candidates.append(str(p))
                for prov in (rt.config.data.get("cloud_providers", []) or []):
                    cp = str((prov or {}).get("path", "")).strip()
                    if cp and os.path.isdir(cp):
                        candidates.append(cp)
                gd_dir = str(rt.config.data.get("gdrive_backup_dir", "") or "").strip()
                if gd_dir and os.path.isdir(gd_dir):
                    candidates.append(gd_dir)
                sys_drive = os.path.splitdrive(os.environ.get("SystemRoot", "C:\\Windows"))[0].lower()
                for root in rt.config.get_roots():
                    norm_r = os.path.abspath(root)
                    if os.name == "nt":
                        drv = os.path.splitdrive(norm_r)[0].lower()
                        if drv == sys_drive and len(norm_r) <= 3:
                            continue
                    if os.path.isdir(norm_r):
                        candidates.append(norm_r)
                # Deduplicate and skip child paths if a parent is already included
                normed = sorted({os.path.abspath(c) for c in candidates}, key=lambda x: len(x))
                scan_roots = []
                for cand in normed:
                    cl = cand.lower()
                    if not any(
                        os.path.commonpath([cl, prev.lower()]) == prev.lower()
                        for prev in scan_roots
                        if os.path.splitdrive(cl)[0] == os.path.splitdrive(prev.lower())[0]
                    ):
                        scan_roots.append(cand)

            skip_dirs = set(DiskIndexer.SKIP_NAMES) | {
                "Windows", "Program Files", "Program Files (x86)", "ProgramData",
                "AppData", "$Recycle.Bin", "System Volume Information", "node_modules", ".git",
            }
            skip_dirs_l = {s.lower() for s in skip_dirs}

            import heapq
            deadline = time.monotonic() + 4.5
            max_scanned = 60_000
            scanned = 0
            seq = 0
            total_bytes = 0
            media_count = 0
            reverse = order != "asc"
            use_heap = sort_by in ("date", "size")
            heap: list[tuple[Any, int, dict[str, Any]]] = []
            collected: list[dict[str, Any]] = []
            uncached_videos: list[tuple[str, os.stat_result]] = []

            for scan_root in scan_roots:
                if time.monotonic() >= deadline or scanned >= max_scanned:
                    break
                for root_dir, dirs, filenames in os.walk(scan_root):
                    dirs[:] = [d for d in dirs if d.lower() not in skip_dirs_l and not d.startswith(".")]
                    if time.monotonic() >= deadline or scanned >= max_scanned:
                        break
                    for fn in filenames:
                        if fn in DiskIndexer.SKIP_NAMES or fn.startswith("."):
                            continue
                        scanned += 1
                        if query and query not in fn.lower():
                            if scanned >= max_scanned or time.monotonic() >= deadline:
                                break
                            continue
                        mtype = classify_media_type(fn)
                        if media_filter == "video" and mtype != "video":
                            continue
                        if media_filter == "image" and mtype != "image":
                            continue
                        if media_filter == "audio" and mtype != "audio":
                            continue
                        if media_filter == "media" and mtype not in ("video", "image"):
                            continue
                        full = os.path.join(root_dir, fn)
                        try:
                            st = os.stat(full, follow_symlinks=False)
                        except OSError:
                            continue
                        if media_filter == "large" and st.st_size < 100 * 1024 * 1024:
                            continue
                        total_bytes += st.st_size
                        if mtype in ("video", "image"):
                            media_count += 1
                        cached_meta = None
                        if mtype == "video":
                            cached_meta = rt.cache.get(full, st.st_mtime_ns, st.st_size)
                            if cached_meta is None and len(uncached_videos) < 128:
                                uncached_videos.append((full, st))
                        item = {
                            "name": fn,
                            "path": full,
                            "sizeBytes": st.st_size,
                            "modifiedMs": int(st.st_mtime * 1000),
                            "mediaType": mtype,
                            "extension": os.path.splitext(fn)[1].lower().lstrip("."),
                            "meta": cached_meta,
                        }
                        if use_heap:
                            metric = item["modifiedMs"] if sort_by == "date" else item["sizeBytes"]
                            heap_key = metric if reverse else -metric
                            seq += 1
                            if len(heap) < limit:
                                heapq.heappush(heap, (heap_key, seq, item))
                            elif heap_key > heap[0][0]:
                                heapq.heapreplace(heap, (heap_key, seq, item))
                        else:
                            collected.append(item)
                        if scanned >= max_scanned or time.monotonic() >= deadline:
                            break

            if uncached_videos and rt.media.ffprobe:
                for vp, vst in uncached_videos:
                    rt.media.queue_background_probe(vp, vst)

            if use_heap:
                items = [entry[2] for entry in sorted(heap, key=lambda x: x[0], reverse=True)]
            else:
                if sort_by == "name":
                    collected.sort(key=lambda f: f["name"].lower(), reverse=reverse)
                elif sort_by == "duration":
                    collected.sort(
                        key=lambda f: (f["meta"]["durationMs"] if f["meta"] else 0, f["sizeBytes"]),
                        reverse=reverse,
                    )
                elif sort_by == "type":
                    collected.sort(key=lambda f: (f["mediaType"], f["name"].lower()), reverse=reverse)
                else:
                    collected.sort(key=lambda f: f["modifiedMs"], reverse=reverse)
                items = collected[:limit]

            self._enrich_video_items_fast(items)
            self._send_json(HTTPStatus.OK, {
                "path": "__gallery__",
                "name": "All Files Gallery",
                "parentPath": "",
                "totalSizeBytes": total_bytes,
                "fileCount": len(items),
                "mediaCount": media_count,
                "diskFreeBytes": 0,
                "diskTotalBytes": 0,
                "indexer": rt.indexer.status(),
                "folders": [],
                "files": items,
            })

    return DeckVaultHandler


def start_udp_discovery(rt: CompanionRuntime) -> None:
    """Listen on UDP broadcast port and reply with host metadata for LAN auto-discovery."""
    udp_port = int(rt.config.data.get("udp_port", DEFAULT_UDP_PORT))
    http_port = int(rt.config.data.get("http_port", DEFAULT_HTTP_PORT))

    def loop() -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind(("", udp_port))
        while True:
            try:
                data, addr = sock.recvfrom(1024)
                if data.strip() == DISCOVERY_MAGIC:
                    ips = get_local_ipv4_addresses()
                    # Calculate total free bytes across roots
                    free_sum = 0
                    total_sum = 0
                    for root in rt.config.get_roots():
                        try:
                            u = shutil.disk_usage(root)
                            free_sum += u.free
                            total_sum += u.total
                        except OSError:
                            pass
                    reply = json.dumps({
                        "service": "DeckVault",
                        "version": APP_VERSION,
                        "hostId": rt.config.data["host_id"],
                        "deviceName": rt.config.data["device_name"],
                        "port": http_port,
                        "ips": ips,
                        "freeBytes": free_sum,
                        "totalBytes": total_sum,
                        "ffmpeg": bool(rt.media.ffmpeg),
                    }).encode("utf-8")
                    sock.sendto(reply, addr)
            except OSError:
                time.sleep(0.5)

    threading.Thread(target=loop, daemon=True, name="DeckVaultUDP").start()


def _set_app_user_model_id() -> None:
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("DeckVault.App.1")
        except Exception:
            pass


def _resolve_icon_path() -> str | None:
    candidates = [
        Path(getattr(sys, "_MEIPASS", APP_DIR)) / "deckvault.ico",
        APP_DIR / "deckvault.ico",
        Path(r"C:\DeckVault\companion\deckvault.ico"),
        Path(r"C:\DeckVault\app\deckvault.ico"),
    ]
    for p in candidates:
        if p.is_file():
            return str(p)
    return None


def _copy_text_win32(text: str) -> None:
    if os.name != "nt":
        return
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        CF_UNICODETEXT = 13
        GMEM_MOVEABLE = 0x0002
        data = text.encode("utf-16-le") + b"\x00\x00"
        h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
        if not h_mem:
            return
        ptr = kernel32.GlobalLock(h_mem)
        ctypes.memmove(ptr, data, len(data))
        kernel32.GlobalUnlock(h_mem)
        if user32.OpenClipboard(None):
            user32.EmptyClipboard()
            user32.SetClipboardData(CF_UNICODETEXT, h_mem)
            user32.CloseClipboard()
    except Exception:
        pass


def _get_current_desktop_name() -> str:
    """Return the name of the calling thread's Windows desktop (e.g. 'Default' vs sandbox 'exebox-...')."""
    if os.name != "nt":
        return "Default"
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        hdesk = user32.GetThreadDesktop(kernel32.GetCurrentThreadId())
        buf = ctypes.create_unicode_buffer(256)
        user32.GetUserObjectInformationW(hdesk, 2, buf, 512, None)
        return (buf.value or "Default").strip()
    except Exception:
        return "Default"


def _find_deckvault_window() -> int:
    """Return HWND of the visible WinForms/WebView DeckVault Desktop window, or 0."""
    if os.name != "nt":
        return 0
    try:
        user32 = ctypes.windll.user32
        found = [0]
        EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def cb(hwnd: Any, lp: Any) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            tbuf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, tbuf, 256)
            if tbuf.value == "DeckVault":
                cbuf = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(hwnd, cbuf, 256)
                if "WindowsForms" in cbuf.value:
                    found[0] = int(hwnd)
                    return False
            return True

        user32.EnumWindows(EnumWindowsProc(cb), 0)
        return found[0]
    except Exception:
        return 0


def _focus_existing_desktop_window() -> bool:
    """Find an already-open DeckVault window and bring it to foreground cleanly."""
    hwnd = _find_deckvault_window()
    if not hwnd:
        return False
    try:
        user32 = ctypes.windll.user32
        SW_RESTORE = 9
        SWP_NOMOVE_NOSIZE = 0x0002 | 0x0001
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, SW_RESTORE)
        else:
            user32.ShowWindow(hwnd, 5)
        user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, SWP_NOMOVE_NOSIZE)
        user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, SWP_NOMOVE_NOSIZE)
        user32.BringWindowToTop(hwnd)
        user32.SetForegroundWindow(hwnd)
        return True
    except Exception:
        return False


def _acquire_win32_mutex(name: str):
    """Acquire a named Windows mutex; return (handle, already_held)."""
    if os.name != "nt":
        return None, False
    handle = ctypes.windll.kernel32.CreateMutexW(None, False, name)
    ERROR_ALREADY_EXISTS = 183
    already = (ctypes.windll.kernel32.GetLastError() == ERROR_ALREADY_EXISTS)
    return handle, already


def _kill_pids_and_children_win32(root_pids: set[int], exclude_pids: set[int]) -> None:
    if os.name != "nt" or not root_pids:
        return
    try:
        k32 = ctypes.windll.kernel32
        snap = k32.CreateToolhelp32Snapshot(2, 0)
        if snap == -1:
            return

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [
                ("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
                ("th32ProcessID", wintypes.DWORD), ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
                ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG),
                ("dwFlags", wintypes.DWORD), ("szExeFile", wintypes.WCHAR * 260),
            ]

        pe = PROCESSENTRY32W()
        pe.dwSize = ctypes.sizeof(pe)
        procs: list[tuple[int, int, str]] = []
        if k32.Process32FirstW(snap, ctypes.byref(pe)):
            while True:
                procs.append((int(pe.th32ProcessID), int(pe.th32ParentProcessID), pe.szExeFile.lower()))
                if not k32.Process32NextW(snap, ctypes.byref(pe)):
                    break
        k32.CloseHandle(snap)

        to_kill = set(root_pids) - exclude_pids
        changed = True
        while changed:
            changed = False
            for pid, ppid, _name in procs:
                if ppid in to_kill and pid not in to_kill and pid not in exclude_pids:
                    to_kill.add(pid)
                    changed = True

        for pid in to_kill:
            h = k32.OpenProcess(1, False, pid)
            if h:
                k32.TerminateProcess(h, 0)
                k32.CloseHandle(h)
    except Exception:
        pass


def _kill_zombie_window_processes(exclude_pid: int = 0) -> None:
    """Terminate lingering windowless '--window' processes and their WebView2 children."""
    if os.name != "nt":
        return
    exclude = {os.getpid(), int(exclude_pid)}
    win_pid_file = CONFIG_DIR / "window.pid"
    roots: set[int] = set()
    if win_pid_file.is_file():
        try:
            old_pid = int(win_pid_file.read_text(encoding="utf-8").strip() or "0")
            if old_pid > 0 and old_pid not in exclude:
                roots.add(old_pid)
        except Exception:
            pass
        try:
            win_pid_file.unlink()
        except OSError:
            pass
    if roots:
        _kill_pids_and_children_win32(roots, exclude)
        return
    try:
        ps_cmd = (
            f"Get-CimInstance Win32_Process -Filter \"Name='DeckVault.exe' OR Name='python.exe' OR Name='pythonw.exe'\" "
            f"| Where-Object {{ $_.CommandLine -like '*--window*' -and $_.ProcessId -ne {int(exclude_pid)} }} "
            f"| ForEach-Object {{ Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }}"
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_cmd],
            creationflags=SUBPROCESS_FLAGS,
            timeout=2,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


def _kill_all_deckvault_processes(exclude_pid: int = 0) -> None:
    """Terminate all other DeckVault.exe instances and their child WebView2 processes."""
    if os.name != "nt":
        return
    exclude = {os.getpid(), int(exclude_pid)}
    try:
        k32 = ctypes.windll.kernel32
        snap = k32.CreateToolhelp32Snapshot(2, 0)
        if snap == -1:
            return

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [
                ("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
                ("th32ProcessID", wintypes.DWORD), ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
                ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG),
                ("dwFlags", wintypes.DWORD), ("szExeFile", wintypes.WCHAR * 260),
            ]

        pe = PROCESSENTRY32W()
        pe.dwSize = ctypes.sizeof(pe)
        dv_pids: set[int] = set()
        if k32.Process32FirstW(snap, ctypes.byref(pe)):
            while True:
                if pe.szExeFile.lower() == "deckvault.exe" and int(pe.th32ProcessID) not in exclude:
                    dv_pids.add(int(pe.th32ProcessID))
                if not k32.Process32NextW(snap, ctypes.byref(pe)):
                    break
        k32.CloseHandle(snap)
        if dv_pids:
            _kill_pids_and_children_win32(dv_pids, exclude)
    except Exception:
        pass


def _make_tray_icon_image():
    """Load DeckVault multi-res icon or draw matte fallback."""
    from PIL import Image, ImageDraw
    ico = _resolve_icon_path()
    if ico:
        try:
            return Image.open(ico).convert("RGBA").resize((64, 64))
        except Exception:
            pass
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((4, 4, size - 4, size - 4), radius=14, fill=(14, 16, 22, 255), outline=(142, 184, 255, 255), width=3)
    draw.polygon([(24, 20), (24, 44), (45, 32)], fill=(142, 184, 255, 255))
    return img


def launch_tray_only(rt: CompanionRuntime, server: ThreadingHTTPServer) -> None:
    """Run lightweight system tray controller without Tkinter or background WebView2 processes."""
    import pystray

    def open_or_focus_app(icon: Any = None, item: Any = None) -> None:
        if not _focus_existing_desktop_window():
            cmd = [sys.executable, "--window"] if getattr(sys, "frozen", False) else [sys.executable, __file__, "--window"]
            subprocess.Popen(cmd, creationflags=SUBPROCESS_FLAGS)

    def copy_pin(icon: Any, item: Any) -> None:
        _copy_text_win32(str(rt.config.data["pin"]))
        rt.log("Pairing PIN copied to clipboard")

    def rescan_disks(icon: Any, item: Any) -> None:
        rt.indexer.start_background_scan()
        rt.log("Started full disk rescan")

    def quit_all(icon: Any, item: Any) -> None:
        try:
            icon.stop()
        except Exception:
            pass
        try:
            server.shutdown()
        except Exception:
            pass

    menu = pystray.Menu(
        pystray.MenuItem("Open DeckVault", open_or_focus_app, default=True),
        pystray.MenuItem(lambda item: f"Copy PIN ({rt.config.data['pin']})", copy_pin),
        pystray.MenuItem("Rescan Disks", rescan_disks),
        pystray.MenuItem("Quit DeckVault", quit_all),
    )
    tray_icon = pystray.Icon(
        "DeckVault",
        _make_tray_icon_image(),
        f"DeckVault ({rt.config.data['device_name']})",
        menu,
    )
    tray_icon.run()


def launch_oled_status_window(
    rt: CompanionRuntime,
    server: ThreadingHTTPServer,
    start_minimized: bool = False,
) -> None:
    """Launch a matte dark window with system-tray minimize support."""
    import tkinter as tk
    from tkinter import messagebox

    root = tk.Tk()
    root.title("DeckVault Companion")
    bg = "#0A0A0D"
    surface = "#14151A"
    border = "#282A34"
    accent = "#AAB4CE"
    fg = "#EDEDEF"
    muted = "#9496A3"
    btn_bg = "#1D1E26"
    btn_active = "#292B36"

    root.configure(bg=bg)
    root.geometry("500x540")
    root.resizable(False, False)

    tk.Label(
        root, text="DeckVault Companion", font=("Segoe UI Semibold", 17),
        bg=bg, fg=fg,
    ).pack(pady=(16, 2))
    tk.Label(
        root,
        text=f"{rt.config.data['device_name']}  •  Port {rt.config.data['http_port']}",
        font=("Segoe UI", 10), bg=bg, fg=muted,
    ).pack(pady=(0, 12))

    pin_card = tk.Frame(root, bg=surface, highlightbackground=border, highlightthickness=1)
    pin_card.pack(fill="x", padx=22, pady=6)
    tk.Label(
        pin_card, text="PAIRING PIN (ENTER ON GALAXY TAB / Z FOLD)",
        font=("Segoe UI Semibold", 9), bg=surface, fg=muted,
    ).pack(pady=(12, 2))
    pin_var = tk.StringVar(value=str(rt.config.data["pin"]))
    tk.Label(
        pin_card, textvariable=pin_var, font=("Consolas", 30, "bold"),
        bg=surface, fg=accent,
    ).pack(pady=(0, 8))

    ips_text = "   |   ".join(get_local_ipv4_addresses())
    tk.Label(
        pin_card, text=f"LAN IP: {ips_text}", font=("Consolas", 10),
        bg=surface, fg=fg,
    ).pack(pady=(0, 10))

    btn_row = tk.Frame(root, bg=bg)
    btn_row.pack(fill="x", padx=22, pady=8)

    tray_icon_holder: list[Any] = [None]
    is_quitting = [False]

    def on_new_pin() -> None:
        pin_var.set(rt.config.rotate_pin())
        rt.log("Generated new pairing PIN")

    def on_rescan() -> None:
        rt.indexer.start_background_scan()
        rt.log("Started full disk usage rescan")

    def on_firewall() -> None:
        ps_script = APP_DIR / "install_firewall_rule.ps1"
        if ps_script.exists():
            subprocess.Popen([
                "powershell", "-ExecutionPolicy", "Bypass", "-Command",
                f"Start-Process powershell -Verb RunAs -ArgumentList '-ExecutionPolicy Bypass -File \"{ps_script}\"'"
            ], creationflags=SUBPROCESS_FLAGS)
        else:
            messagebox.showinfo("Firewall", f"Allow TCP {rt.config.data['http_port']} and UDP {rt.config.data['udp_port']}")

    def hide_to_tray() -> None:
        if tray_icon_holder[0] is not None:
            root.withdraw()
        else:
            root.iconify()

    def show_from_tray() -> None:
        root.deiconify()
        try:
            root.state("normal")
        except Exception:
            pass
        root.lift()
        root.focus_force()

    def quit_app() -> None:
        is_quitting[0] = True
        try:
            if tray_icon_holder[0] is not None:
                tray_icon_holder[0].stop()
        except Exception:
            pass
        try:
            server.shutdown()
        except Exception:
            pass
        try:
            root.destroy()
        except Exception:
            pass

    def on_open_desktop_app() -> None:
        cmd = [sys.executable, "--window"] if getattr(sys, "frozen", False) else [sys.executable, __file__, "--window"]
        subprocess.Popen(cmd, creationflags=SUBPROCESS_FLAGS)

    for label, cmd in [
        ("Open App", on_open_desktop_app),
        ("New PIN", on_new_pin),
        ("Rescan", on_rescan),
        ("Firewall", on_firewall),
        ("Hide to Tray", hide_to_tray),
    ]:
        tk.Button(
            btn_row, text=label, command=cmd, bg=btn_bg, fg=fg,
            activebackground=btn_active, activeforeground=fg,
            relief="flat", font=("Segoe UI Semibold", 9), padx=10, pady=7,
        ).pack(side="left", expand=True, fill="x", padx=3)

    status_var = tk.StringVar(value="Indexing drives...")
    tk.Label(root, textvariable=status_var, font=("Segoe UI", 9), bg=bg, fg="#8FB8A0").pack(pady=(6, 4))

    log_box = tk.Text(
        root, height=10, bg="#0D0E12", fg="#C5C7D2", insertbackground=fg,
        relief="flat", font=("Consolas", 9), padx=10, pady=8, state="disabled",
        highlightbackground=border, highlightthickness=1,
    )
    log_box.pack(fill="both", expand=True, padx=22, pady=(4, 8))

    bottom_row = tk.Frame(root, bg=bg)
    bottom_row.pack(fill="x", padx=22, pady=(0, 14))
    tk.Label(
        bottom_row, text="Minimize or X hides to Windows tray (hidden tasks)",
        font=("Segoe UI", 8), bg=bg, fg=muted,
    ).pack(side="left")
    tk.Button(
        bottom_row, text="Quit Server", command=quit_app,
        bg="#261B1D", fg="#CF8C92", activebackground="#382428", activeforeground="#CF8C92",
        relief="flat", font=("Segoe UI Semibold", 8), padx=10, pady=4,
    ).pack(side="right")

    # Setup Windows system tray icon (hidden tasks) via pystray
    try:
        import pystray

        def tray_copy_pin(icon: Any, item: Any) -> None:
            def _do() -> None:
                root.clipboard_clear()
                root.clipboard_append(str(rt.config.data["pin"]))
                rt.log("Pairing PIN copied to clipboard")
            root.after(0, _do)

        menu = pystray.Menu(
            pystray.MenuItem("Open DeckVault App", lambda icon, item: root.after(0, on_open_desktop_app), default=True),
            pystray.MenuItem("Show Server Status", lambda icon, item: root.after(0, show_from_tray)),
            pystray.MenuItem(lambda item: f"Copy PIN ({rt.config.data['pin']})", tray_copy_pin),
            pystray.MenuItem("Rescan Disks", lambda icon, item: root.after(0, on_rescan)),
            pystray.MenuItem("Quit Companion", lambda icon, item: root.after(0, quit_app)),
        )
        tray_icon = pystray.Icon(
            "DeckVaultCompanion",
            _make_tray_icon_image(),
            f"DeckVault ({rt.config.data['device_name']})",
            menu,
        )
        tray_icon_holder[0] = tray_icon
        threading.Thread(target=tray_icon.run, daemon=True, name="DeckVaultTray").start()
    except Exception as exc:
        rt.log(f"Tray icon unavailable ({exc}); minimize stays on taskbar")

    def on_unmap(event: Any) -> None:
        if not is_quitting[0] and tray_icon_holder[0] is not None and event.widget is root:
            try:
                if root.state() == "iconic":
                    root.after(10, root.withdraw)
            except Exception:
                pass

    root.bind("<Unmap>", on_unmap)

    def poll() -> None:
        if is_quitting[0]:
            return
        st = rt.indexer.status()
        saved_mb = rt.config.data.get("space_saved_bytes", 0) / (1024 * 1024)
        ff_txt = "FFmpeg ready" if rt.media.ffmpeg else "FFmpeg MISSING"
        scan_txt = "Scanning disks..." if st["scanning"] else f"{st['indexedDirs']} folders indexed"
        status_var.set(f"{scan_txt}  •  {ff_txt}  •  Saved: {saved_mb:.1f} MB")

        lines = []
        while not rt.events.empty():
            lines.append(rt.events.get_nowait())
        if lines:
            log_box.configure(state="normal")
            for ln in lines:
                log_box.insert("end", ln + "\n")
            log_box.see("end")
            log_box.configure(state="disabled")
        root.after(500, poll)

    def on_close() -> None:
        if tray_icon_holder[0] is not None:
            hide_to_tray()
        else:
            quit_app()

    root.protocol("WM_DELETE_WINDOW", on_close)
    if start_minimized and tray_icon_holder[0] is not None:
        root.withdraw()
    root.after(200, poll)
    root.mainloop()


def _apply_window_icon_to_native() -> None:
    if os.name != "nt":
        return
    ico = _resolve_icon_path()
    if not ico:
        return
    try:
        user32 = ctypes.windll.user32
        hwnd = _find_deckvault_window() or user32.FindWindowW(None, "DeckVault")
        if not hwnd:
            return
        IMAGE_ICON = 1
        LR_LOADFROMFILE = 0x0010
        WM_SETICON = 0x0080
        h_small = user32.LoadImageW(None, ico, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        h_big = user32.LoadImageW(None, ico, IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
        if h_small:
            user32.SendMessageW(hwnd, WM_SETICON, 0, h_small)
        if h_big:
            user32.SendMessageW(hwnd, WM_SETICON, 1, h_big)
    except Exception:
        pass


def _launch_desktop_webview(http_port: int, force_process_exit: bool = True) -> None:
    if _focus_existing_desktop_window():
        return
    _set_app_user_model_id()
    mutex_name = "Local\\DeckVaultDesktopWindowMutex_v1"
    mutex_h, already_open = _acquire_win32_mutex(mutex_name)
    if already_open:
        for _ in range(6):
            if _find_deckvault_window():
                _focus_existing_desktop_window()
                if mutex_h and os.name == "nt":
                    try:
                        ctypes.windll.kernel32.CloseHandle(mutex_h)
                    except Exception:
                        pass
                return
            time.sleep(0.25)
        # Mutex holder has no visible window (stale/zombie process); reclaim cleanly.
        if mutex_h and os.name == "nt":
            try:
                ctypes.windll.kernel32.CloseHandle(mutex_h)
            except Exception:
                pass
        _kill_zombie_window_processes(os.getpid())
        time.sleep(0.15)
        mutex_h, already_open = _acquire_win32_mutex(mutex_name)
        if already_open and _find_deckvault_window():
            _focus_existing_desktop_window()
            return

    win_pid_file = CONFIG_DIR / "window.pid"
    try:
        win_pid_file.write_text(str(os.getpid()), encoding="utf-8")
    except Exception:
        pass

    cur_args = os.environ.get("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", "")
    if "--autoplay-policy=no-user-gesture-required" not in cur_args:
        os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = (cur_args + " --autoplay-policy=no-user-gesture-required").strip()
    import webview
    desk_name = _get_current_desktop_name()
    safe_desk = "".join(c if c.isalnum() or c in "-_" else "_" for c in desk_name)
    cache_name = "webview_cache" if safe_desk.lower() == "default" else f"webview_cache_{safe_desk}"
    storage_dir = str(CONFIG_DIR / cache_name)
    os.makedirs(storage_dir, exist_ok=True)
    state: dict[str, Any] = {"win": None, "is_max": False, "closed": False}
    mutex_holder = [mutex_h]

    def _release_mutex() -> None:
        h = mutex_holder[0]
        if h and os.name == "nt":
            mutex_holder[0] = None
            try:
                ctypes.windll.kernel32.CloseHandle(h)
            except Exception:
                pass
        try:
            if win_pid_file.is_file() and win_pid_file.read_text(encoding="utf-8").strip() == str(os.getpid()):
                win_pid_file.unlink()
        except Exception:
            pass

    def _schedule_force_exit(delay_s: float = 0.45) -> None:
        _release_mutex()
        if force_process_exit:
            t = threading.Timer(delay_s, lambda: os._exit(0))
            t.daemon = True
            t.start()

    def _on_window_closed() -> None:
        state["closed"] = True
        _schedule_force_exit(0.45)

    class DesktopWindowApi:
        """Pure-method JS bridge; avoids exposing Window/.NET objects to pywebview serializer."""

        def minimize(self) -> None:
            win = state["win"]
            if win is not None:
                win.minimize()

        def toggle_max(self) -> bool:
            win = state["win"]
            if win is None:
                return False
            if state["is_max"]:
                win.restore()
                state["is_max"] = False
            else:
                win.maximize()
                state["is_max"] = True
            return state["is_max"]

        def toggle_fullscreen(self) -> None:
            win = state["win"]
            if win is not None:
                win.toggle_fullscreen()

        def close(self) -> None:
            win = state["win"]
            if win is not None:
                try:
                    win.destroy()
                except Exception:
                    pass
            _schedule_force_exit(0.55)

        def get_bounds(self) -> dict[str, int]:
            win = state["win"]
            if win is None:
                return {"x": 0, "y": 0, "w": 1340, "h": 860}
            return {"x": int(win.x), "y": int(win.y), "w": int(win.width), "h": int(win.height)}

        def set_bounds(self, x: int, y: int, w: int, h: int) -> None:
            win = state["win"]
            if win is None:
                return
            nw = max(760, int(w))
            nh = max(520, int(h))
            win.move(int(x), int(y))
            win.resize(nw, nh)

        def start_native_drag(self, local_paths: list[str]) -> bool:
            """Initiate a Windows OLE FileDrop drag out of DeckVault into external apps (Dropbox/Explorer)."""
            if os.name != "nt" or not local_paths:
                return False
            valid = [os.path.abspath(str(p)) for p in local_paths if os.path.exists(str(p))]
            if not valid:
                return False
            try:
                import clr
                clr.AddReference("System.Windows.Forms")
                import System
                from System.Windows.Forms import Application, DataObject, DataFormats, DragDropEffects
                if Application.OpenForms.Count <= 0:
                    return False
                form = Application.OpenForms[0]

                def invoke_drag() -> None:
                    arr = System.Array[str](valid)
                    data_obj = DataObject(DataFormats.FileDrop, arr)
                    form.DoDragDrop(data_obj, DragDropEffects.Copy | DragDropEffects.Move)

                form.BeginInvoke(System.Action(invoke_drag))
                return True
            except Exception:
                return False

    api = DesktopWindowApi()
    win = webview.create_window(
        "DeckVault",
        f"http://127.0.0.1:{http_port}/desktop",
        js_api=api,
        width=1360,
        height=880,
        min_size=(760, 520),
        frameless=True,
        easy_drag=False,
        shadow=True,
        background_color="#000000",
        text_select=True,
    )
    state["win"] = win
    win.events.shown += _apply_window_icon_to_native
    win.events.closed += _on_window_closed
    ico = _resolve_icon_path()
    try:
        webview.start(gui="edgechromium", private_mode=False, storage_path=storage_dir, icon=ico)
    finally:
        _release_mutex()
        if force_process_exit:
            os._exit(0)


def _get_local_server_ping(http_port: int) -> dict[str, Any] | None:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{http_port}/api/ping", timeout=0.6) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except Exception:
        pass
    return None


def _is_local_server_up(http_port: int) -> bool:
    return _get_local_server_ping(http_port) is not None


def _resolve_deckvault_exe_cmd() -> tuple[str, str]:
    if getattr(sys, "frozen", False):
        exe_path = os.path.abspath(sys.executable)
        return exe_path, f'"{exe_path}" --player "%1"'
    installed_exe = r"C:\DeckVault\app\DeckVault.exe"
    if os.path.isfile(installed_exe):
        return installed_exe, f'"{installed_exe}" --player "%1"'
    py_exe = os.path.abspath(sys.executable)
    srv_py = os.path.abspath(__file__)
    return py_exe, f'"{py_exe}" "{srv_py}" --player "%1"'


def _check_windows_video_associations() -> dict[str, Any]:
    if os.name != "nt":
        return {"registered": False, "extensions": sorted(VIDEO_EXTS)}
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\RegisteredApplications") as k:
            val, _ = winreg.QueryValueEx(k, "DeckVault")
        return {"registered": bool(val), "extensions": sorted(VIDEO_EXTS)}
    except OSError:
        return {"registered": False, "extensions": sorted(VIDEO_EXTS)}


def _register_windows_video_associations(open_settings: bool = False) -> dict[str, Any]:
    if os.name != "nt":
        raise RuntimeError("Windows file associations are only supported on Windows")
    import winreg

    exe_path, open_cmd = _resolve_deckvault_exe_cmd()
    ico_path = _resolve_icon_path() or exe_path
    icon_ref = f"{ico_path},0"

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\DeckVault.Video") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "DeckVault Video File")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\DeckVault.Video\DefaultIcon") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, icon_ref)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\DeckVault.Video\shell\open") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "Play with DeckVault Player")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\DeckVault.Video\shell\open\command") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, open_cmd)

    app_base = r"Software\Classes\Applications\DeckVault.exe"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_base) as k:
        winreg.SetValueEx(k, "FriendlyAppName", 0, winreg.REG_SZ, "DeckVault Player")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_base + r"\DefaultIcon") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, icon_ref)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_base + r"\shell\open\command") as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, open_cmd)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_base + r"\SupportedTypes") as st_key:
        for ext in sorted(VIDEO_EXTS):
            winreg.SetValueEx(st_key, ext, 0, winreg.REG_SZ, "")

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\DeckVault\Capabilities") as cap:
        winreg.SetValueEx(cap, "ApplicationName", 0, winreg.REG_SZ, "DeckVault Player")
        winreg.SetValueEx(cap, "ApplicationDescription", 0, winreg.REG_SZ, "Minimalist OLED Pop-Out Video Player & Media Studio")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\DeckVault\Capabilities\FileAssociations") as fa:
        for ext in sorted(VIDEO_EXTS):
            winreg.SetValueEx(fa, ext, 0, winreg.REG_SZ, "DeckVault.Video")
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{ext}\OpenWithProgids") as owp:
                winreg.SetValueEx(owp, "DeckVault.Video", 0, winreg.REG_SZ, "")
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{ext}\shell\DeckVaultPlay") as sh:
                winreg.SetValueEx(sh, "", 0, winreg.REG_SZ, "Play with DeckVault Player")
                winreg.SetValueEx(sh, "Icon", 0, winreg.REG_SZ, icon_ref)
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{ext}\shell\DeckVaultPlay\command") as shc:
                winreg.SetValueEx(shc, "", 0, winreg.REG_SZ, open_cmd)

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\RegisteredApplications") as ra:
        winreg.SetValueEx(ra, "DeckVault", 0, winreg.REG_SZ, r"Software\DeckVault\Capabilities")

    try:
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
    except Exception:
        pass

    if open_settings:
        try:
            os.startfile("ms-settings:defaultapps")
        except Exception:
            pass

    return {
        "ok": True,
        "registeredCount": len(VIDEO_EXTS),
        "exePath": exe_path,
        "message": f"Registered DeckVault Player for {len(VIDEO_EXTS)} video formats — pick DeckVault Player in Default Apps!",
    }


def _launch_player_webview(
    http_port: int,
    video_path: str = "",
    host_id: str = "",
    force_process_exit: bool = True,
) -> None:
    _set_app_user_model_id()
    cur_args = os.environ.get("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", "")
    if "--autoplay-policy=no-user-gesture-required" not in cur_args:
        os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = (cur_args + " --autoplay-policy=no-user-gesture-required").strip()
    import webview

    desk_name = _get_current_desktop_name()
    safe_desk = "".join(c if c.isalnum() or c in "-_" else "_" for c in desk_name)
    cache_name = "webview_cache" if safe_desk.lower() == "default" else f"webview_cache_{safe_desk}"
    storage_dir = str(CONFIG_DIR / cache_name)
    os.makedirs(storage_dir, exist_ok=True)
    pstate: dict[str, Any] = {"win": None, "is_max": False, "on_top": False}

    class PlayerWindowApi:
        def minimize(self) -> None:
            if pstate["win"] is not None:
                pstate["win"].minimize()

        def toggle_max(self) -> bool:
            win = pstate["win"]
            if win is None:
                return False
            if pstate["is_max"]:
                win.restore()
                pstate["is_max"] = False
            else:
                win.maximize()
                pstate["is_max"] = True
            return pstate["is_max"]

        def toggle_fullscreen(self) -> None:
            if pstate["win"] is not None:
                pstate["win"].toggle_fullscreen()

        def toggle_on_top(self) -> bool:
            win = pstate["win"]
            if win is None:
                return False
            pstate["on_top"] = not pstate["on_top"]
            if os.name == "nt":
                try:
                    from webview.platforms import winforms
                    inst = winforms.BrowserView.instances.get(win.uid)
                    hwnd = int(inst.Handle.ToInt64()) if inst is not None else int(ctypes.windll.user32.GetForegroundWindow())
                    if hwnd:
                        HWND_TOPMOST = -1
                        HWND_NOTOPMOST = -2
                        SWP_NOSIZE = 0x0001
                        SWP_NOMOVE = 0x0002
                        SWP_NOACTIVATE = 0x0010
                        ctypes.windll.user32.SetWindowPos(
                            wintypes.HWND(hwnd),
                            wintypes.HWND(HWND_TOPMOST if pstate["on_top"] else HWND_NOTOPMOST),
                            0, 0, 0, 0,
                            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
                        )
                except Exception:
                    pstate["on_top"] = not pstate["on_top"]
            return pstate["on_top"]

        def close(self) -> None:
            if pstate["win"] is not None:
                try:
                    pstate["win"].destroy()
                except Exception:
                    pass
            if force_process_exit:
                threading.Timer(0.35, lambda: os._exit(0)).start()

        def get_bounds(self) -> dict[str, int]:
            win = pstate["win"]
            if win is None:
                return {"x": 0, "y": 0, "w": 960, "h": 560}
            return {"x": int(win.x), "y": int(win.y), "w": int(win.width), "h": int(win.height)}

        def set_bounds(self, x: int, y: int, w: int, h: int) -> None:
            win = pstate["win"]
            if win is None:
                return
            win.move(int(x), int(y))
            win.resize(max(360, int(w)), max(220, int(h)))

        def pick_video_file(self) -> str:
            win = pstate["win"]
            if win is None:
                return ""
            try:
                dlg_mode = getattr(webview, "FileDialog", None)
                open_mode = dlg_mode.OPEN if dlg_mode is not None else webview.OPEN_DIALOG
                res = win.create_file_dialog(
                    open_mode,
                    file_types=(
                        "Video Files (*.mp4;*.mkv;*.mov;*.avi;*.webm;*.m4v;*.wmv;*.flv;*.ts;*.m2ts)",
                        "All files (*.*)",
                    ),
                )
                return str(res[0]) if res else ""
            except Exception:
                return ""

        def open_in_main_app(self, path: str = "") -> None:
            cmd = [sys.executable, "--app"] if getattr(sys, "frozen", False) else [sys.executable, __file__, "--app"]
            subprocess.Popen(cmd, creationflags=SUBPROCESS_FLAGS)

    title = f"{os.path.basename(video_path)} — DeckVault Player" if video_path else "DeckVault Player"
    url = f"http://127.0.0.1:{http_port}/player?path={url_quote(video_path, safe='')}&hostId={url_quote(host_id, safe='')}"
    api = PlayerWindowApi()
    win = webview.create_window(
        title,
        url,
        js_api=api,
        width=960,
        height=560,
        min_size=(360, 220),
        frameless=True,
        easy_drag=False,
        shadow=True,
        background_color="#000000",
    )
    pstate["win"] = win
    ico = _resolve_icon_path()
    try:
        webview.start(gui="edgechromium", private_mode=False, storage_path=storage_dir, icon=ico)
    finally:
        if force_process_exit:
            os._exit(0)


def main() -> None:
    _set_app_user_model_id()
    parser = argparse.ArgumentParser(description="DeckVault Unified App & Server")
    parser.add_argument("--headless", action="store_true", help="Run server without UI/tray")
    parser.add_argument("--tray", "--minimized", dest="tray", action="store_true", help="Run lightweight server in system tray")
    parser.add_argument("--window", "--desktop", dest="window", action="store_true", help="Open single-instance Desktop window")
    parser.add_argument("--app", action="store_true", help="Ensure tray server is up and open or focus DeckVault window")
    parser.add_argument("--player", nargs="?", const="", default=None, help="Open minimalist pop-out video player")
    parser.add_argument("--host-id", dest="host_id", default="", help="Optional paired hostId for pop-out player")
    parser.add_argument("--port", type=int, default=0, help="Override HTTP port")
    parser.add_argument("target_file", nargs="?", default=None, help="Optional video file path to play")
    args = parser.parse_args()

    if args.target_file and args.player is None:
        args.player = args.target_file

    rt = CompanionRuntime()
    if args.port > 0:
        rt.config.data["http_port"] = args.port
        rt.config.save()

    http_port = int(rt.config.data["http_port"])

    if args.player is not None:
        if _is_local_server_up(http_port):
            _launch_player_webview(http_port, args.player, args.host_id, force_process_exit=True)
            return
        try:
            p_srv = ThreadingHTTPServer(("127.0.0.1", http_port), make_handler(rt))
        except OSError:
            p_srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(rt))
        p_srv.daemon_threads = True
        p_thread = threading.Thread(target=p_srv.serve_forever, daemon=True)
        p_thread.start()
        try:
            _launch_player_webview(int(p_srv.server_port), args.player, args.host_id, force_process_exit=False)
        finally:
            p_srv.shutdown()
            os._exit(0)
        return

    # Default app launch (--app): single-instance focus or start tray server + open window directly on caller desktop
    if args.app:
        if os.name == "nt":
            try:
                ctypes.windll.user32.AllowSetForegroundWindow(-1)
            except Exception:
                pass
        if _focus_existing_desktop_window():
            return
        ping = _get_local_server_ping(http_port)
        if ping is not None:
            my_desk = _get_current_desktop_name().lower()
            srv_desk = str(ping.get("desktop", "")).lower()
            if srv_desk != my_desk:
                _kill_all_deckvault_processes(os.getpid())
                deadline = time.time() + 2.0
                while time.time() < deadline and _is_local_server_up(http_port):
                    time.sleep(0.1)
                ping = None
        if ping is None:
            tray_cmd = [sys.executable, "--tray"] if getattr(sys, "frozen", False) else [sys.executable, __file__, "--tray"]
            subprocess.Popen(tray_cmd, creationflags=SUBPROCESS_FLAGS)
            for _ in range(30):
                if _is_local_server_up(http_port):
                    break
                time.sleep(0.15)
        args.window = True

    if args.window:
        if _focus_existing_desktop_window():
            return
        if _is_local_server_up(http_port):
            _launch_desktop_webview(http_port)
            return

    srv_mutex, srv_already = _acquire_win32_mutex("Local\\DeckVaultServerMutex_v1")
    if srv_already and not args.window:
        _focus_existing_desktop_window()
        return

    try:
        server = ThreadingHTTPServer(("0.0.0.0", http_port), make_handler(rt))
    except OSError:
        if args.window:
            _focus_existing_desktop_window()
        sys.exit(0)

    server.daemon_threads = True

    start_udp_discovery(rt)
    rt.indexer.start_background_scan()

    ips = ", ".join(get_local_ipv4_addresses())
    rt.log(f"DeckVault v{APP_VERSION} on '{rt.config.data['device_name']}'")
    rt.log(f"HTTP :{http_port}  |  UDP Discovery :{rt.config.data['udp_port']}")
    rt.log(f"LAN IPs: {ips}")
    rt.log(f"Pairing PIN: {rt.config.data['pin']}")
    rt.log(f"FFmpeg: {rt.media.ffmpeg or 'NOT FOUND'}")

    if args.window:
        srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
        srv_thread.start()
        try:
            _launch_desktop_webview(http_port, force_process_exit=False)
        finally:
            server.shutdown()
            os._exit(0)
        return

    if args.tray:
        srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
        srv_thread.start()
        try:
            launch_tray_only(rt, server)
        except Exception:
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                server.shutdown()
        return

    if args.headless:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.shutdown()
    else:
        srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
        srv_thread.start()
        try:
            launch_oled_status_window(rt, server, start_minimized=False)
        except Exception:
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                server.shutdown()


if __name__ == "__main__":
    main()
