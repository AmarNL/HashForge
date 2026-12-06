# HashForge

> **Status:** Early Scaffold / Planning

Fast native checksum & signature verifier (SHA-256, SHA-512, BLAKE3, PGP/Authenticode) plus a NAS backup bit-rot scanner.

## Planned Features

- Multi-algorithm checksums (`SHA-256`, `SHA-512`, `BLAKE3`)
- Verify `.iso`, `.dmg`, `.exe`, and firmware `.bin` downloads against checksum files
- Recursive folder manifest creation & bit-rot detection for NAS backups
