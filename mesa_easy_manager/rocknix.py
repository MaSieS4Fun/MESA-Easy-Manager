"""Fetch community Mesa patches (ROCKNIX + Batocera) per SoC profile."""

from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from .constants import USER_AGENT

ROCKNIX_REPO = "ROCKNIX/distribution"
ROCKNIX_REF = "next"
ROCKNIX_PATCHES_ROOT = "projects/ROCKNIX/packages/graphics/mesa/patches"

BATOCERA_REPO = "suckbluefrog/Batocera-Custom-Qualcomm-Builds"
BATOCERA_REF = "2457d95627e061cd544efdddbf99e237456ab2a9"

# Legacy SM8550 Batocera path (kernel-7 / Adreno 740 sync + UBO set).
BATOCERA_SM8550_ROOT = "board/batocera/patches/mesa3d"
# SM8750 / Adreno 830 chip-id patches live under the Qualcomm board tree.
BATOCERA_SM8750_ROOT = "board/batocera/qualcomm/sm8750/patches/mesa3d"

DEFAULT_PLATFORM = "SM8550"


class CompileProfile(Enum):
    GENERIC = "generic"
    SM8550 = "SM8550"
    SM8750 = "SM8750"


PROFILE_LABELS = {
    CompileProfile.GENERIC: "Generic (no device patches)",
    CompileProfile.SM8550: "SM8550 (Odin 2, Thor, R-Pocket 6)",
    CompileProfile.SM8750: "SM8750 (Odin 3)",
}


@dataclass(frozen=True)
class PlatformSources:
    platform: str
    rocknix_url: str
    batocera_url: str
    batocera_root: str
    devices: str


def platform_sources(platform: str) -> PlatformSources:
    rocknix_url = (
        f"https://github.com/{ROCKNIX_REPO}/tree/{ROCKNIX_REF}/"
        f"{ROCKNIX_PATCHES_ROOT}/{platform}"
    )
    if platform == "SM8750":
        batocera_root = BATOCERA_SM8750_ROOT
        devices = "Odin 3 (SM8750 / Adreno 830)"
    else:
        batocera_root = BATOCERA_SM8550_ROOT
        devices = "Odin 2, Thor, R-Pocket 6 (SM8550 / Adreno 740)"
    batocera_url = (
        f"https://github.com/{BATOCERA_REPO}/tree/{BATOCERA_REF}/{batocera_root}"
    )
    return PlatformSources(
        platform=platform,
        rocknix_url=rocknix_url,
        batocera_url=batocera_url,
        batocera_root=batocera_root,
        devices=devices,
    )


# Backwards-compatible module-level URLs (SM8550 default).
_default = platform_sources(DEFAULT_PLATFORM)
ROCKNIX_PATCHES_URL = _default.rocknix_url
BATOCERA_PATCHES_URL = _default.batocera_url
BATOCERA_PATCHES_ROOT = _default.batocera_root
PATCH_SOURCES_SUMMARY = (
    f"Batocera: {_default.batocera_url}\n"
    f"ROCKNIX:  {_default.rocknix_url}"
)


def patch_sources_summary(platform: str) -> str:
    src = platform_sources(platform)
    return f"Batocera: {src.batocera_url}\nROCKNIX:  {src.rocknix_url}"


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


RocknixPatch = MesaPatch


class PatchFetchError(RuntimeError):
    pass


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


def fetch_batocera_patches(platform: str = DEFAULT_PLATFORM) -> list[MesaPatch]:
    src = platform_sources(platform)
    return _list_github_patches(
        repo=BATOCERA_REPO,
        ref=BATOCERA_REF,
        root=src.batocera_root,
        source="batocera",
    )


def fetch_patches(platform: str = DEFAULT_PLATFORM) -> list[MesaPatch]:
    """
    Collect community patches for SM8550 or SM8750.

    SM8550: Batocera Vulkan sync fix + ROCKNIX bindless UBO (Adreno 740).
    SM8750: Batocera + ROCKNIX a830 chip-id patches (Adreno 830 / Odin 3).
    """
    if platform not in {"SM8550", "SM8750"}:
        raise PatchFetchError(f"Unsupported patch platform: {platform}")

    errors: list[str] = []
    collected: list[MesaPatch] = []

    try:
        collected.extend(fetch_batocera_patches(platform))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"Batocera: {exc}")

    try:
        collected.extend(fetch_rocknix_patches(platform))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"ROCKNIX: {exc}")

    if not collected and errors:
        raise PatchFetchError("; ".join(errors))

    unique: list[MesaPatch] = []
    seen_content: set[str] = set()
    seen_names: set[str] = set()
    for patch in collected:
        try:
            blob = _http_bytes(patch.download_url)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"download {patch.label}: {exc}")
            continue
        digest = hashlib.sha256(blob).hexdigest()
        if digest in seen_content:
            continue
        # Same filename from Batocera + ROCKNIX (e.g. SM8750 a830) — keep first
        # (Batocera is collected first) so we do not apply two near-identical hunks.
        if patch.name in seen_names:
            continue
        seen_content.add(digest)
        seen_names.add(patch.name)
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
