from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
FILES = [ROOT / "assets/css/main.css", ROOT / "assets/css/responsive.css"]

SELECTORS = [
    ".stitch-border",
    ".fabric-section-subtitle",
    ".btn-card-quote",
    ".btn-card-quote:hover",
    ".fabric-card--featured .btn-card-quote",
    ".fabric-card--featured .btn-card-quote:hover",
    ".dobra02-cta-text",
    ".pillar-features-list",
    ".pillar-feat-item",
    ".pillar-feat-item i",
    ".color-samples-grid",
    ".color-sample-box",
    ".color-sample-box:hover",
    ".color-sample-circle",
    ".color-sample-name",
    ".scale-showcase-banner",
    ".showcase-banner-img",
    ".showcase-banner-img img",
    ".showcase-banner-content",
    ".showcase-banner-title",
    ".showcase-banner-desc",
    ".quote-simulator-section",
    ".quote-box-wrap",
    ".quote-box-wrap::before",
    ".form-grid-2",
    ".form-field",
    ".form-label",
    ".form-input, .form-select",
    ".form-input:focus, .form-select:focus",
    ".quote-preview-bar",
    ".btn-submit-whatsapp",
    ".btn-submit-whatsapp:hover",
    ".closing-tag",
]


def remove_rules(css: str, selector: str) -> tuple[str, int]:
    pattern = re.compile(rf"(?m)^\s*{re.escape(selector)}\s*\{{")
    removed = 0

    while match := pattern.search(css):
        brace = css.find("{", match.start())
        depth = 0
        cursor = brace

        while cursor < len(css):
            if css[cursor] == "{":
                depth += 1
            elif css[cursor] == "}":
                depth -= 1
                if depth == 0:
                    cursor += 1
                    break
            cursor += 1
        else:
            raise ValueError(f"Chaves desbalanceadas ao remover {selector}")

        while cursor < len(css) and css[cursor] in " \t\r\n":
            cursor += 1

        css = css[: match.start()] + css[cursor:]
        removed += 1

    return css, removed


for path in FILES:
    css = path.read_text(encoding="utf-8")
    total = 0
    for selector in SELECTORS:
        css, count = remove_rules(css, selector)
        total += count

    css = "\n".join(line[4:] if line.startswith("    ") else line for line in css.splitlines())
    path.write_text(css.rstrip() + "\n", encoding="utf-8", newline="\n")
    print(f"{path.name}: {total} regras sem uso removidas")
