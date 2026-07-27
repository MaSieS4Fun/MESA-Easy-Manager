# MESA Easy Manager


<img width="1068" height="851" alt="mesaa" src="https://github.com/user-attachments/assets/9beedab8-9273-4e5a-95ed-1389e6985a23" />



GTK application for **aarch64 Linux** (Adreno / Turnip) that switches **only**:

```text
/usr/lib/aarch64-linux-gnu/libvulkan_freedreno.so
```

It does **not** replace the rest of the system Mesa stack.

Designed for devices such as the **AYN Odin 2 (QCS8550 - QCS8750 / Adreno 740 - 830)**, where some games and emulators work better on specific Mesa releases.

---

## Features

- Lists official Mesa releases **≥ 25.0.0** from [mesa3d.org](https://mesa3d.org/) ([release notes](https://docs.mesa3d.org/relnotes.html))
- Warns when a new release is not yet stored under `~/MESA-Drivers/`
- Compiles `libvulkan_freedreno.so` from the official Mesa archive and stores it locally
- Before each **Compile** / **Recompile**, checks community patches from **Batocera** and **ROCKNIX** and asks whether to apply them
- **Install** replaces the system library (password via Polkit / `pkexec`)
- **Restore MESA system default** restores the original system library
- No password prompt when opening the app — only when replacing the system library

---

## Patch sources (attribution)

Optional patches applied at compile time are downloaded from these upstream projects. **MESA Easy Manager does not claim authorship of those patches.**

### 1. Batocera Custom Qualcomm Builds

| | |
| --- | --- |
| Project | [suckbluefrog/Batocera-Custom-Qualcomm-Builds](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds) |
| Path | [`board/batocera/patches/mesa3d`](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/tree/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/patches/mesa3d) |
| Commit | [`2457d95627e061cd544efdddbf99e237456ab2a9`](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/tree/2457d95627e061cd544efdddbf99e237456ab2a9) |
| Patch | [`001-fix-freedreno-vulkan.patch`](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/blob/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/patches/mesa3d/001-fix-freedreno-vulkan.patch) |
| Purpose | Soft Vulkan submit/sync fix in `tu_knl_drm_msm.cc` (critical for Adreno 7XX / `vkcube`) |

### 2. ROCKNIX

| | |
| --- | --- |
| Project | [ROCKNIX/distribution](https://github.com/ROCKNIX/distribution) |
| Branch | [`next`](https://github.com/ROCKNIX/distribution/tree/next) |
| Path | [`projects/ROCKNIX/packages/graphics/mesa/patches/SM8550`](https://github.com/ROCKNIX/distribution/tree/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8550) |
| Patch | [`0001-freedreno-ir3-vulkan-disable-bindless-ubo-const-lowering.patch`](https://github.com/ROCKNIX/distribution/blob/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8550/0001-freedreno-ir3-vulkan-disable-bindless-ubo-const-lowering.patch) |
| Purpose | IR3 bindless UBO const-lowering fix for SM8550 SM8750 / Adreno 740 - 830 |

### Recommended combination

For Adreno 740 (SM8550), apply **both**:

1. Batocera `001-fix-freedreno-vulkan.patch`
2. ROCKNIX bindless UBO patch

ROCKNIX alone is often incomplete. When you choose **Apply patches & compile**, the app fetches and applies the current files from both sources (deduplicated by content).

Skipping patches may cause graphical glitches or broken Vulkan. Applying patches can also make some titles worse — use **Recompile** to try the other choice.

Related upstream issue (context for Adreno 7XX Turnip regressions):  
[mesa#14656](https://gitlab.freedesktop.org/mesa/mesa/-/issues/14656)

See also [docs/PATCH_SOURCES.md](docs/PATCH_SOURCES.md).

---

## Requirements

- Linux **aarch64**
- Python **3.10+**
- GTK 3 + PyGObject (`python3-gi`, `gir1.2-gtk-3.0`)
- PolicyKit (`pkexec`) for install/restore
- For compile: `meson`, `ninja`, `gcc`, and Mesa build dependencies

### Debian / Armbian

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 policykit-1 \
  meson ninja-build build-essential python3-mako python3-yaml \
  libdrm-dev libexpat1-dev libwayland-dev wayland-protocols \
  libx11-dev libxext-dev libxdamage-dev libx11-xcb-dev \
  libxcb-glx0-dev libxcb-shm0-dev libxcb-dri2-0-dev \
  libxcb-dri3-dev libxcb-present-dev libxcb-sync-dev \
  libxshmfence-dev zlib1g-dev libzstd-dev
```

Exact `-dev` packages can vary by Mesa version; install whatever Meson reports as missing.

---

## Quick start

```bash
git clone https://github.com/MaSieS4Fun/MESA-Easy-Manager.git
cd MESA-Easy-Manager
python3 run.py
```

Or:

```bash
python3 -m mesa_easy_manager
```

### AppImage

```bash
./packaging/build-appimage.sh
chmod +x dist/MESA_Easy_Manager-*-*.AppImage
./dist/MESA_Easy_Manager-*-*.AppImage
```

The AppImage bundles application code. Host packages still required:

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 policykit-1
```

---

## Local driver store

```text
~/MESA-Drivers/
  original-system-lib/
    libvulkan_freedreno.so   # backup of the system library (first change only)
  25.3.6/
    libvulkan_freedreno.so
  26.0.8/
    libvulkan_freedreno.so
  26.1.5/
    libvulkan_freedreno.so
```

---

## How it works

### Install

1. On the first change, the current system library is copied to `~/MESA-Drivers/original-system-lib/` (read-only; no root).
2. `pkexec` runs `scripts/mesa_easy_privileged.py` to replace `/usr/lib/aarch64-linux-gnu/libvulkan_freedreno.so`.
3. Later installs overwrite the system file with another stored build; the original backup is kept.

### Restore

**Restore MESA system default** copies the backup back with `pkexec`.

Restart Vulkan apps (or the session) after switching.

### Compile

1. Downloads `https://archive.mesa3d.org/mesa-<version>.tar.xz`
2. Optionally applies Batocera + ROCKNIX patches (user choice)
3. Configures a minimal Meson build (`-Dvulkan-drivers=freedreno`, `-Dfreedreno-kmds=msm`)
4. Builds and stores `libvulkan_freedreno.so` under `~/MESA-Drivers/<version>/`
5. Deletes the temporary build directory under `~/.cache/mesa-easy-manager/build/`

---

## Safety

- Only `libvulkan_freedreno.so` is modified on the system
- The privileged helper refuses any destination other than that path
- Authentication is required for install and restore only

---

## Project layout

```text
mesa_easy_manager/     # Python application (GTK UI + core logic)
scripts/               # pkexec helper for install/restore
packaging/             # AppImage build (AppRun, desktop, icon, script)
docs/                  # Extra documentation
```

---

## Disclaimer

Use at your own risk. Replacing GPU driver libraries can break rendering or Vulkan applications. Keep the **Restore MESA system default** backup available. Community patches come from third-party projects and may change over time.

---

## License

This project is licensed under the [MIT License](LICENSE).

Third-party patches remain under their respective upstream licenses and copyrights (see [docs/PATCH_SOURCES.md](docs/PATCH_SOURCES.md)).

## Credits

- [Mesa 3D](https://mesa3d.org/) — Freedreno / Turnip Vulkan driver
- [ROCKNIX](https://github.com/ROCKNIX/distribution) — SM8550 Mesa patches
- [Batocera Custom Qualcomm Builds](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds) — Freedreno Vulkan sync patch
