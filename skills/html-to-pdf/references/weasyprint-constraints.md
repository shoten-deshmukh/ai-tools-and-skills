# WeasyPrint CSS compatibility reference

Based on analysis of the WeasyPrint source code and documentation (v68.1, February 2026). WeasyPrint uses a custom Python CSS engine (not WebKit/Gecko), specifically designed for paginated document output.

## Table of contents

1. Layout
2. Typography and text
3. Page and break control
4. Backgrounds, borders, and effects
5. Colours
6. Selectors and pseudo-elements
7. Images and media
8. Modern CSS features
9. Common pitfalls and workarounds

---

## 1. Layout

### Flexbox

Supported properties: `flex-direction`, `flex-wrap`, `justify-content`, `align-items`, `align-self`, `align-content`, `gap`, `flex` shorthand, `flex-grow`, `flex-shrink`, `flex-basis`, `order`.

**Critical limitation: flex rows do not fragment across pages** (issue #2440). An entire flex row stays on one page. If the row does not fit in the remaining space, it moves to the next page, leaving a gap. This means:

- Do not use flex for layouts where a row's content might exceed one page
- Flex is ideal for single-row components: metric bars, card groups, headers, footers
- For content that needs to flow across pages, use block or grid layout instead

### Grid

Basic grid layout is supported since v62.0. Page breaks within grid rows supported since v67.0.

Supported: explicit track sizing (`grid-template-columns`, `grid-template-rows`), `gap`, auto-placement, `grid-column`, `grid-row`, alignment properties, `fr` units.

Not supported: `subgrid`, `auto-fill`/`auto-fit` in `repeat()`, baseline alignment in grid context.

Grid is a better choice than flex when rows may need to break across pages.

### Block and inline

Full CSS 2.1 block and inline layout. This is the most reliable and well-tested layout mode. Content fragments naturally across pages.

### Table

Standard HTML table layout works well. `thead` and `tbody` are supported. Row-level fragmentation works (rows stay together, table breaks between rows).

Known issues: collapsed border conflict resolution has edge cases; images inside table cells may not size correctly; `visibility: collapse` is not supported.

### Positioning

- `position: static` — works
- `position: relative` — works
- `position: absolute` — works (within containing block)
- `position: fixed` — partially supported via `@page` margin boxes; does not work for arbitrary fixed-position elements
- `position: sticky` — not supported

### Multi-column

Fully supported: `column-count`, `column-width`, `column-gap`, `column-rule`, `column-span: all`, column balancing.

Not supported: constrained height in multi-column layouts.

### Float

`float: left` and `float: right` work. Known issue: floats inside grid containers can cause overlapping text (issue #2647).

---

## 2. Typography and text

### Fonts

- `font-family`, `font-size`, `font-weight`, `font-style` — all work
- `@font-face` with `url()` and `local()` — works. WOFF and WOFF2 are auto-converted to TTF.
- `@import url()` for Google Fonts — works (requires network access at export time)
- Variable fonts — supported (v67.0+)
- Font subsetting in PDF output — supported
- OpenType features via `font-feature-settings` — supported (kerning, ligatures, variants, numeric formatting)
- Font-relative units (`ch`, `em`, `rem`, `ex`, `rch`, `cap`, `rcap`, `rex`, `ic`, `ric`) — supported

### Text properties

- `line-height`, `letter-spacing`, `word-spacing`, `text-align`, `text-indent` — all work
- `text-transform` — works, including language-specific rules (v67.0+)
- `text-decoration`, `text-decoration-color`, `text-decoration-style` — work
- `word-wrap: break-word`, `overflow-wrap: break-word` — work
- `word-break: break-all` — works
- `white-space` (all values) — works
- `hyphens: auto` — works (language-aware via Pyphen library; set `lang` attribute on elements)

### Not supported

- `text-overflow: ellipsis` — not reliably supported
- `-webkit-line-clamp` — not supported

---

## 3. Page and break control

### Break properties (all supported)

- `page-break-after: always` / `break-after: page` — force new page
- `page-break-before: always` / `break-before: page` — force new page before element
- `page-break-inside: avoid` / `break-inside: avoid` — prevent element splitting
- `break-after: avoid` — keep next element on same page (useful for headings attached to content)
- `break-after: left` / `break-after: right` / `break-after: recto` / `break-after: verso` — positioned breaks

### Orphans and widows

`orphans` and `widows` properties are fully supported. Use these to prevent single-line text fragments at page boundaries:

```css
p { orphans: 2; widows: 2; }
```

### @page rule

Full CSS Paged Media Module Level 3 support:

- `size` — ISO paper sizes (A3, A4, A5, B4, B5, letter, legal, ledger), custom dimensions, portrait/landscape
- `margin` — standard margin shorthand and longhand
- All 16 margin boxes: `@top-left`, `@top-center`, `@top-right`, `@top-left-corner`, `@top-right-corner`, `@bottom-left`, `@bottom-center`, `@bottom-right`, `@bottom-left-corner`, `@bottom-right-corner`, `@left-top`, `@left-middle`, `@left-bottom`, `@right-top`, `@right-middle`, `@right-bottom`
- Page counters: `counter(page)`, `counter(pages)` — work in margin box `content` property
- Named pages: `page: my-name` on elements, matched by `@page my-name { ... }`

### Fragmentation behaviour

- **Block elements**: fragment naturally across pages
- **Table rows**: stay together; table breaks between rows
- **Grid rows**: fragment across pages (v67.0+)
- **Flex rows**: do NOT fragment (issue #2440); entire row stays on one page
- **Elements with `break-inside: avoid`**: pushed to next page if they do not fit, leaving whitespace

---

## 4. Backgrounds, borders, and effects

### Supported

- `background-color` — works (requires `print-color-adjust: exact` on `html` for PDF output)
- `background-image: url()` — works for local and remote images
- `background-image: linear-gradient()` — works for simple gradients
- `background-image: radial-gradient()` — works
- `background-repeat`, `background-position`, `background-size` — all work
- Multiple background layers — supported
- `border`, `border-radius` — work
- `border-image` — works
- `outline` — works
- `opacity` — works
- `rgba()`, `hsla()` — work

### Not supported

- **`box-shadow`** — not supported. Use borders or pseudo-elements for visual separation.
- **`backdrop-filter`** — not supported (no blur, saturation effects)
- **`filter`** — not supported (no CSS filters: blur, grayscale, etc.)
- **`mix-blend-mode`** — not supported

---

## 5. Colours

Full CSS Color Module Level 4 support except system colours.

Supported: `rgb()`, `rgba()`, `hsl()`, `hsla()`, `hwb()`, `lab()`, `lch()`, `oklch()`, `oklab()`, named colours, hex colours, `transparent`, `currentColor`.

CSS Color Level 5: `light-dark()` and `device-cmyk()` supported. `color-mix()` not supported.

CMYK colour support for PDF/X compliance (v67.0+).

---

## 6. Selectors and pseudo-elements

### Supported

- Class, ID, element, attribute selectors
- `:first-child`, `:last-child`, `:nth-child()`, `:nth-of-type()`
- `::before`, `::after` with `content`
- `::first-line` (v67.0+)
- `::first-letter`
- Descendant, child, adjacent sibling, general sibling combinators
- `:not()`

### Not supported

- `:has()` — not supported
- `::marker` — limited support
- `:is()`, `:where()` — not reliably supported

---

## 7. Images and media

### Inline images (`<img>`)

- JPEG, PNG, GIF, WebP — supported
- SVG — rendered natively (vector, not rasterised)
- EXIF orientation — auto-detected and corrected
- Use absolute paths or `file://` URIs for local images

### SVG

- Inline SVG in HTML — works
- SVG as `<img src>` — works
- SVG clip paths — supported (v68.1+)
- SVG text with font shorthand — supported (v68.0+)
- `@font-face` inside SVG — supported (v68.0+)
- SVG emoji — improved rendering (v68.0+)

### Background images

- `background-image: url()` — works for JPEG, PNG, SVG
- Gradients (linear, radial, repeating) — work
- Multiple background layers — supported

### Image optimisation

- `image-rendering: crisp-edges` — disables anti-aliasing (useful for icons, pixel art, PDF/A compliance)
- `optimize_images` parameter reduces file size
- `jpeg_quality` and `dpi` parameters control output quality

---

## 8. Modern CSS features (v67.0+)

These features were added in recent versions and are safe to use:

- **`calc()` and math functions** — fully supported
- **CSS nesting** — supported
- **CSS layers (`@layer`)** — supported
- **Variable fonts** — supported
- **Font-relative units** (`rch`, `cap`, `rcap`, `rex`, `ic`, `ric`) — supported
- **`light-dark()` colour function** — supported
- **Language-specific text transforms** — supported

---

## 9. Common pitfalls and workarounds

### "My flex layout is leaving gaps between pages"

Flex rows cannot fragment. If a flex row does not fit on the current page, the entire row moves to the next page. Options:

1. Ensure flex rows are short enough to always fit on one page
2. Switch to `display: grid` (grid rows can fragment since v67.0)
3. Switch to `display: block` with children stacking vertically
4. Use a table layout for tabular content

### "I need shadows on my cards"

`box-shadow` is not supported. Alternatives:

- Use `border: 1px solid var(--border)` for subtle separation
- Use a slightly darker `background-color` on a wrapper element
- Use `outline` for a simple outline effect

### "My flex children are overflowing the page width"

Add `min-width: 0;` to flex children. Without this, flex items have an implicit minimum width of their content, which can exceed the container:

```css
.flex-child {
  flex: 1;
  min-width: 0;
}
```

### "There is a huge gap before my element"

The element has `break-inside: avoid` and does not fit in the remaining space. Options:

1. Reduce the element's height (less padding, smaller font, fewer items)
2. Remove `break-inside: avoid` and let it split
3. Restructure so the element starts at the top of a new page
4. Switch from flex to grid or block so rows can fragment

### "My page count keeps changing"

Track page count after every export. Common causes:

- Added padding or margins that push content to overflow
- `break-inside: avoid` on a newly-added block
- Increased font sizes or line heights
- A flex row that got pushed to the next page because it could not fragment

### "Fonts are falling back to system fonts"

WeasyPrint fetches web fonts at export time. If offline or behind a firewall, download the font files and use `@font-face`. WOFF and WOFF2 are auto-converted:

```css
@font-face {
  font-family: 'Inter';
  src: url('fonts/Inter-Regular.woff2') format('woff2');
  font-weight: 400;
  font-style: normal;
}
```

### "The PDF looks different from the browser"

This is expected. WeasyPrint is not a browser engine. The export-inspect-fix loop exists precisely because of this gap. Export early and often rather than perfecting the HTML in the browser first.

### "I want page numbers in a footer"

Use `@page` margin boxes:

```css
@page {
  size: A4;
  margin: 20mm 15mm;

  @bottom-center {
    content: "Page " counter(page) " of " counter(pages);
    font-size: 9px;
    color: #999;
  }
}
```

### "I need portrait and landscape pages in the same document"

Use named pages:

```css
@page landscape { size: A4 landscape; }
.page--landscape { page: landscape; }
```

### "I want a fillable PDF form"

Use `--pdf-forms` CLI flag or `pdf_forms=True` in Python. Standard HTML form elements become interactive PDF form fields. Use `appearance: auto` in CSS to activate form styling on specific elements.
