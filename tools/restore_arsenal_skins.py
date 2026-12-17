from pathlib import Path
from zipfile import ZipFile
import hashlib

ROOT = Path("mod builds/Zone_Arsenal_0.5.0")
JAR = ROOT / "mods/Zone_STALCRAFT_arsenal-0.5.0-STALMINE-1.7.10.jar"
SKINS = Path("Flan/Zone_STALCRAFT_arsenal/assets/flansmod/skins")
EXPECTED = {
    "ZoneVityazSuppressor.png": "48c5ae3d3be54495ae60f442fe2ba9a138a99ffc",
    "ZoneVihr.png": "53c034c7bcbc92dc1a89914a76502e83ed948662",
    "ZoneNeutral.png": "6bf37146287c297158f12f6cc4de02b1172be33e",
    "ZoneVityazPSO.png": "3b6141c6c81bd16f10cee7171049a40661f024c2",
    "ZoneVityaz.png": "dfd273afd8a5985fdc1c3a5568be67eb8eb1165d",
    "ZoneVAL.png": "f0f89f550a57b025b506ec13c1b2a1789a413a51",
    "ZoneVityazWarsaw.png": "007fbfbf8adf318bf47b9b75ffd1a926313d7931",
    "ZoneVityazTulip.png": "5f524fb49c7e3e33e22995fbd89b277d07f6cce4",
    "ZoneTOZ6P29M.png": "c3680a3a469d02c5f3c49fc91da84960b40ac2a3",
}

def git_hash(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

pending = {}
with ZipFile(JAR) as jar:
    for name, expected in EXPECTED.items():
        directory = "ZoneVityaz" if name.startswith("ZoneVityaz") else "ZoneArsenal"
        data = jar.read(f"assets/minecraft/{directory}/{name}")
        if git_hash(data) != expected:
            raise ValueError(f"Unexpected source bytes: {name}")
        for target in (SKINS / name, ROOT / SKINS / name):
            if target.exists() and target.read_bytes() != data:
                raise ValueError(f"Refusing to overwrite {target}")
            pending[target] = data

for path, data in pending.items():
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(data)
    print(f"Verified {path}")

count = sum(p.is_file() and not p.name.startswith("README-") for p in ROOT.rglob("*"))
(ROOT / "README-INCOMPLETE.txt").write_text(
    f"INCOMPLETE SNAPSHOT - NOT INSTALLABLE.\n{count} of 134 original installation files present.\n"
    f"Missing: {134-count} original files, including OBJ models and remaining icons.\n"
    "Original 0.5.0 has known texture/sound issues. Not a repaired build.\n",
    encoding="utf-8",
)
