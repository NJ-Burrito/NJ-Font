<p align="center"><a href="https://nj-burrito.github.io/NJ-Font/"><img src="docs/hero.webp" alt="A walk down a miniature street: an enamel street plate, a bakery sign, a newspaper, a bus timetable and an old monitor, each set in one of the NJ-Font families in Arabic and English" width="960"></a></p>

<p align="center"><a href="https://nj-burrito.github.io/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/signature/nj-signature-dark.gif">
  <img src="docs/signature/nj-signature-light.gif" alt="Nader Alzghoul's signature" width="380">
</picture></a></p>

<h1 align="center">NJ-Font</h1>

<p align="center"><b>Four free font families where Arabic and Latin stand side by side at the same weight.</b><br>
<a href="https://nj-burrito.github.io/NJ-Font/">Walk the street</a> · <a href="https://github.com/NJ-Burrito/NJ-Font/releases/latest">Download</a> · <a href="README.ar.md">العربية</a></p>

<p align="center">
  <a href="https://nj-burrito.github.io/NJ-Font/"><img src="https://img.shields.io/badge/website-nj--burrito.github.io%2FNJ--Font-F2A93B?labelColor=17110D" alt="website: nj-burrito.github.io/NJ-Font"></a>
  <a href="https://github.com/NJ-Burrito/NJ-Font/releases/latest"><img src="https://img.shields.io/github/v/release/NJ-Burrito/NJ-Font?label=release&color=F2A93B&labelColor=17110D" alt="Latest release"></a>
  <a href="https://github.com/NJ-Burrito/NJ-Font/actions/workflows/check.yml"><img src="https://github.com/NJ-Burrito/NJ-Font/actions/workflows/check.yml/badge.svg" alt="check"></a>
  <a href="OFL.txt"><img src="https://img.shields.io/badge/licence-SIL%20OFL%201.1-F2A93B?labelColor=17110D" alt="licence: SIL OFL 1.1"></a>
</p>

## 🏘️ Four families, four jobs

<table>
  <tr>
    <td width="50%"><img src="docs/readme/display.webp" alt="A bakery sign reading Fold Bakery in Arabic and English"><br><b>NJ Serif Display</b>: titles and signs<br>Regular to Bold · 4 weights + italics</td>
    <td width="50%"><img src="docs/readme/text.webp" alt="A newspaper page in Arabic and English"><br><b>NJ Serif Text</b>: reading<br>Light to Bold · 5 weights + italics</td>
  </tr>
  <tr>
    <td><img src="docs/readme/sans.webp" alt="A bus timetable in Arabic and English"><br><b>NJ Sans</b>: apps, signs, interfaces<br>ExtraLight to Black · 8 weights + italics</td>
    <td><img src="docs/readme/mono.webp" alt="A terminal with Arabic and English lines on one grid"><br><b>NJ Mono</b>: code and tables<br>ExtraLight to Bold · 6 weights + italics</td>
  </tr>
</table>

🌍 **Languages:** Arabic, Persian, Urdu, Kurdish (Sorani), Latin with Vietnamese, Cyrillic and Greek.<br>
📐 **Every dot** is a small sheet with one corner turned, over ش, on i, under ؟.<br>
🎚️ **Variable fonts** for all four, as TTF and WOFF2.

## ⬇️ Install

