# Contributing

Thanks for your interest in improving MESA Easy Manager.

## Scope

This project targets **aarch64** Linux devices with Qualcomm Adreno GPUs
(especially SM8550 / Adreno 740), and intentionally replaces **only**
`libvulkan_freedreno.so`.

## Development

```bash
python3 run.py
```

Runtime deps: `python3-gi`, `gir1.2-gtk-3.0`, `policykit-1`.

## Patches

Do not vendor community patches into this repository unless necessary.

- Prefer fetching from the upstream sources documented in
  [docs/PATCH_SOURCES.md](docs/PATCH_SOURCES.md).
- If a source URL or commit pin must change, update:
  - `mesa_easy_manager/rocknix.py`
  - `docs/PATCH_SOURCES.md`
  - the **Patch sources** section in `README.md`
- Always keep clear attribution to **Batocera** and **ROCKNIX** (and any new sources).

## AppImage

```bash
./packaging/build-appimage.sh
```

## Language

- Application UI and documentation: **English**
- Commit messages: concise, imperative English preferred
