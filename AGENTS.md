# sebastianruss.com — static portfolio

Personal portfolio of Sebastian Russ, built as a **fully static site**: plain
hand-written HTML + one shared `style.css`. **No CMS, no build step.** There are
two dependency-free progressive-enhancement scripts — `masonry.js` (home grid,
loaded only by `index.html`) and `tint.js` (image colour tints, loaded by every
page that has images) — every page works and reads fine without them. Run
`make start` to serve the folder locally (`http://localhost:8000`), or open any
`.html` directly in a browser. New projects are added by hand-editing HTML (see
the recipe below); `make tints` regenerates the image colour tints.

## Directory / file map

| Path                    | Purpose                                                          |
|-------------------------|-----------------------------------------------------------------|
| `index.html`            | Home — full-width grid of all project cards + CSS-only category filter |
| `<Project-Slug>.html`   | One detail page per project (e.g. `Prototype.html`, `Tudock.html`) |
| `about.html`            | Bio / about (linked as "About" and from the "Hello!" card)      |
| `contact.html`          | Email + external profile links                                  |
| `impressum.html`        | Legal notice / privacy policy (German + English)                |
| `404.html`              | Not-found page GitHub Pages serves for any missing path (root-relative links only) |
| `robots.txt`, `sitemap.xml` | Crawler rules and the list of canonical page URLs           |
| `Hello.html`            | Redirects the `/Hello` URL to `about.html` (meta refresh, canonical `/about`) |
| `style.css`             | The single shared stylesheet for every page                     |
| `masonry.js`            | Home-grid masonry enhancement (loaded only by `index.html`)     |
| `tint.js`               | Dominant-colour tint placeholder + skeleton (loaded by every page with images) |
| `tools/generate-tints.py` | Stamps the dominant-colour `data-tint` on every `<img>`, cached in `assets/img/tints.json` (`make tints`) |
| `assets/img/<Slug>/`    | Self-hosted images per project                                  |
| `assets/img/tints.json`  | Generated colour cache (image path → `#rrggbb`) for `make tints` |
| `Makefile`              | `make start` serves locally; `make tints` regenerates the colour tints |
| `README.md`             | Project overview + quick start (points here for the full map)   |

Page slugs use the project's `Title-With-Hyphens`. Keep them stable, since
search engines and inbound links use them.

## Layout conventions

Every page shares the same hand-copied shell (keep them in sync):

- **Header** (`.site-header#top`): `SEBASTIAN RUSS` logo → `index.html`, then nav:
  Products / Illustrations / Graphics → `index.html#products|#illustrations|#graphics`,
  About → `about.html`, Contact → `contact.html`. Add `class="active"` on the current
  page's nav link.
- **Footer** (`.site-footer`): back-to-top (`#top`), copyright line, Impressum link.

### Head and SEO

The site is hosted on GitHub Pages at `https://www.sebastianruss.com/`, which
serves `Batmobile.html` at `/Batmobile` as well. The extensionless form is the
canonical one, so every indexable page carries, after its `<title>`:

- a `description` of 50 to 160 characters written from the project text, not a
  template
- `<link rel="canonical">` pointing at the extensionless URL (`/` for
  `index.html`)
