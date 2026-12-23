#!/usr/bin/env python3
"""Update specs whose upstream publishes version tags but no GitHub release.

The updater action only follows GitHub releases, so these specs are on its
ignore list and handled here. It also keeps superfile's library sources in step
with the version that the action has already updated. Each update becomes its own commit. Nothing is
pushed. Run from the repository root.
"""
import json
import pathlib
import re
import subprocess
import sys
import urllib.request

TAG = re.compile(r"refs/tags/v(\d+)\.(\d+)\.(\d+)$")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "autocopr"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode()


def latest_version(repo):
    refs = subprocess.run(
        ["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}"],
        check=True, capture_output=True, text=True, timeout=120,
    ).stdout
    versions = [tuple(map(int, m.groups())) for m in map(TAG.search, refs.splitlines()) if m]
    if not versions:
        raise ValueError(f"no vX.Y.Z tags in {repo}")
    return max(versions)


def substitute(pattern, value, text):
    text, count = re.subn(pattern, lambda m: m[1] + value, text, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"expected one match for {pattern!r}, found {count}")
    return text


def update_ghostty(text, version):
    """Use the Zig release that this ghostty version asks for."""
    # The archive can appear later than the tag. Fail until it exists, so that
    # the next run tries again instead of starting a build that cannot work.
    archive = f"https://release.files.ghostty.org/{version}/ghostty-{version}.tar.gz"
    urllib.request.urlopen(
        urllib.request.Request(archive, method="HEAD", headers={"User-Agent": "autocopr"}), timeout=60
    ).close()
    manifest = fetch(f"https://raw.githubusercontent.com/ghostty-org/ghostty/v{version}/build.zig.zon")
    match = re.search(r'\.minimum_zig_version\s*=\s*"(\d+\.\d+\.\d+)"', manifest)
    if not match:
        raise ValueError("no released Zig version in ghostty's build.zig.zon")
    zig = match[1]
    downloads = json.loads(fetch("https://ziglang.org/download/index.json"))[zig]
    text = substitute(r"^(%global zigver ).*$", zig, text)
    for arch in ("x86_64", "aarch64"):
        checksum = downloads[f"{arch}-linux"]["shasum"]
        if not re.fullmatch(r"[0-9a-f]{64}", checksum):
            raise ValueError(f"unexpected Zig checksum for {arch}")
        text = substitute(rf"^(%global zig_sha256_{arch} ).*$", checksum, text)
    return text


PACKAGES = {
    "ghostty": ("ghostty-org/ghostty", update_ghostty),
    "lucky-commit": ("not-an-aardvark/lucky-commit", None),
}


def update(name, repo, extra):
    spec = pathlib.Path(f"{name}.spec")
    text = spec.read_text(encoding="utf-8")
    current = re.search(r"^Version:\s*(\d+)\.(\d+)\.(\d+)\s*$", text, re.MULTILINE)
    if not current:
        raise ValueError("no X.Y.Z version in the spec")
    latest = latest_version(repo)
    if latest <= tuple(map(int, current.groups())):
        print(f"{name}: up to date")
        return
    version = ".".join(map(str, latest))
    text = substitute(r"^(Version:\s*).*$", version, text)
    text = substitute(r"^(Release:\s*).*$", "1%{?dist}", text)
    if extra:
        text = extra(text, version)
    spec.write_text(text, encoding="utf-8")
    subprocess.run(["git", "commit", "--quiet", "-m", f"Update {name} to {version}", "--", str(spec)], check=True)
    print(f"{name}: updated to {version}")


def sync_superfile():
    """Match the bundled library sources to the packaged superfile version."""
    spec = pathlib.Path("superfile.spec")
    text = spec.read_text(encoding="utf-8")
    version = re.search(r"^Version:\s*(\S+)\s*$", text, re.MULTILINE)[1]
    modules = fetch(f"https://raw.githubusercontent.com/yorukot/superfile/v{version}/go.mod")
    updated = text
    for macro, module in (
        ("go_exiftool_version", "github.com/barasher/go-exiftool"),
        ("go_zoxide_version", "github.com/lazysegtree/go-zoxide"),
    ):
        match = re.search(rf"^\s*(?:require\s+)?{re.escape(module)} v(\d+\.\d+\.\d+)\s*(?://.*)?$", modules, re.MULTILINE)
        if not match:
            raise ValueError(f"no released version of {module} in go.mod")
        updated = substitute(rf"^(%global {macro} ).*$", match[1], updated)
    if updated == text:
        print("superfile libraries: up to date")
        return
    spec.write_text(updated, encoding="utf-8")
    subprocess.run(["git", "commit", "--quiet", "-m", "Update superfile library sources", "--", str(spec)], check=True)
    print("superfile libraries: updated")


def main():
    failed = False
    for name, (repo, extra) in PACKAGES.items():
        try:
            update(name, repo, extra)
        except Exception as error:  # one broken upstream must not block the others
            print(f"::error::{name}: {error}")
            failed = True
    try:
        sync_superfile()
    except Exception as error:
        print(f"::error::superfile: {error}")
        failed = True
    return failed


if __name__ == "__main__":
    sys.exit(main())
