"""Build deterministic ZIP distributions from the canonical skill."""
from pathlib import Path
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/specification-engineering"

def zip_write(path, entries):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, content in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, content)

def build(out):
    out.mkdir(parents=True, exist_ok=True)
    version = json.loads((ROOT/"plugin.json").read_text())["version"]
    files = {}
    for p in sorted(SKILL.rglob("*")):
        if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts and p.suffix != ".pyc":
            files[p.relative_to(SKILL).as_posix()] = p.read_bytes()
    license_text = (ROOT/"LICENSE").read_bytes()
    skill = {f"specification-engineering/{p}": c for p, c in files.items()}
    skill["specification-engineering/LICENSE"] = license_text
    plugin = {f"skills/specification-engineering/{p}": c for p, c in files.items()}
    plugin.update({"plugin.json": (ROOT/"plugin.json").read_bytes(), "LICENSE": license_text})
    # Claude Code compatibility overlay is generated, not maintained independently.
    manifest = json.loads((ROOT/"plugin.json").read_text())
    claude = dict(plugin)
    claude[".claude-plugin/plugin.json"] = json.dumps({k: manifest[k] for k in ("name", "version", "description", "repository", "license", "keywords")}, indent=2).encode()
    del claude["plugin.json"]
    bootstrap = ("# SpecCanon — generic chat bootstrap\n\n"
                 "Use the following skill instructions as the operating procedure. "
                 "Attach the referenced files from this package on demand. If tools "
                 "are unavailable, report validation not run; do not invent results.\n\n")
    body = files["SKILL.md"].decode().split("---", 2)[2].lstrip()
    chat = {"BOOTSTRAP.md": (bootstrap+body).encode(), "LICENSE": license_text}
    chat.update({p:c for p,c in files.items() if p.startswith(("references/","assets/"))})
    packages = {"skill":skill,"plugin":plugin,"claude-plugin":claude,"chat":chat}
    for kind, entries in packages.items():
        target = out/f"speccanon-{kind}-{version}.zip"
        zip_write(target, entries)
        print(target)

if __name__ == "__main__":
    build(ROOT/"dist")
