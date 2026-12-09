"""Frissítés egy gombbal: a legfrissebb telepítő (3 fájl) letöltése, ellenőrzése és elindítása.

Csak a rknoise/RKSUBBYV3 GitHub-kiadásainak fájljait tölti le, mindet méret- és (ha a GitHub adja) SHA-256
ellenőrzéssel. A megszakadt letöltés onnan folytatódik, ahol abbamaradt."""
from __future__ import annotations

import hashlib
import logging
import os
import re
import shutil
import tempfile

log = logging.getLogger("rksubby")

REPO = "rknoise/RKSUBBYV3"
ALLOWED_PREFIX = f"https://github.com/{REPO}/releases/download/"
_NAME = re.compile(r"^rksubby_V3_Setup(-\d+)?\.(exe|bin)$")
CHUNK = 1024 * 1024


class UpdateError(Exception):
    pass


def parse_version(x: str) -> tuple:
    parts = [p for p in str(x).lstrip("vV").split("-")[0].split(".") if p.isdigit()]
    return tuple(int(p) for p in (parts + ["0", "0", "0"])[:3])


def update_root() -> str:
    return os.path.join(tempfile.gettempdir(), "rksubby_update")


def pick_assets(release: dict, allowed_prefix: str = ALLOWED_PREFIX) -> list[dict]:
    """A kiadás telepítő-fájljai: [{name, size, url, digest}], az .exe az első. Hibát dob, ha nem teljes."""
    out = []
    for a in release.get("assets") or []:
        name = a.get("name") or ""
        url = a.get("browser_download_url") or ""
        if not _NAME.match(name):
            continue
        if not url.startswith(allowed_prefix):
            raise UpdateError(f"Váratlan letöltési cím: {url[:80]}")
        out.append({"name": name, "size": int(a.get("size") or 0), "url": url, "digest": a.get("digest") or ""})
    if not any(a["name"] == "rksubby_V3_Setup.exe" for a in out):
        raise UpdateError("A kiadásban nincs telepítő (rksubby_V3_Setup.exe).")
    out.sort(key=lambda a: (a["name"] != "rksubby_V3_Setup.exe", a["name"]))
    return out


def sha256_file(path: str, cancelled=None) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            if cancelled and cancelled():
                raise UpdateError("Megszakítva.")
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def verify(path: str, asset: dict, cancelled=None) -> bool:
    if not os.path.isfile(path) or os.path.getsize(path) != asset["size"]:
        return False
    dg = asset.get("digest") or ""
    if dg.lower().startswith("sha256:"):
        return sha256_file(path, cancelled).lower() == dg.split(":", 1)[1].strip().lower()
    return True


def download_asset(asset: dict, dest_dir: str, progress, cancelled, session=None):
    """Letölt egy fájlt (folytatással). progress(bájt_a_fájlból). Visszaadja a kész fájl útját."""
    import requests

    sess = session or requests
    os.makedirs(dest_dir, exist_ok=True)
    final = os.path.join(dest_dir, asset["name"])
    if verify(final, asset, cancelled):
        progress(asset["size"])
        return final
    part = final + ".part"
    have = os.path.getsize(part) if os.path.isfile(part) else 0
    if have > asset["size"]:
        os.remove(part)
        have = 0
    headers = {"Range": f"bytes={have}-"} if have else {}
    with sess.get(asset["url"], stream=True, timeout=30, headers=headers) as r:
        if r.status_code == 200 and have:      # a kiszolgáló nem támogatja a folytatást: elölről
            have = 0
        elif r.status_code not in (200, 206):
            raise UpdateError(f"Letöltési hiba ({r.status_code}): {asset['name']}")
        with open(part, "ab" if have else "wb") as f:
            done = have
            for chunk in r.iter_content(CHUNK):
                if cancelled():
                    raise UpdateError("Megszakítva.")
                if chunk:
                    f.write(chunk)
                    done += len(chunk)
                    progress(done)
    if os.path.getsize(part) != asset["size"]:
        raise UpdateError(f"Hiányos letöltés: {asset['name']} (a kapcsolat megszakadt, próbáld újra).")
    os.replace(part, final)
    if not verify(final, asset, cancelled):
        os.remove(final)
        raise UpdateError(f"Az ellenőrző összeg nem egyezik: {asset['name']}.")
    return final


def run_all(release: dict, progress, cancelled, root: str | None = None, allowed_prefix: str = ALLOWED_PREFIX,
            session=None) -> str:
    """Letölti és ellenőrzi az összes fájlt. progress(összes_kész_bájt, összes_bájt, fájlnév). Az .exe útját adja."""
    assets = pick_assets(release, allowed_prefix)
    total = sum(a["size"] for a in assets)
    tag = (release.get("tag_name") or "uj").replace("/", "_")
    root = root or update_root()
    dest = os.path.join(root, tag)
    os.makedirs(dest, exist_ok=True)
    free = shutil.disk_usage(dest).free
    if free < total * 1.2:
        raise UpdateError(f"Nincs elég szabad hely a letöltéshez: kell kb. {total * 1.2 / 1e9:.1f} GB, "
                          f"van {free / 1e9:.1f} GB ({dest}).")
    # a régebbi frissítési mappák törlése
    for d in os.listdir(root):
        p = os.path.join(root, d)
        if d != tag and os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
    base = 0
    exe = ""
    for a in assets:
        p = download_asset(a, dest, lambda n, a=a, base=base: progress(base + n, total, a["name"]), cancelled, session)
        base += a["size"]
        if a["name"].endswith(".exe"):
            exe = p
    return exe


def launcher_script(exe: str) -> str:
    """Kis .cmd, ami pár másodperc múlva elindítja a telepítőt (addig a program be tud zárni)."""
    path = os.path.join(os.path.dirname(exe), "indit.cmd")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write('@echo off\r\nping -n 4 127.0.0.1 >nul\r\nstart "" "%s"\r\n' % exe)
    return path
