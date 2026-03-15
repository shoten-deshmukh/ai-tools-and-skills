---
name: html-to-pdf
description: >
  Create professional, multi-page HTML documents that export cleanly to PDF via WeasyPrint.
  Use this skill whenever the user wants to create a branded document, report, proposal, deck,
  or any multi-page PDF from HTML/CSS. Also use when the user mentions WeasyPrint, asks to
  "export to PDF", wants to build a document with a cover page and multiple sections, or is
  iterating on PDF layout and formatting. This skill encodes hard-won knowledge about WeasyPrint's
  rendering constraints and a proven edit-export-inspect loop that prevents wasted cycles.
---

# HTML to PDF with WeasyPrint

This skill guides the creation of professional multi-page documents as HTML/CSS, exported to PDF via WeasyPrint. The workflow is iterative: write HTML, export, visually inspect, fix, repeat.

## How WeasyPrint works (mental model)

WeasyPrint is not a browser. It is a custom Python CSS engine built specifically for pagination. It does not use WebKit or Gecko. The rendering pipeline is:

1. **HTML parsing** into an element tree
2. **CSS parsing** via tinycss2 (stylesheets, inline styles, `<style>` blocks)
3. **Cascade resolution** (specificity, origin, layers)
4. **Box tree construction** (BlockBox, InlineBox, FlexBox, GridBox, TableBox)
5. **Layout** onto pages (block, flex, grid, table, float, absolute positioning)
6. **Stacking and drawing** (z-index, painting order)
7. **PDF output** with metadata, links, and optional PDF/A or PDF/UA compliance

Because it is not a browser, some CSS that works in Chrome will not work here. The reference file (`references/weasyprint-constraints.md`) has the full compatibility details. Read it before writing CSS for a new document.

The most important constraints to internalise:

- **Flexbox rows do not fragment across pages.** An entire flex row stays on one page. If it does not fit, it overflows rather than splitting. This is the single biggest source of layout headaches. Structure flex layouts so each row fits comfortably on one page.
- **`break-inside: avoid` pushes blocks to the next page** when they do not fit, leaving whitespace gaps. This is correct CSS behaviour but catches people off guard.
- **No JavaScript.** No dynamic content, no animations, no transitions.
- **No `box-shadow`.** Use borders or background-based visual effects instead.
- **No 3D transforms.** 2D transforms (`rotate`, `scale`, `translate`, `skew`) work fine.
- **No `backdrop-filter`, `filter`, `mix-blend-mode`.**

---

## The workflow

### 1. Set up the project

Create three files:

| File | Purpose |
|---|---|
| `document.html` | All page content. Each page is a `<section>`. Inline `<style>` blocks for page-specific CSS. |
| `styles.css` | Shared brand framework: tokens, typography, page layout, reusable component classes. |
| `export_pdf.py` | Export script. Run the bundled script at `scripts/export_pdf.py` or write a minimal one. |

The export script needs to know the path to the HTML file and the WeasyPrint binary. On macOS with Homebrew, WeasyPrint is typically at `/opt/homebrew/bin/weasyprint`. Check with `which weasyprint` if unsure.

### 2. Build the document structure

Each page is a `<section>` element. Use this pattern:

```html
<!-- Cover page -->
<section class="cover">
  <!-- Full-bleed dark background, title, subtitle, metadata -->
</section>

<!-- Content pages -->
<section class="page page--stone page-break">
  <div class="section-header">
    <div class="section-label">SECTION NAME</div>
    <h1>Page title</h1>
  </div>
  <!-- Page content -->
</section>
```

The `page-break` class forces a new PDF page. The `.page` class provides consistent padding. Variant classes like `page--stone` or `page--navy` set background colours.

### 3. Set up the CSS framework

Define brand tokens as CSS custom properties on `:root`:

```css
:root {
  --primary:    #30384A;
  --accent:     #3A804A;
  --stone:      #F6F6F4;
  --white:      #FFFFFF;
  --border:     #E2E2DE;
  --body-text:  #292A2E;

  --font-serif: 'Libre Caslon Text', Georgia, serif;
  --font-sans:  'Inter', system-ui, sans-serif;

  --space-xs:   8px;
  --space-sm:   16px;
  --space-md:   24px;
  --space-lg:   40px;
  --space-xl:   64px;
}
```

