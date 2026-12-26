<p align="center"><a href="https://nj-burrito.github.io/NJ-Font/"><img src="docs/hero.webp" alt="جولة في شارع مصغّر: لوحة شارع ولافتة مخبز وجريدة وجدول حافلات وشاشة قديمة، كلٌّ بعائلة من عائلات NJ-Font" width="960"></a></p>

<p align="center"><a href="https://nj-burrito.github.io/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/signature/nj-signature-dark.gif">
  <img src="docs/signature/nj-signature-light.gif" alt="Nader Alzghoul's signature" width="380">
</picture></a></p>

<div dir="rtl">

# NJ-Font

أربع عائلات خطوط مجانية للعربية واللاتينية. الكتابتان بثقل بصري واحد، وكل نقطة ورقة صغيرة ثُنيت زاويتها.

**[شاهدها في الشارع](https://nj-burrito.github.io/NJ-Font/)** · **[تنزيل](https://github.com/NJ-Burrito/NJ-Font/releases/latest)** · [English](README.md)

<table>
<tr><td width="50%"><img src="docs/readme/display.webp" alt="لافتة مخبز"></td><td width="50%"><img src="docs/readme/text.webp" alt="صفحة جريدة"></td></tr>
<tr><td><img src="docs/readme/sans.webp" alt="جدول حافلات"></td><td><img src="docs/readme/mono.webp" alt="شاشة أوامر"></td></tr>
</table>

| العائلة | لأي شيء | الأوزان | الأنماط |
|---|---|---|---|
| **NJ Sans** | التطبيقات واللافتات والواجهات | من 200 إلى 900 | 16 |
| **NJ Serif Text** | القراءة | من 300 إلى 700 | 10 |
| **NJ Serif Display** | العناوين | من 400 إلى 700 | 8 |
| **NJ Mono** | الشيفرة والجداول | من 200 إلى 700 | 12 |

لكل عائلة نمط مائل وخط متغيّر. تدعم العربية والفارسية والأردية والكردية السورانية، واللاتينية مع الفيتنامية، والسيريلية واليونانية.

## الاستخدام

**على الحاسوب:** نزّل الملف المضغوط وافتح مجلد `ttf`، ثم حدّد الملفات وانقر بالزر الأيمن واختر «تثبيت».

**في موقع:**

</div>

```css
@font-face {
  font-family: "NJ Sans";
  src: url("NJSans[wght].woff2") format("woff2");
  font-weight: 200 900;
}
```

<div dir="rtl">

للنص المشكول كاملًا استخدم ارتفاع سطر 1.6 أو أكثر، فالحركات تتجاوز السطر العادي من أعلى ومن أسفل.

## ما هي، وما ليست عليه

بُنيت NJ-Font من خمسة خطوط مفتوحة، والرسم لأصحابها: Source Sans 3 وSource Serif 4 وNoto Sans Arabic وNoto Naskh Arabic وCascadia Code. أضفنا مقياسًا واحدًا، ووازنّا ثقل العربية مع اللاتينية، ووضعنا نقطة مشتركة، ورفعنا تباين العربية في خط العناوين.

حدود معروفة: العربية المائلة مُمالة لا مرسومة من جديد. عربية Serif Text وSerif Display تصميم واحد. لا توجد حروف استهلالية صغيرة (small capitals)، ولم تُضبط الخطوط يدويًا للشاشات القديمة. علامات القرآن كاملة في Sans وSerif، لا في Mono.

في ملفات PDF: النص العربي المنسوخ تبقى كلماته كاملة، لأن الحرف ونقاطه شكل واحد. جُرّب ذلك على ملفات صنعها Chrome وقرأها قارئان. الحروف المشكولة ما زالت تتفكك عند النسخ.

## البناء

</div>

```bash
uv run --with fonttools --with brotli python sources/fetch.py
uv run --with fonttools --with brotli python sources/build.py fonts
uv run --with fonttools --with brotli --with uharfbuzz python sources/check.py fonts
uv run --with fonttools --with brotli --with uharfbuzz python sources/compare.py fonts
uv run --with fonttools --with uharfbuzz python sources/dark.py fonts
uv run --with fonttools --with uharfbuzz python sources/pieces.py fonts
```

<div dir="rtl">

## الرخصة

[رخصة SIL للخطوط المفتوحة 1.1](OFL.txt): استخدمها في أي عمل، وعدّلها، وضمّنها تطبيقك. لا يجوز بيع الخطوط وحدها.

</div>
