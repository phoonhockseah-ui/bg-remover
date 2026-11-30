"""Local background remover with three models.

Run:  python server.py   then open http://127.0.0.1:5000

Models (each loads the first time it is used):
  recommended  BRIA RMBG-1.4   (non-commercial license unless you have an agreement with BRIA)
  portrait     rembg u2net_human_seg  (people)
  general      rembg isnet-general-use (any subject)

Everything stays on your computer.
"""
import io
import os
import threading

from flask import Flask, request, send_file, send_from_directory
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB

_models = {}
_load_lock = threading.Lock()
_run_lock = threading.Lock()


def _load_recommended():
    from transformers import pipeline
    pipe = pipeline("image-segmentation", model="briaai/RMBG-1.4", trust_remote_code=True)
    return lambda image: pipe(image)


def _load_rembg(name):
    from rembg import new_session, remove
    session = new_session(name)
    return lambda image: remove(image, session=session)


LOADERS = {
    "recommended": _load_recommended,
    "portrait": lambda: _load_rembg("u2net_human_seg"),
    "general": lambda: _load_rembg("isnet-general-use"),
}


def get_model(name):
    with _load_lock:
        if name not in _models:
            print(f"Loading model '{name}' (the first use downloads it)...")
            _models[name] = LOADERS[name]()
            print(f"Model '{name}' ready.")
        return _models[name]


@app.get("/")
def index():
    return send_from_directory(HERE, "index.html")


@app.post("/remove")
def remove():
    name = request.args.get("model", "recommended")
    if name not in LOADERS:
        return ("Unknown model.", 400)
    upload = request.files.get("image")
    if upload is None:
        return ("No image received.", 400)
    try:
        image = ImageOps.exif_transpose(Image.open(upload.stream)).convert("RGB")
    except Exception:
        return ("That file is not a readable image.", 400)
    try:
        run = get_model(name)
        with _run_lock:
            result = run(image).convert("RGBA")
        buf = io.BytesIO()
        result.save(buf, format="PNG")
        buf.seek(0)
        return send_file(buf, mimetype="image/png")
    except Exception as exc:  # report the real error to the page
        print(f"Error with model '{name}': {exc}")
        return (f"The '{name}' model failed: {exc}", 500)


if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 (models load when first used).")
    app.run(host="127.0.0.1", port=5000, threaded=True)
