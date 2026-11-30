#!/usr/bin/env python3
"""Package the public connector files without Clasp backend or local files."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "plugin.json",
    "mcp.json",
    ".claude-plugin/plugin.json",
    ".mcp.json",
    "skills/field-service/SKILL.md",
    "assets/icon.png",
    "README.md",
    "LICENSE",
)
ENDPOINT = "https://mcp.clasp.pro/mcp"
SCHEMA_BASE = "https://agent-plugins.org/schemas/1.0.0/"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def build(output: Path) -> Path:
    contents = {}
    for relative in FILES:
        path = ROOT / relative
        require(not any(p.is_symlink() for p in (path, *path.parents)),
                f"Symlinks are not allowed: {relative}")
        require(path.resolve().is_relative_to(ROOT), f"Path escapes package: {relative}")
        contents[relative] = path.read_bytes()

    manifest = json.loads(contents["plugin.json"])
    claude_manifest = json.loads(contents[".claude-plugin/plugin.json"])
    version = manifest["version"]
    require(isinstance(version, str) and re.fullmatch(r"\d+\.\d+\.\d+", version),
            "Version must be a numeric semantic version")
    require(manifest["name"] == claude_manifest["name"] == "clasp",
            "Manifest names must match")
    require(claude_manifest["version"] == version, "Manifest versions must match")
    require(manifest["$schema"] == SCHEMA_BASE + "plugin.schema.json",
            "Root manifest must declare Agent Plugins 1.0.0")
    require(json.loads(contents["mcp.json"]) == {
        "$schema": SCHEMA_BASE + "mcp.schema.json",
        "mcpServers": {"clasp": {"type": "streamable-http", "url": ENDPOINT}},
    }, "Root MCP configuration must use the fixed Clasp Streamable HTTP endpoint")
    require(json.loads(contents[".mcp.json"]) == {
        "mcpServers": {"clasp": {"type": "http", "url": ENDPOINT}},
    }, "Claude MCP configuration must use the fixed Clasp HTTP endpoint")

    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"clasp-{version}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for relative, content in contents.items():
            info = zipfile.ZipInfo(relative, date_time=(2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, content)
    with zipfile.ZipFile(archive) as bundle:
        require(tuple(bundle.namelist()) == FILES, "Unexpected archive contents")
        require(bundle.testzip() is None, "Archive integrity check failed")
        require(all(bundle.read(name) == content for name, content in contents.items()),
                "Archive content mismatch")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(
        f"{digest}  {archive.name}\n", encoding="utf-8"
    )
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    print(build(parser.parse_args().output))
