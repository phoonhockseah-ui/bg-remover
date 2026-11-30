# Local background remover

1. Install Python 3.8 or newer.
2. In this folder run:  pip install -r requirements.txt
3. Start it:            python server.py
4. Open http://127.0.0.1:5000 in your browser.

Models load the first time you use them (a few minutes each, then cached):
- Recommended: BRIA RMBG-1.4 (about 176 MB, non-commercial license)
- Portrait:    rembg u2net_human_seg (about 170 MB)
- General:     rembg isnet-general-use (about 170 MB)

Notes
- Images stay on your computer.
- If one model fails, the page shows the error and you can switch to another.
- Replace [YOUR BRAND] and [YOUR TERMS OF SERVICE] in index.html.

## Licenses
The Recommended model (BRIA RMBG-1.4) is free for non-commercial use only.
Commercial use needs an agreement with BRIA. Portrait and General use the
open-source rembg models. Check each license before commercial use.
