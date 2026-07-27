# Patch sources and attribution

MESA Easy Manager can optionally apply community Mesa patches when compiling
`libvulkan_freedreno.so`. Patches depend on the **compile profile** you select:

| Profile | Devices | Patches |
| --- | --- | --- |
| **Generic** | Any | None (stock Mesa) |
| **SM8550** | Odin 2, Thor, R-Pocket 6 | Batocera + ROCKNIX SM8550 |
| **SM8750** | Odin 3 | Batocera + ROCKNIX SM8750 |

Those patches are **not authored by this project**. They are fetched at compile
time from the upstream repositories below.

---

## SM8550 (Odin 2 / Thor / R-Pocket 6)

### Batocera

**Path:**  
https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/tree/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/patches/mesa3d

**Commit:** `2457d95627e061cd544efdddbf99e237456ab2a9`

| File | Link |
| --- | --- |
| `001-fix-freedreno-vulkan.patch` | [view](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/blob/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/patches/mesa3d/001-fix-freedreno-vulkan.patch) |

Soft Vulkan submit/sync fix for Adreno 7XX (`tu_knl_drm_msm.cc`).

### ROCKNIX

**Path:**  
https://github.com/ROCKNIX/distribution/tree/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8550

| File | Link |
| --- | --- |
| `0001-freedreno-ir3-vulkan-disable-bindless-ubo-const-lowering.patch` | [view](https://github.com/ROCKNIX/distribution/blob/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8550/0001-freedreno-ir3-vulkan-disable-bindless-ubo-const-lowering.patch) |

IR3 bindless UBO const-lowering fix for SM8550 / Adreno 740.

---

## SM8750 (Odin 3)

### Batocera

**Path:**  
https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/tree/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/qualcomm/sm8750/patches/mesa3d

| File | Link |
| --- | --- |
| `0001-add-a830-chip-id.patch` | [view](https://github.com/suckbluefrog/Batocera-Custom-Qualcomm-Builds/blob/2457d95627e061cd544efdddbf99e237456ab2a9/board/batocera/qualcomm/sm8750/patches/mesa3d/0001-add-a830-chip-id.patch) |

### ROCKNIX

**Path:**  
https://github.com/ROCKNIX/distribution/tree/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8750

| File | Link |
| --- | --- |
| `0001-add-a830-chip-id.patch` | [view](https://github.com/ROCKNIX/distribution/blob/next/projects/ROCKNIX/packages/graphics/mesa/patches/SM8750/0001-add-a830-chip-id.patch) |

Adds Adreno **a830** chip id support for SM8750.

---

## How MESA Easy Manager uses them

1. On **Compile** / **Recompile**, choose **Generic**, **SM8550**, or **SM8750**.
2. **Generic** builds stock Mesa immediately (no patch fetch).
3. **SM8550** / **SM8750** fetch that platform’s Batocera + ROCKNIX patches, show both URLs, then ask:
   - Apply patches & compile
   - Compile without patches
   - Cancel
4. Identical patch contents are deduplicated by SHA-256. Same filename from
   both mirrors (typical for SM8750 `0001-add-a830-chip-id.patch`) keeps the
   Batocera copy so two near-identical hunks are not applied.

---

## Devel tip

The list always includes a top **devel** entry. Compiling it shallow-clones:

```text
https://gitlab.freedesktop.org/mesa/mesa.git
```

Stored as `~/MESA-Drivers/devel/`. This is unstable by nature; the UI warns before build/install.

---

## Related Mesa upstream context

- Issue: [mesa#14656](https://gitlab.freedesktop.org/mesa/mesa/-/issues/14656)
- Releases / archives: https://mesa3d.org/ · https://docs.mesa3d.org/relnotes.html · https://archive.mesa3d.org/

## License note

This application's own code is MIT-licensed (see [LICENSE](../LICENSE)).

Batocera and ROCKNIX patches remain under their respective upstream licenses.
