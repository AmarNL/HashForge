# HashForge

> **Guide & Preview:** [amarnl.github.io/guides/hashforge.html](https://amarnl.github.io/guides/hashforge.html) · **Hub:** [amarnl.github.io](https://amarnl.github.io/)

> **Status:** `v0.1.0` — Working Python CLI (stdlib only, no dependencies)

Fast native checksum & bit-rot verifier (`SHA-256`, `SHA-512`, `SHA-1`, `MD5`) for downloads and NAS backup folders.

## Usage

```bash
python src/main.py hash ./path/to/file_or_dir --algo sha256
python src/main.py manifest ./backup_dir -o manifest.json
python src/main.py verify manifest.json
```

## Planned Features

- Multi-algorithm checksums (`SHA-256`, `SHA-512`, `BLAKE3`)
- Verify `.iso`, `.dmg`, `.exe`, and firmware `.bin` downloads against checksum files
- Recursive folder manifest creation & bit-rot detection for NAS backups
