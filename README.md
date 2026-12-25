<p align="center"><a href="https://nj-burrito.github.io/NJ-Font/"><img src="docs/hero.gif" alt="A blue street plate, a bakery sign, a bus blind and a terminal, each set in one of the four NJ-Font families, in Arabic and English" width="820"></a></p>

<a href="https://nj-burrito.github.io/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/signature/nj-signature-dark.gif">
  <img src="docs/signature/nj-signature-light.gif" alt="Nader Alzghoul's signature" width="360">
</picture></a>

# NJ-Font

Four free type families for Arabic and Latin. Both scripts are set to the same visual weight, and every dot is a small sheet with one corner turned.

**[See it on the street](https://nj-burrito.github.io/NJ-Font/)** · **[Download](https://github.com/NJ-Burrito/NJ-Font/releases/latest)** · [العربية](README.ar.md)

| Family | For | Weights | Styles |
|---|---|---|---|
| **NJ Sans** | apps, signs, interfaces | ExtraLight to Black (200 to 900) | 16 |
| **NJ Serif Text** | reading | Light to Bold (300 to 700) | 10 |
| **NJ Serif Display** | titles | Regular to Bold (400 to 700) | 8 |
| **NJ Mono** | code and tables | ExtraLight to Bold (200 to 700) | 12 |

All have italics and a variable font. Arabic, Persian, Urdu, Kurdish (Sorani), Latin with Vietnamese, Cyrillic and Greek.

## Use it

**On a computer:** download the zip, open `ttf`, select the files, right-click, Install.

**On a website:**

```css
@font-face {
  font-family: "NJ Sans";
  src: url("NJSans[wght].woff2") format("woff2");
  font-weight: 200 900;
}
```

For text with full tashkeel use a line height of 1.6 or more: the marks reach above and below the ordinary line.

## What it is, and what it is not

NJ-Font is **built from** five open fonts. Their authors did the drawing:

| Part | Base |
|---|---|
| NJ Sans, Latin / Arabic | Source Sans 3 (Adobe) / Noto Sans Arabic |
| NJ Serif, Latin / Arabic | Source Serif 4 / Noto Naskh Arabic |
| NJ Mono | Cascadia Code (Microsoft) |

What was added here: one scale, Arabic and Latin paired by weight (in the serifs by how dark a line of text looks, at one ratio through all weights), one shared dot, a Display Arabic with more pen contrast, slanted Arabic for the italics, even steps between weights, and one set of line metrics.

Known limits: small capitals and the per-letter variants of the bases are left out. In the serifs the lightest and heaviest Arabic is carried on beyond what its base draws. Arabic italics are slanted, not drawn anew. Serif Text and Serif Display share one Arabic design. Quranic marks are complete in Sans and the serifs, not in Mono. The fonts have no manual hinting.

## Build it

```bash
uv run --with fonttools --with brotli python sources/fetch.py     # the bases, checked by SHA-256
uv run --with fonttools --with brotli python sources/build.py fonts
uv run --with fonttools --with brotli --with uharfbuzz python sources/check.py fonts
uv run --with fonttools --with brotli --with uharfbuzz python sources/compare.py fonts
uv run --with fonttools --with uharfbuzz python sources/dark.py fonts
```

`check.py` is the gate: coverage by language, joining and tashkeel through HarfBuzz, equal widths in Mono, licence and names. `compare.py` shapes 5,600 words of the Universal Declaration of Human Rights in nine languages and expects the same glyphs as in the bases. `dark.py` measures that Arabic and Latin in the serifs keep one ratio of darkness through all weights (it drifts by 0.01). All run on every push.

## Licence

[SIL Open Font License 1.1](OFL.txt). Use it in anything, change it, ship it inside your app. Do not sell the fonts on their own.
