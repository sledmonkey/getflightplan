"""server.json is the listing for the official MCP Registry.

At publish, the registry reads the PyPI release that server.json names and
looks for the `mcp-name:` marker in its description, which is the README. So
the file, the package version, and the README must agree.
"""

import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LISTING = json.loads((ROOT / "server.json").read_text())


def _package_version() -> str:
    with open(ROOT / "pyproject.toml", "rb") as f:
        return tomllib.load(f)["project"]["version"]


def test_listing_names_this_release():
    version = _package_version()
    assert LISTING["version"] == version
    assert [p["version"] for p in LISTING["packages"]] == [version]


def test_readme_carries_the_ownership_marker():
    """The marker needs a boundary after the name: here, the comment close."""
    readme = (ROOT / "README.md").read_text()
    assert f"<!-- mcp-name: {LISTING['name']} -->" in readme


def test_listing_fits_the_registry_limits():
    assert re.fullmatch(r"[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+", LISTING["name"])
    assert 1 <= len(LISTING["description"]) <= 100
    assert len(LISTING["title"]) <= 100


def test_listing_starts_the_server_with_the_mcp_subcommand():
    """A bare `getflightplan` prints help and exits (see the README)."""
    package = LISTING["packages"][0]
    assert package["registryType"] == "pypi"
    assert package["identifier"] == "getflightplan"
    assert package["packageArguments"] == [{"type": "positional", "value": "mcp"}]
    assert package["transport"] == {"type": "stdio"}


def test_listing_names_the_hosted_connector():
    assert LISTING["remotes"] == [
        {"type": "streamable-http", "url": "https://api.getflightplan.com/mcp"}
    ]
