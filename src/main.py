"""HashForge — Cross-platform checksum, manifest, and bit-rot verifier."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

CHUNK_SIZE = 1024 * 1024  # 1 MiB


def hash_file(path: Path, algo: str = "sha256") -> str:
    h = hashlib.new(algo)
    with path.open("rb") as f:
        while chunk := f.read(CHUNK_SIZE):
            h.update(chunk)
    return h.hexdigest()


def iter_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    return sorted(p for p in target.rglob("*") if p.is_file())


def cmd_hash(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.exists():
        print(f"Error: path not found: {target}", file=sys.stderr)
        return 1
    for file_path in iter_files(target):
        digest = hash_file(file_path, args.algo)
        print(f"{digest}  {file_path}")
    return 0


def cmd_manifest(args: argparse.Namespace) -> int:
    root = Path(args.dir).resolve()
    if not root.is_dir():
        print(f"Error: directory not found: {root}", file=sys.stderr)
        return 1
    out_path = Path(args.output).resolve()
    entries: dict[str, dict[str, object]] = {}
    for file_path in iter_files(root):
        if file_path.resolve() == out_path:
            continue
        rel = file_path.relative_to(root).as_posix()
        entries[rel] = {
            "size": file_path.stat().st_size,
            args.algo: hash_file(file_path, args.algo),
        }
    payload = {"root": str(root), "algo": args.algo, "files": entries}
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote manifest ({len(entries)} files) -> {out_path}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest).resolve()
    if not manifest_path.is_file():
        print(f"Error: manifest not found: {manifest_path}", file=sys.stderr)
        return 1
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = Path(args.root).resolve() if args.root else Path(data["root"])
    algo = data.get("algo", "sha256")
    files = data.get("files", {})

    ok = changed = missing = 0
    for rel, meta in files.items():
        fp = root / rel
        if not fp.is_file():
            print(f"[MISSING] {rel}")
            missing += 1
            continue
        actual = hash_file(fp, algo)
        if actual != meta[algo]:
            print(f"[CHANGED] {rel}")
            changed += 1
        else:
            ok += 1

    print(f"\nSummary: {ok} OK, {changed} changed, {missing} missing")
    return 1 if (changed or missing) else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hashforge", description="Checksum & bit-rot verification tool.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_hash = sub.add_parser("hash", help="Compute checksum(s) for a file or folder")
    p_hash.add_argument("path", help="File or directory to hash")
    p_hash.add_argument("--algo", default="sha256", choices=["sha256", "sha512", "sha1", "md5"])
    p_hash.set_defaults(func=cmd_hash)

    p_man = sub.add_parser("manifest", help="Create a JSON integrity manifest for a folder")
    p_man.add_argument("dir", help="Root directory to snapshot")
    p_man.add_argument("-o", "--output", default="hashforge-manifest.json", help="Output JSON path")
    p_man.add_argument("--algo", default="sha256", choices=["sha256", "sha512"])
    p_man.set_defaults(func=cmd_manifest)

    p_ver = sub.add_parser("verify", help="Verify files against a HashForge manifest")
    p_ver.add_argument("manifest", help="Path to manifest JSON")
    p_ver.add_argument("--root", help="Override root directory")
    p_ver.set_defaults(func=cmd_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
