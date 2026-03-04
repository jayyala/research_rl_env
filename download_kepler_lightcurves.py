#!/usr/bin/env python3
"""Download a subset of Kepler light curve FITS files from MAST.

The script fetches the first N long-cadence light curve files (``*_llc.fits``)
for a fixed list of Kepler Input Catalog (KIC) targets and stores them under:

    data/lightcurves/<KIC_ID>/

Example output path:

    data/lightcurves/11904151/kplr011904151-2010174085026_llc.fits

Only individual FITS files are downloaded. Large archive files such as tarballs
are ignored.
"""

from __future__ import annotations

import argparse
import ssl
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from urllib.parse import urljoin
from urllib.error import HTTPError, URLError
from urllib.request import HTTPSHandler, OpenerDirector, build_opener


BASE_URL = "https://archive.stsci.edu/pub/kepler/lightcurves/"
DEFAULT_OUTPUT_ROOT = Path("data/lightcurves")
USER_AGENT = "kepler-lightcurve-downloader/1.0 (pure stdlib downloader)"
KIC_IDS = [
    11904151,
    6541920,
    8644288,
    6850504,
    8478994,
    9002278,
    11442793,
    8120608,
]


class DirectoryLinkParser(HTMLParser):
    """Collect link targets from a simple HTML directory listing."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return

        for name, value in attrs:
            if name.lower() == "href" and value:
                self.links.append(value)
                break


def build_http_opener(insecure: bool = False) -> OpenerDirector:
    """Create an HTTP opener with a custom user-agent."""

    if insecure:
        # Some local Python builds are missing a CA bundle. This mode allows
        # downloads to proceed when the user explicitly opts out of cert checks.
        ssl_context = ssl._create_unverified_context()
        opener = build_opener(HTTPSHandler(context=ssl_context))
    else:
        opener = build_opener()
    opener.addheaders = [("User-Agent", USER_AGENT)]
    return opener


def normalize_kic_id(kic_id: int | str) -> str:
    """Return the 9-digit zero-padded KIC string used by MAST paths."""

    return f"{int(kic_id):09d}"


def build_directory_url(kic_id: int | str) -> str:
    """Return the MAST directory URL for a single KIC target."""

    padded = normalize_kic_id(kic_id)
    return urljoin(BASE_URL, f"{padded[:4]}/{padded}/")


def parse_directory_links(html_text: str) -> list[str]:
    """Extract all href values from the directory listing HTML."""

    parser = DirectoryLinkParser()
    parser.feed(html_text)
    return parser.links


def select_llc_fits_files(links: Iterable[str]) -> list[str]:
    """Keep only long-cadence FITS files and return them in stable order."""

    fits_files = {
        link.split("?", 1)[0]
        for link in links
        if link.lower().endswith("_llc.fits")
    }
    return sorted(fits_files)


def fetch_directory_listing(opener: OpenerDirector, directory_url: str) -> list[str]:
    """Download and parse the HTML directory listing for a KIC directory."""

    with opener.open(directory_url, timeout=30) as response:
        html_bytes = response.read()
        charset = response.headers.get_content_charset() or "utf-8"
    return parse_directory_links(html_bytes.decode(charset, errors="replace"))


def download_file(
    opener: OpenerDirector,
    file_url: str,
    destination: Path,
    retries: int = 3,
) -> None:
    """Stream a file to disk with a few manual retries around the request."""

    if destination.exists():
        print(f"  Skipping existing file: {destination.name}", flush=True)
        return

    destination.parent.mkdir(parents=True, exist_ok=True)

    for attempt in range(1, retries + 1):
        try:
            with opener.open(file_url, timeout=60) as response:
                with destination.open("wb") as handle:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        handle.write(chunk)
            print(f"  Downloaded: {destination.name}", flush=True)
            return
        except (HTTPError, URLError, OSError, TimeoutError) as exc:
            if destination.exists():
                destination.unlink()

            if attempt == retries:
                raise RuntimeError(f"Failed to download {file_url}") from exc

            wait_seconds = attempt
            print(
                f"  Download failed ({exc}); retrying in {wait_seconds}s "
                f"[attempt {attempt}/{retries}]",
                flush=True,
            )
            time.sleep(wait_seconds)


def download_lightcurves_for_kic(
    opener: OpenerDirector,
    kic_id: int,
    output_root: Path,
    files_per_star: int,
) -> None:
    """Fetch the first N LLC FITS files for one target star."""

    directory_url = build_directory_url(kic_id)
    output_dir = output_root / str(kic_id)

    print(f"Processing KIC {kic_id}", flush=True)
    print(f"  Directory: {directory_url}", flush=True)

    links = fetch_directory_listing(opener, directory_url)
    fits_files = select_llc_fits_files(links)

    if not fits_files:
        print("  No _llc.fits files found", flush=True)
        return

    selected_files = fits_files[:files_per_star]
    print(
        f"  Found {len(fits_files)} LLC FITS files; downloading {len(selected_files)}",
        flush=True,
    )

    for filename in selected_files:
        file_url = urljoin(directory_url, filename)
        destination = output_dir / filename
        download_file(opener, file_url, destination)


def parse_args() -> argparse.Namespace:
    """Parse optional CLI arguments."""

    parser = argparse.ArgumentParser(
        description="Download Kepler long-cadence light curve FITS files from MAST.",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=DEFAULT_OUTPUT_ROOT,
        help="Directory where light curves will be saved (default: data/lightcurves)",
    )
    parser.add_argument(
        "--files-per-star",
        type=int,
        default=12,
        help="Number of *_llc.fits files to download per KIC target (default: 12)",
    )
    parser.add_argument(
        "--insecure",
        action="store_true",
        help="Disable TLS certificate verification if the local Python CA bundle is missing",
    )
    return parser.parse_args()


def main() -> int:
    """Entry point for command-line execution."""

    args = parse_args()
    if args.files_per_star < 1:
        print("--files-per-star must be at least 1", file=sys.stderr)
        return 2

    opener = build_http_opener(insecure=args.insecure)
    args.output_root.mkdir(parents=True, exist_ok=True)

    if args.insecure:
        print("WARNING: TLS certificate verification is disabled for this run.", flush=True)

    failures: list[str] = []

    for kic_id in KIC_IDS:
        try:
            download_lightcurves_for_kic(
                opener=opener,
                kic_id=kic_id,
                output_root=args.output_root,
                files_per_star=args.files_per_star,
            )
        except Exception as exc:  # noqa: BLE001
            message = f"KIC {kic_id}: {exc}"
            failures.append(message)
            print(f"  ERROR: {message}", file=sys.stderr, flush=True)

    if failures:
        print("\nCompleted with errors:", file=sys.stderr, flush=True)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr, flush=True)
        return 1

    print("\nAll requested downloads completed successfully.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
