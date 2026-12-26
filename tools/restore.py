"""Decrypt this site's backups. Needs Python 3 and: pip install cryptography

  python3 tools/restore.py source OUT_DIR             editable source -> OUT_DIR
  python3 tools/restore.py album ALBUM_CLONE OUT_DIR  shared album photos and videos -> OUT_DIR

The site password is asked for and never stored.
"""
import base64, getpass, hashlib, io, json, pathlib, sys, tarfile, time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HERE = pathlib.Path(__file__).resolve().parent

def source():
    raw = (HERE / "source.enc").read_bytes()  # salt(16) + iv(12) + AES-256-GCM
    pw = getpass.getpass("Password: ").strip().lower().encode()
    key = hashlib.pbkdf2_hmac("sha256", pw, raw[:16], 600000, 32)
    return tarfile.open(fileobj=io.BytesIO(AESGCM(key).decrypt(raw[16:28], raw[28:], None)))

def main():
    if len(sys.argv) == 3 and sys.argv[1] == "source":
        source().extractall(sys.argv[2], filter="data")
    elif len(sys.argv) == 4 and sys.argv[1] == "album":
        key = AESGCM(base64.b64decode(source().extractfile("alb/key").read()))
        out = pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
        for f in sorted(pathlib.Path(sys.argv[2]).glob("*.f")):
            b = f.read_bytes(); d = key.decrypt(b[:12], b[12:], None)
            n = int.from_bytes(d[:4], "big"); h = json.loads(d[4:4 + n])
            ext = {"image/jpeg": "jpg", "video/quicktime": "mov"}.get(h["type"], "mp4")
            name = time.strftime("%Y-%m-%d_%H%M%S", time.localtime(h["at"] / 1000)) + "_" + f.stem[-5:]
            (out / f"{name}.{ext}").write_bytes(d[4 + n:])
            if h["cap"]: (out / f"{name}.txt").write_text(h["cap"], encoding="utf-8")
    else:
        sys.exit(__doc__)

main()
