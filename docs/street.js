const $ = s => document.querySelector(s), still = matchMedia("(prefers-reduced-motion: reduce)").matches;
// The plate: letters shrink when the name is long, as on a real one.
const fit = i => { i.style.fontSize = ""; let n = parseFloat(getComputedStyle(i).fontSize); while (i.scrollWidth > i.clientWidth + 1 && n > 18) i.style.fontSize = (n -= 2) + "px"; };
const names = [$("#ar"), $("#en")]; const refit = () => names.forEach(fit);
const long = 22;
names.forEach(i => { i.addEventListener("input", () => fit(i)); i.addEventListener("beforeinput", e => {
  // One line, and no longer than a plate.
  const add = (e.data || "").length, cut = String(getSelection()).length;
  if (e.inputType === "insertParagraph" || e.inputType === "insertLineBreak" || (e.inputType.startsWith("insert") && i.textContent.length - cut + add > long)) e.preventDefault(); }); }); addEventListener("resize", refit); document.fonts.ready.then(refit);
$("#w").addEventListener("input", e => { names.forEach(i => (i.style.fontWeight = e.target.value)); refit(); });
document.querySelectorAll(".shop").forEach(s => s.querySelector("input").addEventListener("input", e => s.style.setProperty("--w", e.target.value)));
// The bus changes its blind each time it has left the street.
const blinds = ["٢٧ وسط البلد", "41 University", "٨ الملعب", "NJ Mono 27"], text = $("#blind"); let n = 0;
$(".bus").addEventListener("animationiteration", () => { const t = blinds[++n % blinds.length]; text.textContent = t; text.setAttribute("direction", /[؀-ۿ]/.test(t) ? "rtl" : "ltr"); });
// The painted letter grows heavier as it comes into view.
const big = $(".big span"); if (!still) addEventListener("scroll", () => { const r = big.getBoundingClientRect(), t = 1 - Math.min(1, Math.max(0, (r.top + r.height / 2) / innerHeight)); big.style.fontWeight = Math.round(200 + 700 * t); }, { passive: true });
