#!/usr/bin/env python3
"""
Build sponsors-embed.html from sponsors.html.

sponsors.html is the master copy. This script takes everything between the
<h1>Sponsorship</h1> heading and the end of the page content, drops the site
header, footer and navigation, and wraps it for an iframe on the Wix site:
transparent background, noindex, links that leave the frame, and a script that
reports the page height to Wix so the frame can resize itself.

Edit sponsors.html, then run from the site/ folder:

    python3 tools/build_sponsors_embed.py

Standard library only.
"""
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
SRC = SITE / "sponsors.html"
OUT = SITE / "sponsors-embed.html"

html = SRC.read_text(encoding="utf-8")

# Content: from just after the <h1> to the closing </div> of .wrap before </section>
m = re.search(r"<h1>Sponsorship</h1>\s*(.*?)\s*</div>\s*</section>", html, re.S)
if not m:
    sys.exit("Could not find the page content in sponsors.html (has the <h1> changed?)")
body = m.group(1)

# Links to other pages of the static site make no sense inside a Wix iframe.
# Drop "<a href="perth.html">More about Perth</a>." and similar internal links,
# keeping the text before them.
body = re.sub(r'\s*<a href="(?!https?:|mailto:|assets/)[^"]+">[^<]*</a>\.', "", body)

# Anything that leaves the page must leave the frame, not load inside it.
body = body.replace('<a class="go"\n               href="mailto:',
                    '<a class="go" target="_top"\n               href="mailto:')
body = re.sub(r'<a (class="[^"]*" )?href="assets/docs/',
              lambda mm: f'<a {mm.group(1) or ""}target="_blank" rel="noopener" href="assets/docs/',
              body)
body = body.replace('<a class="prospectus-pages" href="assets/docs/',
                    '<a class="prospectus-pages" target="_blank" rel="noopener" href="assets/docs/')

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IMHWS-1 sponsorship</title>
<meta name="robots" content="noindex">
<!-- GENERATED FILE: do not edit. Edit sponsors.html, then run
     python3 tools/build_sponsors_embed.py -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/site.css">
<style>
  /* Embed-only: no page chrome, no outer padding, transparent background so
     it takes the colour of whatever Wix section it sits in. */
  html, body {{ overflow-x: hidden; background: transparent; margin: 0; }}
  .embed-wrap {{ max-width: 1180px; margin: 0 auto; padding: 4px 16px 16px; }}
  /* Room for the hover lift so the top card's shadow is not clipped */
  .tiers {{ padding-top: 4px; }}
</style>
</head>
<body>
<div class="embed-wrap">

{body}

</div>

<script src="assets/js/tiers.js"></script>
<script>
  /* Tell the Wix page how tall we are, so the iframe can follow the content
     instead of showing an inner scrollbar or a tall empty box on mobile.
     Same message as the other embeds: {{type: 'imhws-height', height: N}}. */
  (function () {{
    var wrap = document.querySelector('.embed-wrap');
    var last = 0;
    function send() {{
      var h = Math.ceil(wrap.getBoundingClientRect().height) + 16;
      if (h && h !== last) {{
        last = h;
        parent.postMessage({{ type: 'imhws-height', height: h }}, '*');
      }}
    }}
    window.imhwsMeasure = send;
    window.addEventListener('load', send);
    window.addEventListener('resize', send);
    if (window.ResizeObserver) new ResizeObserver(send).observe(wrap);
    document.querySelectorAll('img').forEach(function (img) {{
      img.addEventListener('load', send);
    }});
    /* The host often resizes the frame after the first report; poll for a
       while, then keep a slow heartbeat for later reflows. */
    var ticks = 0;
    var poll = setInterval(function () {{
      send();
      if (++ticks > 40) clearInterval(poll);
    }}, 500);
    setInterval(send, 3000);
  }})();
</script>
</body>
</html>
"""

OUT.write_text(page, encoding="utf-8")
print(f"Wrote {OUT.name} ({len(page):,} bytes)")
