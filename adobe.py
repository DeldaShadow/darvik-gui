import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

DESIGN_PROMPT = """Act as a graphic designer. Return only one JSON object for an editable
poster, logo or composition matching the brief. Example schema:
{"width":1080,"height":1350,"layers":[["rect",0,0,1080,1350,"102030"],
["circle",100,100,400,400,"FA5040"],["text",60,750,80,0,"FFFFFF","STUDIO"]]}.
Use 3 to 22 layers in back to front order. Start with full canvas background.
Use integer pixels from top left. Shapes are rect or circle with x,y,width,height.
Text uses x,baseline,font size,0,color,string. Colors are six hex digits.
Use short copy, deliberate whitespace and a distinctive geometric motif.
Allow about 0.65 times font size per character. Never return code."""


def script(app, data):
    if app not in ("Photoshop", "Illustrator"):
        raise ValueError()
    w, h, layers = data["width"], data["height"], data["layers"]
    if not all(type(n) is int and 64 <= n <= 5000 for n in (w, h)):
        raise ValueError()
    if not isinstance(layers, list) or not 1 <= len(layers) <= 24:
        raise ValueError()
    for layer in layers:
        kind, x, y, a, b, color, *text = layer
        if kind not in ("rect", "circle", "text") or not re.fullmatch("[a-fA-F0-9]{6}", color):
            raise ValueError()
        if not all(type(n) is int and 0 <= n <= 5000 for n in (x, y, a, b)):
            raise ValueError()
        if not a or x >= w or y > h:
            raise ValueError()
        if kind == "text":
            if len(text) != 1 or not isinstance(text[0], str) or len(text[0]) > 200:
                raise ValueError()
        elif text or not b:
            raise ValueError()
    payload = json.dumps([w, h, layers], ensure_ascii=True)
    source = Path(__file__).with_name("design.jsx").read_text(encoding="utf8")
    return source + "\ndrawDesign(" + payload + "," + json.dumps(app == "Photoshop") + ");"


def launch(app, data=None):
    source = script(app, data) if data is not None else ""
    if app not in ("Illustrator", "Photoshop"):
        raise ValueError()
    command = """
    $ErrorActionPreference = 'Stop'
    $editor = New-Object -ComObject ($env:DARVIK_EDITOR + '.Application')
    if ($env:DARVIK_EDITOR -eq 'Photoshop') { $editor.Visible = $true }
    if ($env:DARVIK_ART) {
        $result = $editor.DoJavaScript($env:DARVIK_ART)
        if ($result -ne 'created') { throw 'Document creation failed' }
    }
    """
    try:
        subprocess.run(["powershell.exe", "-NoProfile", "-Sta", "-Command", command],
                       env=dict(os.environ, DARVIK_EDITOR=app, DARVIK_ART=source),
                       check=True, timeout=90, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        return
    except subprocess.CalledProcessError as exc:
        if b"80040154" not in exc.stderr:
            raise
    root = Path(os.environ["ProgramFiles"]) / "Adobe"
    pattern = "Adobe Photoshop */Photoshop.exe" if app == "Photoshop" else "Adobe Illustrator */Support Files/Contents/Windows/Illustrator.exe"
    exe = max(root.glob(pattern), default=None)
    if not exe:
        raise FileNotFoundError(app)
    if not source:
        subprocess.Popen([str(exe)])
        return
    with tempfile.TemporaryDirectory(prefix="darvik_art_") as folder:
        jsx = Path(folder) / "design.jsx"
        marker = Path(folder) / "created.txt"
        source += '\nvar resultFile=new File(' + json.dumps(marker.as_posix()) + ');resultFile.open("w");resultFile.write("ok");resultFile.close();'
        jsx.write_text(source, encoding="ascii")
        subprocess.Popen([str(exe), str(jsx)])
        for _ in range(180):
            if marker.exists() and marker.stat().st_size:
                return
            time.sleep(.5)
        raise TimeoutError(app)
