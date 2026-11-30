from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "LP.html"


def extract_at_rule(css: str, rule_name: str) -> tuple[str, list[str]]:
    """Remove top-level at-rule blocks and return them in source order."""
    blocks: list[str] = []
    cursor = 0
    output: list[str] = []

    while True:
        start = css.find(rule_name, cursor)
        if start == -1:
            output.append(css[cursor:])
            break

        brace = css.find("{", start)
        if brace == -1:
            raise ValueError(f"Bloco incompleto encontrado para {rule_name}")

        depth = 0
        end = brace
        while end < len(css):
            if css[end] == "{":
                depth += 1
            elif css[end] == "}":
                depth -= 1
                if depth == 0:
                    end += 1
                    break
            end += 1
        else:
            raise ValueError(f"Chaves desbalanceadas em {rule_name}")

        output.append(css[cursor:start])
        blocks.append(css[start:end].strip())
        cursor = end

    return "".join(output), blocks


def add_class_for_style(html: str, style: str, class_name: str) -> str:
    pattern = re.compile(
        rf'(<[^>]+?)\s+style="{re.escape(style)}"([^>]*>)',
        flags=re.IGNORECASE,
    )

    def replace(match: re.Match[str]) -> str:
        before, after = match.groups()
        class_match = re.search(r'class="([^"]*)"', before)
        if class_match:
            classes = f'{class_match.group(1)} {class_name}'.strip()
            before = (
                before[: class_match.start()]
                + f'class="{classes}"'
                + before[class_match.end() :]
            )
        else:
            before += f' class="{class_name}"'
        return before + after

    return pattern.sub(replace, html)


