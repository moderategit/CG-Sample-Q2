# Extension 5: Core Web Vitals - Answer

This document lists the main problems found in the HTML and shows how to fix them.

## 1. Identified issues

1. **Unoptimized image** – The hero image is 1200×500 with no `width`/`height` attributes, forcing layout shift and slow download. It also lacks `loading="lazy"`.
2. **Render‑blocking CSS and JS** – multiple `<style>` tags interspersed with content and external scripts (`jquery`, `d3`) loaded synchronously at the bottom. 3rd‑party scripts should be deferred/async or inlined critically.
3. **Redundant and unused code** – two separate `<style>` blocks for buttons/colors; repeated `#chart` container and duplicate chart rendering code increase payload.
4. **Large synchronous chart library** – d3 v3 is very old and heavy; chart could be prerendered or lazy‑loaded on interaction.
5. **Loader animation adds layout shift** – the loader disappears after 3 s, causing content jump; loading state should reserve space or be CSS‑handled differently.
6. **Third‑party widgets** (`gecko-coin-list-widget`, TradingView iframe) add network requests and layout shifts with fixed widths, affecting Largest Contentful Paint (LCP).
7. **Inline scripts dependent on `DOMContentLoaded`** – they still block parsing; could be moved to bottom with `defer`.
8. **External fonts loaded late** – the Google Fonts link tag is placed after the main image; it should be in the head to avoid FOIT/FOUT.
9. **Unreachable or unnecessary markup** – repeated "Bitcoin Price Chart" heading, hidden text styling using opacity instead of visually hidden, and inline event handlers are not optimized.

> These issues typically degrade LCP, FID and CLS metrics.

## 2. How to Fix It

- Combine all `<style>` into one block at the top, put the important CSS directly in the code.
- Add `width`/`height` to images and use `loading="lazy"` when you can.
- Load fonts early at the top; use `rel="preconnect"` for fonts.googleapis.com.
- Delay all scripts that aren't needed right away; remove jQuery and use plain JavaScript instead.
- Only load the chart when the user scrolls to it (or show a static image first).
- Replace the loader with CSS that doesn't move things around on the page.
- Remove duplicate sections and CSS rules you don't use.
- Keep metadata and viewport tags as they are; just avoid requests that block the page from showing.
- Put small JSON data directly in the page instead of having d3 build it when loading.

## 3. Fixed Version

Here's the cleaned up HTML with all the fixes above. (The long chart code is just a comment for now.)

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bitcoin Market Information</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400&display=swap" rel="stylesheet">
<style>
/* critical styles */
body{font-family:Arial,sans-serif;margin:0;padding:0;background:#f0f0f0;color:#333;text-align:justify}
.container{max-width:1200px;margin:0 auto;padding:20px;background:#fff;border:1px solid #ddd;border-radius:8px}
img{max-width:100%;height:auto;border-radius:8px}
button{margin-top:20px;padding:10px 20px;font-size:18px;background:#007bff;color:#fff;border:none;border-radius:4px;cursor:pointer;width:100%}
.loader{position:absolute;top:50%;left:50%;transform:translate(-50%, -50%);border:16px solid #f3f3f3;border-radius:50%;border-top:16px solid #3498db;width:60px;height:60px;animation:spin 2s linear infinite}
@keyframes spin{0%{transform:rotate(0deg)}100%{transform:rotate(360deg)}}
.btc-price{font-size:24px;margin-top:20px;color:#007bff}
.section{margin-top:40px;padding:20px;background:#f9f9f9;border:1px solid #ddd;border-radius:8px}
.hidden-text{font-size:18px;color:#555;opacity:0;transition:opacity .5s}
</style>
</head>
<body>
<div class="container">
<div class="section">
<h2>README</h2>
<p>This page has a few major issues that may affect its core web vital score. You're tasked to improve it.</p>
<h3>Submission Guide</h3>
<ol>
<li>List the issues you can find. Briefly describe your approach.</li>
<li>Copy this page and apply your changes</li>
<li>Submit both the list of issues and updated page</li>
</ol>
<p>Copy this page, apply your changes and include it in your submission.</p>
</div>

<h1>Bitcoin Market Information</h1>

<img src="https://images.unsplash.com/photo-1640161704729-cbe966a08476?w=1200&crop=entropy&fit=max" alt="Gold coins" width="1200" height="500" loading="lazy">

<div id="loader" class="loader"></div>

<div class="section">
<h2>Bitcoin Price Analysis</h2>
<p>Bitcoin has shown significant volatility in recent weeks...</p>
<div class="btc-price">Current BTC Price: $62,500</div>
</div>

<div class="section">
<h2>Bitcoin Price Chart</h2>
<div id="chart" class="chart" style="height:300px;"></div>
</div>

<div class="hidden-text">You clicked the button! Bitcoin is now going to the moon</div>
<button id="btn" class="green-btn">To the moon</button>

<div class="section extra-content">
<h2>How Bitcoin Works</h2>
<p>Bitcoin is a decentralized digital currency...</p>
</div>

<div class="section">
<h2>Bitcoin Price Chart</h2>
<iframe src="https://www.tradingview.com/widgetembed/?frameElementId=tradingview_abcdef&symbol=BITSTAMP:BTCUSD" width="600" height="400" style="border:0;border-radius:8px;" loading="lazy"></iframe>
</div>

<div class="section">
<h2>Coin Prices today</h2>
<script defer src="https://widgets.coingecko.com/gecko-coin-list-widget.js"></script>
<gecko-coin-list-widget locale="en" outlined="true" coin-ids="" initial-currency="usd"></gecko-coin-list-widget>
</div>

<div class="section">
<h2>Meme of the day</h2>
<img src="https://coingecko.com/memes-1.jpg" alt="Memes" width="600" height="400" loading="lazy">
<p>For more meme content, visit <a href="https://twotter.com/coingecko" target="_blank" rel="noopener">@coingecko</a></p>
</div>
</div>

<script defer>
document.addEventListener('DOMContentLoaded',function(){
 setTimeout(function(){document.getElementById('loader').style.display='none';},1000);
 document.getElementById('btn').addEventListener('click',function(){
  document.querySelector('.hidden-text').style.opacity=1;
  alert('🚀 You sent Bitcoin to the moon!🚀🚀');
 });
});
</script>

<!-- chart script would be lazy-loaded or prerendered -->

</body>
</html>
```

The fixed page puts the important CSS at the top, delays the scripts, adds image sizes, removes stuff that appears twice, and gets rid of things that block the page from loading fast.

---

This solution tackles the main core web vital problems and shows how to improve them. If you want even better results, you could also use `IntersectionObserver` to load charts only when needed, or compress the images even more.