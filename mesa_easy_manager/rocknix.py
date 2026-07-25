"""Fetch community Mesa patches for Adreno / SM8550 (ROCKNIX + Batocera)."""

from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from .constants import USER_AGENT

# --- ROCKNIX (SM8550) ---------------------------------------------------------
ROCKNIX_REPO = "ROCKNIX/distribution"
ROCKNIX_REF = "next"
ROCKNIX_PATCHES_ROOT = "projects/ROCKNIX/packages/graphics/mesa/patches"
DEFAULT_PLATFORM = "SM8550"

ROCKNIX_PATCHES_URL = (
    f"https://github.com/{ROCKNIX_REPO}/tree/{ROCKNIX_REF}/"
    f"{ROCKNIX_PATCHES_ROOT}/{DEFAULT_PLATFORM}"
)

# --- Batocera Custom Qualcomm builds -----------------------------------------
# Soft Vulkan submit sync fix for Adreno 7XX (kernel 7 / SM8550).
# Identical to local "kernel 7 parch/001.patch".
BATOCERA_REPO = "suckbluefrog/Batocera-Custom-Qualcomm-Builds"
BATOCERA_REF = "2457d95627e061cd544efdddbf99e237456ab2a9"
BATOCERA_PATCHES_ROOT = "board/batocera/patches/mesa3d"

BATOCERA_PATCHES_URL = (
    f"https://github.com/{BATOCERA_REPO}/tree/{BATOCERA_REF}/{BATOCERA_PATCHES_ROOT}"
)

PATCH_SOURCES_SUMMARY = (
    f"Batocera: {BATOCERA_PATCHES_URL}\n"
    f"ROCKNIX:  {ROCKNIX_PATCHES_URL}"
)


@dataclass(frozen=True)
class MesaPatch:
    """A downloadable community Mesa `.patch` file."""

    name: str
    path: str
    download_url: str
    sha: str
    size: int
    source: str  # "rocknix" | "batocera"
    content_sha256: str = ""

    @property
    def html_url(self) -> str:
        if self.source == "batocera":
            return f"https://github.com/{BATOCERA_REPO}/blob/{BATOCERA_REF}/{self.path}"
        return f"https://github.com/{ROCKNIX_REPO}/blob/{ROCKNIX_REF}/{self.path}"

    @property
    def label(self) -> str:
        return f"[{self.source}] {self.name}"


# Backwards-compatible alias used by older call sites.
RocknixPatch = MesaPatch


class PatchFetchError(RuntimeError):
    pass


# Keep old name used by UI/compiler imports.
RocknixError = PatchFetchError


def _http_json(url: str, timeout: float = 30.0) -> object:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/vnd.github+json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise PatchFetchError(f"GitHub API error {exc.code} for {url}") from exc
    except urllib.error.URLError as exc:
        raise PatchFetchError(f"Network error fetching patches: {exc}") from exc


def _http_bytes(url: str, timeout: float = 60.0) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        raise PatchFetchError(f"Download failed ({exc.code}): {url}") from exc
    except urllib.error.URLError as exc:
        raise PatchFetchError(f"Network error downloading patch: {exc}") from exc


def _list_github_patches(
    *,
    repo: str,
    ref: str,
    root: str,
    source: str,
) -> list[MesaPatch]:
    url = f"https://api.github.com/repos/{repo}/contents/{root}?ref={ref}"
    payload = _http_json(url)
    if not isinstance(payload, list):
        raise PatchFetchError(f"Unexpected GitHub API response for {source} patches")

    patches: list[MesaPatch] = []
    for item in payload:
        if not isinstance(item, dict) or item.get("type") != "file":
            continue
        name = str(item.get("name", ""))
        if not name.endswith(".patch"):
            continue
        download_url = item.get("download_url")
        if not download_url:
            download_url = (
                f"https://raw.githubusercontent.com/{repo}/{ref}/{item['path']}"
            )
        patches.append(
            MesaPatch(
                name=name,
                path=str(item["path"]),
                download_url=str(download_url),
                sha=str(item.get("sha", "")),
                size=int(item.get("size", 0) or 0),
                source=source,
            )
        )
    return patches