- `og:type`, `og:site_name`, `og:title` (the `<title>`), `og:description` (the
  description), `og:url` (the canonical URL), `og:image` (an absolute URL to the
  project's static `*_thumbnail_2x` image, never an animated WebP) and
  `twitter:card` `summary_large_image`

`Batmobile.html` is a complete example. Every indexable page is listed in
`sitemap.xml` by its canonical URL. `404.html` is the only page with
`<meta name="robots" content="noindex">` and has no canonical.

Every `<img>` has an `alt` that describes what the image shows, prefixed with
the project where that helps (`Wooden Toy: exploded view of the digger parts`),
never just the project name.

Design tokens live in `:root` in `style.css`: accent `--accent: #ff3366`, a generic
system `--font` stack, mono `--mono` for tags/footer, plus themeable `--bg`/`--ink`
(see theming below) with `--muted`/`--faint`/`--hairline` derived from them via
`color-mix`. No web fonts are loaded. Layout is **full-width on the home grid**
(it fills the viewport), while project pages are centered on a `--content` /
`--measure` column (both `1000px`), so text and media share the same readable
width.

### Theming (per-project background)

A project page can theme itself by setting `--bg`/`--ink` on its `<body>`, e.g.
`<body style="--bg:#000000;--ink:#e6e6e6">`. Everything reads `var(--ink)` on
`var(--bg)`, and the muted tones are `color-mix`ed from them, so a dark background
automatically gets light, legible text/nav/footer. Pick a light `--ink` when the
background is dark.

Themed pages also carry `class="themed"` on the `<body>` (see `MICES-2017.html`,
`Tudock.html`), which flattens `--muted`/`--faint` to the plain `--ink` so tags,
footer and muted copy stay fully legible on a coloured background. The project
meta is the one exception: `.project-meta` re-derives `--muted` from the page's own
`--ink`/`--bg`, so its values read as grey against the labels exactly like on a
white page.

### Home grid: masonry + CSS category filter

The home grid is an organic masonry — cards of differing heights tile down columns
instead of snapping into aligned rows — that fills the viewport (~6 columns at 1920,
two on phones). It is built in two layers:

- **Without JS (fallback):** CSS multi-column (`.grid { column-width: 300px }`,
  `column-count: 2` under `max-width: 700px`). Fully functional and organic, but
  because multi-column *balances by height*, a filtered category with fewer cards
  than columns stacks them into the left columns instead of spreading out.
- **With JS (`masonry.js`):** adds `.js` to `<html>`, which flips `.grid` to a flex
  row of `.masonry-col` columns; the script packs each card into the currently
  **shortest** column, so a filtered category spreads across every column and
  fills the full width. The script re-runs on
  `hashchange` (filter changes) and on `resize` when the column count changes. Card
  images carry `width`/`height` attributes so column heights are correct before the
  images load. It reads `.card` order and the `tag-*` classes; **no per-project JS
  edits are needed** when adding a project.

**Every tag is a filter.** A card's tags (year + keywords) render as clickable
rounded **chips** (`.card-tags a`), and the top nav uses the exact same mechanism —
each is a link to `#tag-<slug>` (e.g. `#tag-product`, `#tag-robot`, `#tag-2009`),
where the slug is the lowercased tag. `masonry.js` reads the hash, keeps only cards
carrying that `tag-<slug>` class, and re-flows. Filtering is single-tag
(replace-on-click). Because the script matches on the
class named by the hash, **a brand-new tag or year needs no CSS/JS change** — just
add the `tag-<slug>` class + chip link to the card.

While a filter is active the script sets `body.filtering` and fills the
`.filter-status` bar (a `.filter-label` "Showing: <Tag>" + a `.filter-clear`
"× Show all" link, `href="#top"`). `#top` clears the filter without a reload,
letting the script re-flow on `hashchange`.

Fallback without JS: hidden `<span class="filter-target" id="tag-product">` …
anchors sit as **direct children of `<body>` before `.site-header` and `.grid`** so
the `:target ~` sibling rules in `style.css` can hide non-matching cards and
highlight the nav — but **only for the three main categories** (product /
illustration / graphic), to avoid one span+rule per tag. Other tag chips simply
show all without JS. Do not wrap the grid in another element — the `~` combinator
needs the grid to stay a body-level sibling.

### Project detail pages

Each project page has, in order: the shared header, a `.project-nav`
(← previous / grid-icon → index / next → in the `index.html` grid order, wrapping
around), a visible `.project-title`, then `.project-content`, a `.project-footer`
(`Filed under` + the same tag chips, linking to `index.html#tag-<slug>`), and a
`.view-all` link.

Inside `.project-content`, the **first element is always the `.intro`** (see below),
followed by a sequence of:
- `.image-single` — one or more full-width stacked images
- `.image-row` — a 2-up responsive image grid. Each cell is an `<img>` or, for
  animated content, a self-hosted `<video>` (see below); both are styled as flex
  items.
- `.video` — a responsive Vimeo embed (aspect-ratio wrapper + `<iframe>`); the only
  third-party dependency. It loads `player.vimeo.com` but is not our own script.
- `.text-cols` › `.text-col` — a text block below the media, English only. Only the
  two conference pages still use it, each for the talk's Abstract; a lone
  `.text-col` grows to the full `--measure`.
- `.centered` — centered link/text block

#### The intro (project text + meta)

Every project page opens with the same block: an `aside.project-meta` on the left
third and the project's own text in `.intro-text` on the right two thirds. **The text sits at
the top of the page, before any media, and is English only.**

The meta is two `.meta-col`s of `.meta-item`s, each item a `.meta-label` plus one
or more `.meta-value` lines (a `-` divider between items comes from CSS, not
markup). The labels are fixed and every page carries all five, first column then
second:

| Label      | Notes                                                                |
|------------|----------------------------------------------------------------------|
| `Client`   | Company name; `Student work` for university projects, `Personal project` for self-initiated ones, `Various` for collections. Multiple values for collaborations (`Student work` + `Mack Rides`) or agency work (`Generation Digitale` + `plx`). |
| `Year`     | A single year, or a range for collections (`2006-2015`)              |
| `Sector`   | One or more of Product, Concept, Graphic, Digital Art, Software, Visualisation, POS, Toy, Music, Visual Communication, Illustration |
| `Results`  | What the project produced (Renderings, CAD Data, Conference talk, …) |
| `Software` | Product names **without the vendor**: `Alias`, not `Autodesk Alias`. Renderers are `V-Ray` and `iray`. |

`Prototype.html` is the shortest example of the block. The `.intro` grid and the
`.meta-*` rules live in `style.css` next to `.project-content`; the phone stacking
sits in the single 700px media query at the end of the file.

**Animated clips inside a project page are self-hosted `<video>`, not GIF.** A short
looping animation is a muted autoplay `<video src="…​.mp4" autoplay loop muted
playsinline preload="auto" width height style="background:#rrggbb" aria-label="…">` —
H.264 in an MP4 (which plays in every browser and is smaller than VP9/WebM at this
size, so no `<source>` fallback is needed). Keep `width`/`height` to reserve the box,
and set the inline `background` to the clip's dominant colour as an instant
tint placeholder (`tint.js` only wraps `<img>`, so videos get no frame).
Convert a source GIF with
`ffmpeg -i in.gif -movflags +faststart -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 23 -an out.mp4`
(`-pix_fmt yuv420p` also drops the GIF's alpha, which VP9 otherwise chokes on).
This typically cuts weight by ~85%. See `Siteless.html` for the canonical example.

**Never put a `<video>` in a card thumbnail — an animated card is an animated WebP
`<img>`.** WebKit (iOS Safari, and iOS Chrome, which is also WebKit) gives `<video>`
its own GPU compositing layer, and in a masonry column (a fractional width) that
layer's edge rasterises as a grey hairline that flickers while scrolling and
vanishes when you zoom right in — [WebKit bug 184025](https://bugs.webkit.org/show_bug.cgi?id=184025),
open and unfixed. It is drawn by the compositor, so nothing you set on the element
(background colour, `object-fit`, an `overflow: hidden` wrapper, an overscaling
`transform`) removes it; all of those were tried and none worked. An `<img>` is
painted as ordinary page content and has no such layer, so an animated WebP simply
does not have the bug — and it needs no `autoplay`/`loop` attributes (the loop count
is baked into the file: `gif2webp -loop 0`), so unlike `<video>` it also keeps
animating in iOS Low Power Mode. It costs more bytes than the equivalent MP4 (1.25 MB
vs 360 KB for the haystack clip) — that is the price of the fix. It behaves like any
other thumbnail: `tint.js` wraps it, `make tints` stamps its `data-tint` (the tool
reads `.webp` via `sips`), and `width`/`height` reserve the box for `masonry.js`. See
the Haystack Europe 2018 card in `index.html`.

### Image loading (colour tint + skeleton)

Every `<img>` shows a flat placeholder colour while it loads — a flat-colour
variant of the manu.ninja "dominant colors for lazy loading" LQIP technique,
minus the lazy loading (see below). Each image's **dominant/average colour** is
stamped **inline** on the tag as `data-tint="#rrggbb"`. These are
**generated, not hand-authored** — run `make tints` (→
`tools/generate-tints.py`), which uses macOS `sips` + stdlib only (no
ImageMagick/Pillow) and is idempotent. Transparent PNGs, and any image whose
colour cannot be read, get the neutral `#dddddd` fallback tint; an unreadable
image is reported on stderr, counted in the summary, and (unlike a real colour)
never cached, so it is retried on every run. The colours are cached in
`assets/img/tints.json` (repo-relative image path → `#rrggbb`), so a re-run only
shells out to `sips` for
images that are new or newer than the cache; entries for deleted images are
pruned. The cache is committed — it is only a speed-up, since the HTML already
carries every colour.

`tint.js` is the progressive enhancement that uses them. For every `<img>` it wraps
the image in a `<span class="tint-frame">` whose background is the inline
`data-tint` colour (the `.tint-frame` rules live in `style.css`); an `<img>`
without the attribute is left alone and simply loads normally. Because the
placeholder is
**inline, it needs no network request** — it paints instantly and never competes
with the real images for connections, so the dominant colour stays visible for the
*whole* load even on the home grid where many thumbnails download at once. The
`<img>` **keeps its own `src`/`srcset` and loads natively** — **nothing is held,
cancelled or fetched twice, and `srcset` selection is untouched** — but is kept at
`visibility:hidden` until it has fully downloaded **and** decoded, then revealed
whole (`.is-loaded`), so the image appears **complete in one paint, never
progressively row by row**. On reveal the placeholder is cleared so transparent
images show the page, not the tint. All images load **eagerly** — there is no
scroll-based lazy loading. (Moving a `loading="lazy"` `<img>` in the DOM pauses its
native load, so `tint.js` resumes it by removing the attribute.) The wrapper (not
the `<img>`) carries the between-image spacing in `.image-single`, and is the flex
item in `.image-row`. This is pure enhancement: **without JS there is no frame and
images just load normally.** Because `make tints` stamps `data-tint` from each
image's `src`, **no per-`<img>` edits are needed** — only run it after adding
images. The `width`/`height` attributes (already required for masonry) reserve the
box so the placeholder shows at the right size.

## Recipe: add a new project

1. Create `assets/img/<New-Slug>/` and drop the images in (keep them ~1000px wide),
   then run `make tints` to generate their tints (the `data-tint`
   colours are stamped onto the HTML once the tags exist — re-run after step 4).
2. Copy an existing project page (e.g. `Prototype.html`) to `<New-Slug>.html`; set
   the `<title>` and the head tags from "Head and SEO" above (description,
   canonical, Open Graph), the `.project-title` + `.visually-hidden`
   `<h1>`, the `.intro` (all five meta labels + the English project text), the
   image blocks with descriptive `alt` texts, and the `.project-footer` tag chips
   (year + keywords, each `<a href="index.html#tag-<slug>">`). Add the canonical
   URL to `sitemap.xml`. Optionally theme it with `--bg`/`--ink` on `<body>`.
3. Fix the `.project-nav` prev/next links on the new page **and on its two
   neighbours** so the ← / → chain stays in `index.html` grid order.
4. Add a card to `index.html`'s `.grid`: `<div class="card tag-…">` with the
   thumbnail (`assets/img/<New-Slug>/…`), `.card-title`, `.card-excerpt`, and
   `.card-tags`. Give the thumbnail `<img>` correct `width`/`height` attributes so
   `masonry.js` can measure column heights before the image loads. The card's
   `class` must carry a `tag-<slug>` for **every** tag it shows (year included, e.g.
   `tag-2020`), and each `.card-tags` chip is an `<a href="#tag-<slug>">`. Filtering
   (and the footer chips) then work automatically — new tags/years need no CSS/JS.
5. Only if you add a tag to the **top nav** (a fourth main category) do you touch
   `style.css`: add a `<span class="filter-target" id="tag-<slug>">` + the two
   `#tag-<slug>:target ~ …` rules (grid-hide + nav-highlight) for the no-JS
   fallback, plus the nav link. Any other new tag needs no CSS change.

## Verify a change

Run the static guards at the end of this section and read the diff carefully.
The visual check in a browser is manual, and an automated browser check is only
needed when it is asked for.

Open `index.html` in a browser; click a nav category **and** a tag chip (e.g. a
year) and confirm the grid re-flows to only matching cards spread across the full
width, the "Showing: <tag>" bar appears, "× Show all" clears it, and the
logo/`index.html` restores all. Check a project page renders, its footer chips link
to `index.html#tag-<slug>`, and all images load. Throttle the network (DevTools) to
watch each image show its dominant-colour placeholder for the whole load, then
appear complete in one paint (no broken-image icon/alt text, no progressive
row-by-row paint, and no cancelled/duplicate image requests in the Network tab).
Quick guards from the project root:

- `grep -rl "masonry.js" *.html` → only `index.html` (the home grid is the only
  page-specific script)
- `grep -Ll "tint.js" $(grep -rl "<img " *.html)` → empty (every page with images
  loads the placeholder script)
- `make tints` → reports `0 computed`, `0 failed` and `N data-tint in sync` when
  everything is up to date (every image has its cached colour and its inline
  `data-tint`)
