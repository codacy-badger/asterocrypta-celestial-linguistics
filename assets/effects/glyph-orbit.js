/**
 * Asterocrypta glyph orbit effect.
 * Visual-only front-end enhancement: no tracking, no hidden payloads.
 */
export function mountGlyphOrbit(target, glyphs = ["NEXUS", "FLARE", "VEIL", "MASS", "DRIFT", "ORBIT"]) {
  const el = typeof target === "string" ? document.querySelector(target) : target;
  if (!el) return;

  const row = document.createElement("div");
  row.className = "acl-glyph-row";

  glyphs.forEach((glyph, index) => {
    const node = document.createElement("span");
    node.className = "acl-glyph";
    node.textContent = glyph;
    node.style.animationDelay = `${index * 0.14}s`;
    row.appendChild(node);
  });

  el.appendChild(row);
}