def fetch_rocknix_patches(platform: str = DEFAULT_PLATFORM) -> list[MesaPatch]:
    return _list_github_patches(
        repo=ROCKNIX_REPO,
        ref=ROCKNIX_REF,
        root=f"{ROCKNIX_PATCHES_ROOT}/{platform}",
        source="rocknix",
    )


def fetch_batocera_patches() -> list[MesaPatch]:
    return _list_github_patches(
        repo=BATOCERA_REPO,
        ref=BATOCERA_REF,
        root=BATOCERA_PATCHES_ROOT,
        source="batocera",
    )


def fetch_patches(platform: str = DEFAULT_PLATFORM) -> list[MesaPatch]:
    """
    Collect the known-good SM8550 / Adreno 740 community patch set.

    Required combo (same as local "kernel 7 parch"):
      1. Batocera 001-fix-freedreno-vulkan.patch  — soft vm_bind sync fix
      2. ROCKNIX bindless UBO patch                — IR3 const lowering fix

    ROCKNIX alone is NOT enough: without the Batocera Vulkan patch, Turnip often
    crashes on queue submit (e.g. vkcube assertion in demo_flush_init_cmd).

    The old full "000-fix-a740-vulkan" revert is intentionally NOT used: it is a
    heavier alternative to Batocera 001 and tends to regress more workloads.
    """
    errors: list[str] = []
    collected: list[MesaPatch] = []

    try:
        collected.extend(fetch_batocera_patches())
    except Exception as exc:  # noqa: BLE001
        errors.append(f"Batocera: {exc}")

    try:
        collected.extend(fetch_rocknix_patches(platform))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"ROCKNIX: {exc}")

    if not collected and errors:
        raise PatchFetchError("; ".join(errors))

    # Deduplicate by downloaded content hash (Batocera 001 == local 001, etc.).
    unique: list[MesaPatch] = []
    seen_content: set[str] = set()
    for patch in collected:
        try:
            blob = _http_bytes(patch.download_url)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"download {patch.label}: {exc}")
            continue
        digest = hashlib.sha256(blob).hexdigest()
        if digest in seen_content:
            continue
        seen_content.add(digest)
        unique.append(
            MesaPatch(
                name=patch.name,
                path=patch.path,
                download_url=patch.download_url,
                sha=patch.sha,
                size=patch.size or len(blob),
                source=patch.source,
                content_sha256=digest,
            )
        )

    # Prefer Batocera Vulkan fix first, then ROCKNIX / others by name.
    def sort_key(item: MesaPatch) -> tuple[int, str]:
        priority = 0 if item.source == "batocera" else 1
        return priority, item.name

    unique.sort(key=sort_key)

    if not unique:
        detail = "; ".join(errors) if errors else "no patch files found"
        raise PatchFetchError(detail)

    return unique


def download_patches(
    patches: list[MesaPatch],
    destination: Path,
) -> list[Path]:
    """Download patch files into destination; return local paths in apply order."""
    destination.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for index, patch in enumerate(patches, start=1):
        # Preserve apply order regardless of original filenames.
        target = destination / f"{index:02d}-{patch.source}-{patch.name}"
        target.write_bytes(_http_bytes(patch.download_url))
        saved.append(target)
    return saved


def summarize_patches(patches: list[MesaPatch]) -> str:
    if not patches:
        return "(none)"

    by_source: dict[str, list[MesaPatch]] = {}
    for patch in patches:
        by_source.setdefault(patch.source, []).append(patch)

    # Stable display order: Batocera first, then ROCKNIX, then anything else.
    order = ["batocera", "rocknix"]
    keys = [key for key in order if key in by_source]
    keys.extend(sorted(key for key in by_source if key not in order))

    lines: list[str] = []
    for key in keys:
        title = "Batocera" if key == "batocera" else "ROCKNIX" if key == "rocknix" else key
        lines.append(f"  {title}:")
        for patch in by_source[key]:
            lines.append(f"    • {patch.name}")
    return "\n".join(lines)
