# Patch sources and attribution

MESA Easy Manager can optionally apply community Mesa patches when compiling
`libvulkan_freedreno.so` for Adreno / SM8550 devices.

Those patches are **not authored by this project**. They are fetched at compile
time from the upstream repositories below. Always credit the original authors
and projects.

---

## Batocera Custom Qualcomm Builds

**Repository:**  
https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds

**Pinned tree used by this app:**  
https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/tree/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/patches/mesa3d

**Commit:**  
`2457d95627e061cd544efdddbf99e237456ab2a9`

**Patch file:**

| File | Direct link |
| --- | --- |
| `001-fix-freedreno-vulkan.patch` | [view on GitHub](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/blob/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/patches/mesa3d/001-fix-freedreno-vulkan.patch) |

**What it does:**  
Soft-fix for Freedreno / Turnip Vulkan submit synchronization in
`src/freedreno/vulkan/tu_knl_drm_msm.cc` (sets `extra_wait_count` /
`extra_signal_count` to `0`). This is important on Adreno 7XX with recent Mesa;
without it, simple tests such as `vkcube` may abort.

**Raw download URL pattern used by the app:**

```text
https://raw.githubusercontent.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/patches/mesa3d/<file>.patch
```

---

## ROCKNIX

**Repository:**  
https://github.com/ROCKNIX/distribution

**Branch:** `next`

**Patch directory:**  
https://github.com/ROCKNIX/distribution/tree/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8550

**Patch file (current):**

| File | Direct link |
| --- | --- |
| `0001-freedreno-ir3-vulkan-disable-bindless-ubo-const-lowering.patch` | [view on GitHub](https://github.com/ROCKNIX/distribution/blob/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8550/0001-freedreno-ir3-vulkan-disable-bindless-ubo-const-lowering.patch) |

**What it does:**  
Adjusts bindless UBO const handling in
`src/freedreno/ir3/ir3_nir_analyze_ubo_ranges.c` for SM8550 / Adreno 740.

**Raw download URL pattern used by the app:**

```text
https://raw.githubusercontent.com/ROCKNIX/distribution/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8550/<file>.patch
```

ROCKNIX may add or remove patches over time. The app lists whatever `.patch`
files are present in that folder when you compile.

---

## How MESA Easy Manager uses them

1. Before **Compile** / **Recompile**, the UI queries both GitHub sources.
2. The dialog shows **both URLs** and the patch files found, grouped by source.
3. If you choose **Apply patches & compile**, the app downloads and applies them
   (Batocera first, then ROCKNIX), then builds Mesa.
4. If you choose **Compile without patches**, stock Mesa sources are used.

Identical patch contents from different mirrors are deduplicated by SHA-256.

---

## Related Mesa upstream context

- Issue: [mesa#14656](https://gitlab.freedesktop.org/mesa/mesa/-/issues/14656)  
  Turnip / Adreno 7 series regressions discussed upstream.
- Mesa releases / archives:  
  https://mesa3d.org/ · https://docs.mesa3d.org/relnotes.html · https://archive.mesa3d.org/

---

## License note

This application's own code is MIT-licensed (see [LICENSE](../LICENSE)).

Batocera and ROCKNIX patches remain under the copyright and license terms of
their respective upstream projects. Do not relicense or strip attribution when
redistributing builds that include those patches.
