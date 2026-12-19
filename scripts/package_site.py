"""Prepare the static portfolio without changing Git or an existing deployment."""
from __future__ import annotations

import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

# Only these reviewed public files can enter the deployment artifact.
PUBLIC_FILES = (
    "index.html",
    "styles.css",
    "script.js",
    "site.webmanifest",
    ".nojekyll",
    "profile.jpg",
    "apple-touch-icon.png",
    "assets/favicon.svg",
    "assets/Resume_ParthBarahate.pdf",
)


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError("Duplicate HTML id: " + attrs["id"])
            self.ids.add(attrs["id"])
        for key in ("src", "href"):
            if key in attrs:
                self.references.append((tag, attrs[key]))


def check_reference(reference, source, *, allow_external=False):
    url = urlsplit(reference)
    if url.scheme or url.netloc:
        if allow_external and url.scheme in {"https", "mailto", "tel"}:
            return
        raise ValueError("Unsupported external reference in " + source)
    path = unquote(url.path)
    if not path:
        return
    if path.startswith("/") or "\\" in path:
        raise ValueError("Use a relative public asset path in " + source)
    target = posixpath.normpath(str(PurePosixPath(source).parent / path))
    if target not in PUBLIC_FILES:
        raise ValueError("Reference is missing from the public-file allowlist: " + target)


def validate_site(root):
    for relative in PUBLIC_FILES:
        source = root / relative
        for parent in [source, *source.parents]:
            if parent == root:
                break
            if parent.is_symlink():
                raise ValueError("Symlink is not an allowed public input: " + relative)
        if not source.is_file():
            raise ValueError("Missing public file: " + relative)
        if relative != ".nojekyll" and source.stat().st_size == 0:
            raise ValueError("Empty public file: " + relative)

    parser = References()
    parser.feed((root / "index.html").read_text(encoding="utf-8"))
    for tag, reference in parser.references:
        check_reference(reference, "index.html", allow_external=(tag == "a"))
        if reference.startswith("#") and unquote(reference[1:]) not in parser.ids:
            raise ValueError("Missing section anchor: " + reference)

    manifest = json.loads((root / "site.webmanifest").read_text(encoding="utf-8"))
    for icon in manifest.get("icons", []):
        check_reference(icon["src"], "site.webmanifest")

    css = (root / "styles.css").read_text(encoding="utf-8")
    if re.search(r"@import\b", css, re.IGNORECASE):
        raise ValueError("External stylesheet imports are not part of this static artifact")
    for match in re.finditer(r"url\(\s*([\"']?)(.*?)\1\s*\)", css, re.IGNORECASE):
        check_reference(match.group(2), "styles.css")


def package_site(root, *, temporary_root=None):
    root = Path(root).resolve()
    # Fail before creating output when any source or reference is invalid.
    validate_site(root)
    artifact = Path(tempfile.mkdtemp(prefix="portfolio-pages-", dir=temporary_root))
    try:
        artifact.chmod(0o755)
        for relative in PUBLIC_FILES:
            destination = artifact / relative
            destination.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
            shutil.copyfile(root / relative, destination)
            destination.chmod(0o644)
        # Validate the copied files too, including references under /portfolio/.
        validate_site(artifact)
    except BaseException:
        # This directory was created by this call. Source files are never removed.
        shutil.rmtree(artifact)
        raise
    return artifact


def main():
    root = Path(__file__).resolve().parents[1]
    artifact = None
    try:
        artifact = package_site(root)
        output = os.environ.get("GITHUB_OUTPUT")
        if output:
            with open(output, "a", encoding="utf-8") as stream:
                stream.write("artifact_path=" + str(artifact) + "\n")
    except (OSError, ValueError) as error:
        if artifact is not None:
            shutil.rmtree(artifact)
        print("Portfolio packaging failed: " + str(error), file=sys.stderr)
        return 1
    print("Prepared and validated public files: " + str(artifact))
    print("No branch changes, commits, pushes, or deployments were performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