Set up print and page styles:

```css
@page {
  size: A4 portrait;
  margin: 0;
}

@media print {
  body { background: white; padding: 0; max-width: 100%; }
  .page-break { page-break-after: always; }
  .page, .cover, section { min-height: 0; }
}
```

Page margins come from `.page { padding: var(--space-lg); }`, not from `@page`. This is deliberate: it allows full-bleed backgrounds on cover pages and section headers while keeping content inset on regular pages.

**Using `@page` margin boxes for headers and footers:**

WeasyPrint supports all 16 CSS margin box positions. This is useful for page numbers, document titles, or running headers:

```css
@page {
  size: A4 portrait;
  margin: 20mm 15mm;

  @bottom-center {
    content: counter(page) " of " counter(pages);
    font-size: 10px;
    color: #999;
  }
}
```

If you use `@page` margin boxes, set explicit page margins on `@page` rather than using element padding.

For browser preview, wrap pages as cards on a grey background:

```css
@media screen {
  body { background: #C8C8C4; padding: 32px 0; }
  .cover, .page, section {
    width: 210mm;
    margin: 0 auto 24px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.18);
  }
}
```

### 4. The export-inspect-fix loop

This is the core of the workflow. After every meaningful change:

```bash
# Export to PDF
python3 export_pdf.py /tmp/preview.pdf

# Render each page as a JPEG (120 DPI is enough for review)
pdftoppm -r 120 -jpeg /tmp/preview.pdf /tmp/preview_page

# Count pages to check nothing shifted
ls /tmp/preview_page-*.jpg | wc -l
```

Then use the Read tool on specific page JPEGs to visually inspect them. Check:

- **Page count**: Has it changed? If so, understand why before proceeding.
- **Content overflow**: Is text or a component bleeding off the page edge?
- **Page breaks**: Are elements splitting awkwardly across pages?
- **Whitespace**: Are there large gaps caused by `break-inside: avoid` pushing blocks to the next page?
- **Colours and contrast**: Are text elements visible against their backgrounds?
- **Alignment**: Are flex and grid layouts rendering as expected?

Fix issues, re-export, re-inspect. This loop is fast (a few seconds per cycle) and catches problems that are invisible in the HTML source.

### 5. Managing page breaks and overflow

This is where most iteration time is spent. Key principles:

- **Flexbox rows cannot split across pages.** This is WeasyPrint's most impactful limitation (issue #2440). If a flex row is too tall for the remaining page space, the entire row moves to the next page, leaving a gap. Design flex layouts so each row fits within a single page. For long content, use block-level containers that can fragment naturally.
- **Grid rows CAN split across pages** (since v67.0). Prefer grid over flex when you need content that can break across pages within a row.
- Use `break-inside: avoid; page-break-inside: avoid;` on cards and self-contained blocks that should not split. But be aware: if the block does not fit, it pushes to the next page, leaving whitespace.
- **Orphans and widows** are supported. Use `orphans: 2; widows: 2;` on text blocks to prevent single-line fragments at page boundaries.
- When content overflows to a continuation page, WeasyPrint does not repeat the `.page` padding. Content starts at y=0 on the continuation page. The fix is to restructure content so it fits on one page, or to split it into separate `<section>` elements with their own padding.
- Track page count after every export. If it changes unexpectedly, investigate before making further edits.
- When trying to fit content on a page, tighten spacing incrementally: reduce margins first, then padding, then font sizes as a last resort.

### 6. Layout strategy: flex vs. grid vs. block

Choose layout mode based on fragmentation needs:

| Layout | Fragmentation | Best for |
|---|---|---|
| Block | Full support | Flowing content, text-heavy pages, sequential cards |
| Grid | Row-level (v67.0+) | Data grids, dashboards, layouts that may span pages |
| Flex | None (rows stay together) | Single-row layouts, metric bars, navs, headers |
| Table | Row-level | Tabular data, component registers |

Prefer flex for layouts that fit on one page (metric rows, card groups, sidebars). Prefer block or grid when content may need to flow across pages.

### 7. Inline styles vs. classes

Use classes in `styles.css` for reusable components (cards, headers, metric rows, tables). Use inline `<style>` blocks at the top of page sections for page-specific layouts that are not reused. Use inline `style=""` attributes sparingly, for one-off tweaks during the fix loop.