| Where | How |
|---|---|
| **Windows** | [Download the zip](https://github.com/NJ-Burrito/NJ-Font/releases/latest), open `ttf`, select the files, right-click, **Install** |
| **macOS** | Open the files in `ttf` with Font Book |
| **Website** | Copy the file you need from `variable` and use the CSS below |

```css
@font-face {
  font-family: "NJ Sans";
  src: url("NJSans[wght].woff2") format("woff2");
  font-weight: 200 900;
}
```

> [!TIP]
> For Arabic with full tashkeel, use a line height of 1.6 or more: the marks reach above and below the ordinary line.

## 🧱 What it is built from

The letters were drawn by the authors of five open fonts. NJ-Font brings them together.

| Family | Latin | Arabic |
|---|---|---|
| NJ Sans | Source Sans 3 (Adobe) | Noto Sans Arabic |
| NJ Serif Text, Display | Source Serif 4 | Noto Naskh Arabic |
| NJ Mono | Cascadia Code (Microsoft) | Cascadia Code (Microsoft) |

**Added here:** one scale; Arabic and Latin paired by weight (in the serifs by how dark a line looks, at one ratio through all weights); one shared dot; a Display Arabic with more pen contrast; slanted Arabic for the italics; even steps between weights; one set of line metrics.

<details>
<summary><b>Known limits</b></summary>

- Arabic italics are slanted, not drawn anew.
- Serif Text and Serif Display share one Arabic design. Their lightest and heaviest Arabic is carried on beyond what its base draws.
- Small capitals and the per-letter variants of the bases are left out.
- Quranic marks are complete in Sans and the serifs, not in Mono.
- There is no manual hinting.

</details>

**In a PDF:** copied Arabic comes out as whole words (tested with PDFs made by Chrome, read by two PDF readers). In the Arabic bases a dot is a mark of its own, and PDF readers take it for the end of a word; here a letter and its dots are one glyph. Letters that carry vowel marks still come apart there.

## 🔬 Build and check

```bash
uv run --with fonttools --with brotli python sources/fetch.py      # the bases, checked by SHA-256
uv run --with fonttools --with brotli python sources/build.py fonts
uv run --with fonttools --with brotli --with uharfbuzz python sources/check.py fonts
uv run --with fonttools --with brotli --with uharfbuzz python sources/compare.py fonts
uv run --with fonttools --with uharfbuzz python sources/dark.py fonts
uv run --with fonttools --with uharfbuzz python sources/pieces.py fonts
```

| Check | What must hold |
|---|---|
| `check.py` | every letter of each language, joining, tashkeel, equal widths in Mono, licence and names |
| `compare.py` | 5,600 words of the Universal Declaration of Human Rights in nine languages shape as in the bases |
| `pieces.py` | letters in one piece with their dots are drawn exactly as the loose ones, in 2,323 real and 4,000 made-up words at three weights |
| `dark.py` | Arabic and Latin in the serifs keep one ratio of darkness through all weights |

All of them run on every push, on a family rebuilt from scratch.

## ⚖️ Licence

[SIL Open Font License 1.1](OFL.txt). Use it in anything, change it, ship it inside your app. Do not sell the fonts on their own.

## 🧩 More free tools by NJ-Burrito

- 🎩 [NJ-Camera](https://nj-burrito.github.io/Open-Camera/): webcam effects for Windows
- 🧪 [QA-Wrap](https://nj-burrito.github.io/QA-Wrap/): writes the bug report from a test session
- 🧰 [NJ-Kit](https://nj-burrito.github.io/NJ-Kit/): a working method in 63 skills
- 📅 [Profile-Wrap](https://nj-burrito.github.io/Profile-Wrap/): plans, writes and checks LinkedIn posts
- 📄 [Business-Wrap](https://nj-burrito.github.io/Business-Wrap/): Arabic and English requirements documents
- 🎯 [NJ-Whip](https://nj-burrito.github.io/NJ-Whip/): an on-screen whip for Windows
- 🚽 [NJ-Flush](https://nj-burrito.github.io/NJ-Flush/): frees RAM, CPU and GPU
- 🗂️ [NJ-Sort](https://nj-burrito.github.io/NJ-Sort/): puts desktop icons back
- 🖼️ [NJ-Wallpaper](https://nj-burrito.github.io/NJ-Wallpaper/): a light live wallpaper
- 🎬 [Story-Wrap](https://nj-burrito.github.io/story-wrap/): Arabic animated story reels
