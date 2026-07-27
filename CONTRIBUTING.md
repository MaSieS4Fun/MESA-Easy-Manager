# Contributing

Thanks for your interest in improving MESA Easy Manager.

## Scope

This project targets **aarch64** Linux devices with Qualcomm Adreno GPUs
(especially SM8550 / Adreno 740 and SM8750 / Adreno 830), and intentionally
replaces **only** `libvulkan_freedreno.so`.

## Development

```bash
python3 run.py
```

Runtime deps: `python3-gi`, `gir1.2-gtk-3.0`, `policykit-1`.

For **devel** compile tests, also install `git` and Mesa build dependencies
(see README **Requirements**).

## Patches

Do not vendor community patches into this repository unless necessary.

- Prefer fetching from the upstream sources documented in
  [docs/PATCH_SOURCES.md](docs/PATCH_SOURCES.md).
- If a source URL or commit pin must change, update:
  - `mesa_easy_manager/rocknix.py`
  - `docs/PATCH_SOURCES.md`
  - the **Patch sources** section in `README.md`
- Compile profiles (`Generic`, `SM8550`, `SM8750`) are defined in
  `mesa_easy_manager/rocknix.py` (`CompileProfile`) and the GTK flow in
  `mesa_easy_manager/ui.py`.
- Always keep clear attribution to **Batocera** and **ROCKNIX** (and any new sources).

## AppImage

```bash
./packaging/build-appimage.sh
```

See [docs/RELEASING.md](docs/RELEASING.md) for the full GitHub release checklist.

## Language

- Application UI and documentation: **English**
- Commit messages: concise, imperative English preferred
