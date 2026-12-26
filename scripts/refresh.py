"""Regenerate the Zed snippets from a local github/gitignore checkout."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path, help="path to a github/gitignore checkout")
    args = parser.parse_args()

    project_templates = sorted(args.upstream.glob("*.gitignore"), key=lambda path: path.name)
    global_templates = sorted((args.upstream / "Global").glob("*.gitignore"), key=lambda path: path.name)
    if not project_templates or not global_templates:
        parser.error("expected .gitignore templates at the checkout root and in Global/")

    snippets = {}
    prefixes = set()
    for template in project_templates + global_templates:
        prefix = template.name.casefold()
        if prefix in prefixes:
            parser.error(f"duplicate template name: {template.name}")
        prefixes.add(prefix)

        source = template.read_bytes().decode("utf-8").replace("\r\n", "\n")
        # Zed converts embedded carriage returns into line breaks on save.
        source = source.replace("[\r]", "[[:cntrl:]]")
        if "\r" in source:
            parser.error(f"unsupported carriage return in {template.name}")
        escaped = source.replace("\\", "\\\\").replace("$", "\\$")
        snippets[f"Use {template.name}"] = {
            "prefix": template.name,
            "description": f"GitHub gitignore: {template.relative_to(args.upstream).as_posix()}",
            "body": (escaped + "$0").split("\n"),
        }

    output_dir = Path(__file__).resolve().parents[1] / "snippets"
    catalog = (json.dumps(snippets, indent=2) + "\n").encode("utf-8")
    for filename in ("gitignore.json", "git ignore.json"):
        (output_dir / filename).write_bytes(catalog)


if __name__ == "__main__":
    main()