def main() -> None:
    source = SOURCE.read_text(encoding="utf-8")

    style_match = re.search(r"\n\s*<style>\s*\n(?P<css>.*?)\n\s*</style>", source, re.DOTALL)
    if not style_match:
        raise RuntimeError("Bloco <style> da LP não encontrado")

    css = style_match.group("css")
    responsive_marker = "/* ==========================================================================\n       RESPONSIVE — TABLET (max-width: 992px)"
    closing_marker = "/* ==========================================================================\n       CLOSING CTA — ÚLTIMA SESSÃO"

    responsive_start = css.find(responsive_marker)
    closing_start = css.find(closing_marker, responsive_start)
    if responsive_start == -1 or closing_start == -1:
        raise RuntimeError("Marcadores CSS esperados não encontrados")

    responsive_css = css[responsive_start:closing_start].strip()
    main_css = (css[:responsive_start] + css[closing_start:]).strip()
    main_css, keyframes = extract_at_rule(main_css, "@keyframes")

    main_css = main_css.replace(
        "url('FACHADA.jpeg')",
        "url('../images/hero/fachada-rs-malhatex.jpeg')",
    ).replace(
        "url('55389.jpg')",
        "url('../images/backgrounds/textura-tecido.jpg')",
    )

    utilities = r"""

/* ========================================================================== 
   UTILITÁRIOS SEMÂNTICOS E ASSETS
   ========================================================================== */
.skip-link {
  position: fixed;
  top: 0.75rem;
  left: 0.75rem;
  z-index: 10000;
  padding: 0.75rem 1rem;
  border-radius: var(--radius-sm);
  background: var(--color-yellow);
  color: var(--color-black);
  font-family: var(--font-primary);
  font-weight: 800;
  transform: translateY(-160%);
}

.skip-link:focus {
  transform: translateY(0);
}

.icon-xs { width: 14px; height: 14px; }
.icon-sm { width: 16px; height: 16px; }
.icon-md { width: 20px; height: 20px; }
.icon-lg { width: 22px; height: 22px; }
.icon-xl { width: 24px; height: 24px; }

.icon-inline {
  width: 13px;
  height: 13px;
  display: inline;
  vertical-align: -0.12em;
}

.text-accent { color: var(--color-yellow); }

.hero-badge-meta {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  margin-bottom: 0.25rem;
}

.hero-badge-label {
  color: var(--color-yellow);
  font-size: 0.68rem;
  font-weight: 800;
  text-transform: uppercase;
}

.fabric-card-header--moletinho {
  background-image: url('../images/products/moletinho.jpeg');
}

.fabric-card-header--viscolycra {
  background-image: url('../images/products/viscolycra.jpeg');
}

.fabric-card-header--romantic {
  background-image: url('../images/products/romantic.jpeg');
}

.section-subtitle-main--wide {
  max-width: 780px;
  margin-right: auto;
  margin-left: auto;
  font-size: 1rem;
}

.btn-dobra02-cta--fit { width: fit-content; }

.closing-cta-content {
  position: relative;
  z-index: 2;
}

.footer-heading {
  margin-bottom: 0.85rem;
  color: var(--color-yellow);
  font-size: 0.92rem;
}
""".rstrip()
    main_css = main_css.rstrip() + utilities + "\n"

    animations_css = """/* Movimentos e efeitos animados da landing page. */
""" + "\n\n".join(keyframes) + r"""

@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }

  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
"""

    html = source[: style_match.start()] + """
  <link rel="stylesheet" href="assets/css/main.css" />
  <link rel="stylesheet" href="assets/css/animations.css" />
  <link rel="stylesheet" href="assets/css/responsive.css" />""" + source[style_match.end() :]

    html = html.replace(
        '<meta name="viewport" content="width=device-width, initial-scale=1.0" />',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        '  <meta name="theme-color" content="#000000" />\n'
        '  <meta name="color-scheme" content="dark" />',
        1,
    )
    html = html.replace(
        '  <!-- Lucide Icons -->\n  <script src="https://unpkg.com/lucide@latest"></script>',
        '  <link rel="preload" as="image" href="assets/images/hero/fachada-rs-malhatex.jpeg" fetchpriority="high" />\n\n'
        '  <!-- Ícones e comportamento da página -->\n'
        '  <script src="https://unpkg.com/lucide@latest" defer></script>\n'
        '  <script src="assets/js/main.js" defer></script>',
        1,
    )

    image_paths = {
        "logo white.png": "assets/images/brand/logo-rs-malhatex-white.png",
        "69032.jpg": "assets/images/products/toalha-banho-cinza.jpg",
        "69872.jpg": "assets/images/products/toalhas-prateleira.jpg",
        "73268.jpg": "assets/images/products/toalhas-claras.jpg",
        "a2f705a0-4e55-4b6b-91af-6edbf1f20a34.jfif": "assets/images/store/interior-rs-malhatex.jfif",
    }
    for old_path, new_path in image_paths.items():
        html = html.replace(old_path, new_path)

    html = html.replace(
        'class="fabric-card-header" style="background-image: url(\'moletin.jpeg\');"',
        'class="fabric-card-header fabric-card-header--moletinho"',
    ).replace(
        'class="fabric-card-header" style="background-image: url(\'vysc.jpeg\');"',
        'class="fabric-card-header fabric-card-header--viscolycra"',
    ).replace(
        'class="fabric-card-header" style="background-image: url(\'romantic.jpeg\');"',
        'class="fabric-card-header fabric-card-header--romantic"',
    )

    style_classes = {
        "width: 14px; height: 14px;": "icon-xs",
        "width: 14px;": "icon-xs",
        "width: 16px; height: 16px;": "icon-sm",
        "width: 20px; height: 20px;": "icon-md",
        "width: 22px; height: 22px;": "icon-lg",
        "width: 24px; height: 24px;": "icon-xl",
        "width: 13px; display: inline;": "icon-inline",
        "color: var(--color-yellow); width: 14px;": "icon-xs text-accent",
        "width: 14px; height: 14px; color: var(--color-yellow);": "icon-xs text-accent",
        "display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.25rem;": "hero-badge-meta",
        "font-size: 0.68rem; font-weight: 800; text-transform: uppercase; color: var(--color-yellow);": "hero-badge-label",
        "max-width: 780px; margin: 0 auto; font-size: 1rem;": "section-subtitle-main--wide",
        "width: fit-content;": "btn-dobra02-cta--fit",
        "position: relative; z-index: 2;": "closing-cta-content",
        "font-size: 0.92rem; margin-bottom: 0.85rem; color: var(--color-yellow);": "footer-heading",
    }
    for style, class_name in style_classes.items():
        html = add_class_for_style(html, style, class_name)

    html = html.replace('target="_blank"', 'target="_blank" rel="noopener noreferrer"')
    html = html.replace(
        '<section class="section-spacing towels-section" id="toalhas">',
        '<section class="section-spacing towels-section" id="mostruario">',
        1,
    )
    html = html.replace(
        '<section class="closing-cta-section">',
        '<section class="closing-cta-section" id="orcamento">',
        1,
    )
    html = html.replace(
        '<a href="#orcamento" class="nav-link">Simular Pedido</a>',
        '<a href="#orcamento" class="nav-link">Solicitar cotação</a>',
        1,
    )
    html = html.replace(
        '<a href="#hero">\n          <img src="assets/images/brand/logo-rs-malhatex-white.png" alt="RS Malhatex Logo" class="header-logo-img" />',
        '<a href="#hero" aria-label="Ir para o início">\n'
        '          <img src="assets/images/brand/logo-rs-malhatex-white.png" alt="RS Malhatex Logo" class="header-logo-img" width="1258" height="1231" />',
        1,
    )
    html = html.replace(
        '<img src="assets/images/brand/logo-rs-malhatex-white.png" alt="RS Malhatex" class="footer-logo" />',
        '<img src="assets/images/brand/logo-rs-malhatex-white.png" alt="RS Malhatex" class="footer-logo" width="1258" height="1231" loading="lazy" />',
        1,
    )
    html = html.replace(
        '<img src="assets/images/products/toalha-banho-cinza.jpg" alt="Toalhas de banho cinza enroladas" loading="lazy" />',
        '<img src="assets/images/products/toalha-banho-cinza.jpg" alt="Toalhas de banho cinza enroladas" width="1000" height="1500" loading="lazy" />',
        1,
    ).replace(
        '<img src="assets/images/products/toalhas-prateleira.jpg" alt="Toalhas de banho organizadas em prateleiras" loading="lazy" />',
        '<img src="assets/images/products/toalhas-prateleira.jpg" alt="Toalhas de banho organizadas em prateleiras" width="1000" height="1500" loading="lazy" />',
        1,
    ).replace(
        '<img src="assets/images/products/toalhas-claras.jpg" alt="Toalhas de banho claras dobradas" loading="lazy" />',
        '<img src="assets/images/products/toalhas-claras.jpg" alt="Toalhas de banho claras dobradas" width="1000" height="1500" loading="lazy" />',
        1,
    ).replace(
        '<img src="assets/images/store/interior-rs-malhatex.jfif" alt="Interior da RS Malhatex com estoque de rolos de malha" loading="lazy" />',
        '<img src="assets/images/store/interior-rs-malhatex.jfif" alt="Interior da RS Malhatex com estoque de rolos de malha" width="1600" height="1200" loading="lazy" />',
        1,
    )

    html = html.replace(
        '<body>\n',
        '<body>\n  <a class="skip-link" href="#main-content">Pular para o conteúdo</a>\n',
        1,
    )
    hero_comment = "  <!-- ==========================================================================\n       DOBRA 01"
    html = html.replace(hero_comment, '  <main id="main-content">\n\n' + hero_comment, 1)
    footer_comment = "  <!-- ==========================================================================\n       FOOTER"
    html = html.replace(footer_comment, '  </main>\n\n' + footer_comment, 1)

    js_block = re.compile(
        r"\n\s*<!-- ={10,}\n\s*JAVASCRIPT\n\s*={10,} -->\s*\n\s*<script>.*?</script>",
        flags=re.DOTALL,
    )
    html, replacements = js_block.subn("", html, count=1)
    if replacements != 1:
        raise RuntimeError("Bloco JavaScript inline não removido")

    if 'style="' in html:
        remaining = sorted(set(re.findall(r'style="([^"]+)"', html)))
        raise RuntimeError(f"Ainda existem estilos inline: {remaining}")

    output_dirs = [
        ROOT / "assets" / "css",
        ROOT / "assets" / "js",
        ROOT / "assets" / "images" / "brand",
        ROOT / "assets" / "images" / "hero",
        ROOT / "assets" / "images" / "products",
        ROOT / "assets" / "images" / "backgrounds",
        ROOT / "assets" / "images" / "store",
    ]
    for directory in output_dirs:
        directory.mkdir(parents=True, exist_ok=True)

    (ROOT / "index.new.html").write_text(html, encoding="utf-8", newline="\n")
    (ROOT / "assets" / "css" / "main.css").write_text(main_css, encoding="utf-8", newline="\n")
    (ROOT / "assets" / "css" / "animations.css").write_text(animations_css, encoding="utf-8", newline="\n")
    (ROOT / "assets" / "css" / "responsive.css").write_text(responsive_css + "\n", encoding="utf-8", newline="\n")
    (ROOT / "assets" / "js" / "main.js").write_text(
        """'use strict';

function initializeIcons() {
  if (window.lucide && typeof window.lucide.createIcons === 'function') {
    window.lucide.createIcons();
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initializeIcons, { once: true });
} else {
  initializeIcons();
}
""",
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    main()
