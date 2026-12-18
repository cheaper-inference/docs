"""Check the Markdown examples with Python 3.11+, Bash and Node.js."""
import argparse
import json
import re
import subprocess
import tomllib
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "https://api.cheaperinference.com/public/models"


def check_markdown(path):
    source = path.read_text(encoding="utf-8")
    if source.count("\n```") % 2:
        raise ValueError(f"Unclosed fence in {path}")
    blocks = re.findall(r"^```([\w-]*)\n(.*?)^```$", source, re.M | re.S)
    for lang, body in blocks:
        if lang == "python":
            compile(body, str(path), "exec")
        elif lang == "json":
            json.loads(body)
        elif lang == "toml":
            tomllib.loads(body)
        elif lang in ("bash", "sh", "javascript"):
            command = (["node", "--check", "--input-type=module"] if lang == "javascript"
                       else [lang, "-n"])
            subprocess.run(command, input=body, text=True, check=True)
    for link in re.findall(r"\]\(([^)]+)\)", source):
        if "://" in link or link.startswith("mailto:"):
            continue
        name, _, anchor = link.partition("#")
        target = path.parent / name if name else path
        if not target.is_file():
            raise ValueError(f"{path.name} links to missing file {link}")
        if anchor:
            headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
            slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
            if anchor not in slugs:
                raise ValueError(f"{path.name} links to missing heading {link}")
    print(f"Checked {path.name} ({len(blocks)} fenced examples)")


def get_json(url):
    with urlopen(url, timeout=30) as response:
        return json.load(response)


def check_catalog():
    models = {row["id"]: row for row in get_json(CATALOG)["models"]}
    for model_id, paths in {
        "gpt-5.4": {"/v1/chat/completions", "/v1/responses"},
        "claude-sonnet-4.6": {"/v1/messages"},
    }.items():
        row = models.get(model_id, {})
        if not paths.issubset(row.get("supported_endpoints", [])) or not row.get("supports_streaming"):
            raise ValueError(f"Review endpoint or streaming support for {model_id}")
    model = get_json(CATALOG + "/gpt-5.4-mini")
    if model["id"] != "gpt-5.4-mini" or model["model_type"] != "text":
        raise ValueError("Review the pricing example model")
    for field in ("input_per_million", "output_per_million"):
        rate = Decimal(model[field])
        if not rate.is_finite() or rate < 0:
            raise ValueError(f"Invalid rate for {field}")
    print(f"Checked {len(models)} public models and the single-model price response")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--live", action="store_true", help="Also check anonymous catalog GETs")
    args = cli.parse_args()
    config = json.loads((ROOT / "context7.json").read_text())
    if config.get("folders") != ["docs"] or not 1 <= len(config["projectTitle"]) <= 100:
        raise ValueError("Review Context7 title and documentation folder")
    if not 10 <= len(config["description"]) <= 500:
        raise ValueError("Review Context7 description")
    guides = sorted((ROOT / "docs").rglob("*.md"))
    if not guides:
        raise ValueError("No Markdown guides found")
    for page in [ROOT / "README.md", ROOT / "MAINTAINING.md", *guides]:
        check_markdown(page)
    if args.live:
        check_catalog()
