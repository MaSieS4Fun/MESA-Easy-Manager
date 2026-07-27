# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.5.0] - 2026-07-27

### Added

- **Compile profiles** when building:
  - **Generic** — stock Mesa, no device patches
  - **SM8550** — Odin 2 / Thor / R-Pocket 6 (Batocera + ROCKNIX SM8550)
  - **SM8750** — Odin 3 (Batocera + ROCKNIX SM8750)
- **devel** entry at the top of the version list (rolling Mesa git tip)
- Instability warnings before compiling or installing **devel**
- SM8750 patch fetching from Batocera and ROCKNIX upstream trees
- Patch deduplication by content hash; same filename from both mirrors keeps the Batocera copy (SM8750 a830 patch)

### Changed

- SM8550 patch flow unchanged in behaviour, but now selected explicitly via profile
- Documentation expanded for profiles, devel, and SM8750 attribution

### Requirements

- **devel** builds need `git` on the host (shallow clone of Mesa upstream)

## [1.0.0] - 2026-07-26

### Added

- GTK app to list, compile, install, and restore `libvulkan_freedreno.so`
- Mesa releases ≥ 25.0.0 from official release notes
- Optional Batocera + ROCKNIX SM8550 patches at compile time
- Local store under `~/MESA-Drivers/` with original-system-lib backup
- Privileged install/restore via `pkexec`
- AppImage packaging for aarch64

[1.5.0]: https://github.com/MaSieS4Fun/MESA-Easy-Manager/compare/v1.0.0...v1.5.0
[1.0.0]: https://github.com/MaSieS4Fun/MESA-Easy-Manager/releases/tag/v1.0.0