This layering keeps the CSS manageable as the document grows.

---

## Document patterns that work well

These are patterns that render reliably in WeasyPrint:

- **Metric rows**: A flex row of stat cards with large numbers and labels
- **Two-column layouts**: `display: flex; gap: var(--space-lg);` with `flex: 1` children
- **Timeline/stepper layouts**: A spine column (circle + connector line) alongside content cards
- **Tables**: Standard HTML tables with thead/tbody, styled with borders and alternating backgrounds
- **Pull quotes / highlight blocks**: A dark background box with serif italic text
- **Section headers**: Full-bleed with coloured border-bottom, using negative margins to escape page padding
- **Rotated or scaled elements**: 2D transforms work (`transform: rotate(45deg)`, `transform: scale(0.8)`)
- **Multi-column text**: `column-count` and `column-gap` are fully supported
- **`calc()` expressions**: Supported for sizing and positioning (v67.0+)
- **CSS nesting and layers**: Supported for cleaner stylesheet organisation (v67.0+)

Patterns that do not work: `box-shadow`, 3D transforms, `backdrop-filter`, `filter`, `mix-blend-mode`, viewport units (`vw`/`vh`), `:has()` selector.

---

## Advanced features

### PDF compliance variants

WeasyPrint can generate compliant PDFs for specific standards:

- **PDF/A** (archiving): Use `--pdf-variant pdf/a-3b` CLI flag. Tip: use `image-rendering: crisp-edges` to avoid anti-aliasing issues.
- **PDF/UA** (accessibility): Requires proper HTML structure, `<title>` tag, and `lang` attribute on `<html>`.

### Fillable PDF forms

Set `pdf_forms=True` in Python or use `--pdf-forms` CLI flag. Standard HTML `<input>`, `<select>`, `<textarea>` elements become interactive PDF form fields. Use `appearance: auto` in CSS to activate form rendering on specific elements.

### Named pages for mixed orientations

Mix portrait and landscape pages in a single document:

```css
@page landscape-page { size: A4 landscape; }
.page--landscape { page: landscape-page; }
```

### Images and SVG

- Inline `<img>` and CSS `background-image` both work. Use absolute `file://` paths for local images.
- SVG is rendered natively (not rasterised). Inline SVG in HTML works well.
- EXIF orientation is auto-detected and corrected.
- Use `image-rendering: crisp-edges` for pixel-art or icons that should not be anti-aliased.

### Performance for large documents

- Minimise large CSS frameworks; WeasyPrint parses everything even if unused.
- Use `optimize_images=True` and set `jpeg_quality` and `dpi` to reduce file size.
- Cache images to prevent redundant network fetches.

---

## When things go wrong

**Large whitespace gaps between elements**: Almost always caused by `break-inside: avoid` on a block that is too tall, or a flex row that cannot fragment. Either reduce the block's height, remove the avoid rule, switch from flex to block/grid layout, or restructure into smaller blocks.

**Content bleeding off page edges**: Check for elements with fixed widths that exceed the available space (page width minus padding). Use `width: 100%; max-width: 100%;` and `box-sizing: border-box;` on containers. For flex layouts, add `min-width: 0;` on flex children to allow text wrapping.

**Page count increased unexpectedly**: A block grew taller than expected, pushing subsequent content to new pages. Check recent changes for added padding, margins, or content. Also check for unfragmentable flex rows that got pushed to the next page.

**Text invisible against background**: WeasyPrint respects `color` faithfully. If text disappears, it is the same colour as its background. Check inherited colour values, especially on dark-background pages.

**Fonts not loading**: WeasyPrint fetches Google Fonts via the `@import url()` in the CSS. If fonts fall back to system fonts, check the URL and network access. For offline use, download font files and use `@font-face`. WOFF and WOFF2 formats are automatically converted.

---

## Handover

When finishing a document or handing off to another session, create a `handover.md` that captures:

- File inventory (what each file does)
- How to export and preview (the exact commands)
- Current page count and what is on each page
- Technical constraints discovered during iteration
- Known remaining issues
- Writing style rules the user has specified

This prevents the next session from repeating mistakes that have already been solved.
