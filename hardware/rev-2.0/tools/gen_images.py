"""Write the pictures of the board that the README and the layout notes show, into docs/images/:

  board-angle.png     3D view from the front left, the display panel on its frame's height and the
                      LD2410S radar module on J6
  board-side.png      3D view from the side, the bottom edge with the USB connector towards the viewer:
                      the parts, the panel above them, its tail's fold, the radar module and the SCD41
  board-top.png       3D view straight from above, without the panel: the parts under it
  board-bottom.png    3D view of the back, with the test pads
  board-island.png    the sensor island from above, close up (2026-12-06)
  board-fpc.png       close-up of the panel's FPC tail folding back under the panel into its connector

Only the angled view, the side view and the close-up show the panel (2026-11-24, Norman): it
covers the whole controller side, so the views from above and from the back are of the board alone.
  copper-top.svg      top copper layer with the board outline
  copper-bottom.svg   bottom copper layer, seen from above through the board (not mirrored)
  designators.png     every part's designator on a plot of both copper layers and the courtyards,
                      seen from above; the parts on the back (the test pads) in blue, seen through
                      the board (2026-12-08, Norman: parts were hard to find in the pictures;
                      the board itself prints no designators)

Run it with the normal Python:  python hardware/rev-2.0/tools/gen_images.py
With --fast it writes only a top view, to hardware/rev-2.0/build/preview-top.png, without
rebuilding the 3D models: a quick look at an intermediate board that leaves docs/ alone.
With --designators it writes only designators.png.
Run it by hand after the board or a 3D model has changed; it is not part of the board check,
so that the repository does not collect a new set of pictures with every run.

The parts KiCad has no 3D model for get theirs from gen_models.py, which this script runs first.

Revision 1.0's top view in the README (docs/images/board-top.png) has the same opaque grey background
(2026-11-22, Norman). Revision 1.0's own gen_images.py is frozen and renders it transparent, so it was
made directly with: kicad-cli pcb render --width 1600 --height 760 --quality basic --background opaque
--side top --zoom 1.8 -o docs/images/board-top.png hardware/rev-1.0/climasense.kicad_pcb
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HW = Path(__file__).resolve().parent.parent
KICAD_CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
KICAD_PYTHON = r"C:\Program Files\KiCad\10.0\bin\python.exe"
PCB = HW / "climasense.kicad_pcb"
OUT =HW.parent.parent / "docs" / "images" / "rev-2.0"
BACKGROUND = "#0d1117"          # behind the copper plots, so they read the same on light and dark pages
# Width of the copper plots in pixels: that of the 3D views as KiCad writes them (1600 asked for),
# so that a page shows plots and views at the same size (2026-11-23, Norman). KiCad gives a plot the
# board's own size in millimetres, which a browser shows 390 pixels wide.
PLOT_WIDTH = 1568


def cli(*args):
    r = subprocess.run([KICAD_CLI, *map(str, args)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"kicad-cli {' '.join(map(str, args[:3]))} failed:\n{r.stdout}\n{r.stderr}")


def render(name, width, height, *view, out=None, board=PCB):
    # Basic quality on purpose: the high setting adds a floor with shadows.
    # An opaque background: with a transparent one, holes and slots show whatever the page
    # behind the picture has (white or dark), which looked like parts or copper.
    cli("pcb", "render", "--width", width, "--height", height, "--quality", "basic", "--background", "opaque",
        *view, "-o", out or OUT / name, board)


def copper(name, layer):
    path = OUT / name
    cli("pcb", "export", "svg", "--mode-single", "--fit-page-to-board", "--exclude-drawing-sheet",
        "--drill-shape-opt", "2", "--layers", f"{layer},Edge.Cuts", "-o", path, PCB)
    svg = path.read_text(encoding="utf-8")
    svg, n = re.subn(r"(<svg\b[^>]*>)", rf'\1\n<rect width="100%" height="100%" fill="{BACKGROUND}"/>', svg, count=1)
    if n != 1:
        raise SystemExit(f"{name}: no <svg> element to put the background into")
    size = re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', svg)
    if not size:
        raise SystemExit(f"{name}: no size in millimetres to replace")
    width, height = float(size.group(1)), float(size.group(2))
    svg = svg.replace(size.group(0), f'width="{PLOT_WIDTH}" height="{round(PLOT_WIDTH * height / width)}"', 1)
    # KiCad leaves spaces after some SVG elements.
    path.write_text(re.sub(r"[ \t]+$", "", svg, flags=re.M), encoding="utf-8", newline="\n")


# The designator map: a copy of the board with its pours unfilled (only tracks and pads remain),
# and every footprint's reference, side and courtyard box, in millimetres on the KiCad sheet.
MAP_SCRIPT = r"""
import json, sys
import wx
wx.DisableAsserts()
import pcbnew
board = pcbnew.LoadBoard(sys.argv[1])
for zone in board.Zones():
    zone.UnFill()
    zone.SetIsFilled(False)
parts = []
for fp in board.GetFootprints():
    back = fp.GetLayer() == pcbnew.B_Cu
    yard = fp.GetCourtyard(pcbnew.B_CrtYd if back else pcbnew.F_CrtYd)
    box = yard.BBox() if yard.OutlineCount() else fp.GetBoundingBox(False)
    parts.append(dict(ref=fp.GetReference(), back=back,
                      box=[pcbnew.ToMM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())]))
edge = board.GetBoardEdgesBoundingBox()
pcbnew.SaveBoard(sys.argv[2], board)
json.dump(dict(parts=parts, edge=[pcbnew.ToMM(v) for v in (edge.GetLeft(), edge.GetTop(), edge.GetRight(), edge.GetBottom())]),
          open(sys.argv[3], "w"))
"""
# The angled view and the side view show the board as assembled, with the radar module that Norman
# solders by hand: a copy of the board whose J6 carries gen_models.py's LD2410S (2026-12-09, Norman). Every other view
# shows J6 as the fab delivers it, its holes empty.
RADAR_SCRIPT = r"""
import sys
import wx
wx.DisableAsserts()
import pcbnew
board = pcbnew.LoadBoard(sys.argv[1])
j6 = board.FindFootprintByReference("J6")
model = pcbnew.FP_3DMODEL()
model.m_Filename = "${KIPRJMOD}/lib/climasense.3dshapes/HiLink_LD2410S.wrl"
j6.Models().clear()
j6.Add3DModel(model)
pcbnew.SaveBoard(sys.argv[2], board)
"""
MAP_LEFT_OUT = ("PNL",)       # the panel's footprints, there for the 3D views only
MAP_LAYERS = (("B.Cu", "#b4c8ec"), ("F.Cu", "#eeb0b0"), ("F.CrtYd", "#e070e0"), ("B.CrtYd", "#e070e0"),
              ("Edge.Cuts", "#808080"))
MAP_LABEL = 0.62               # letter height, mm; parts larger than MAP_LARGE mm2 get MAP_LARGE_SCALE times that
MAP_LARGE, MAP_LARGE_SCALE = 6.0, 1.6
MAP_DPI = 600                  # the smallest names about 15 pixels high


def designators(board, out):
    """Every part's designator on a plot of both copper layers (pours left out) and the courtyards,
    seen from above. A name sits on its part; where it would cover a name placed before, it moves
    above, below or beside the part's courtyard. Smallest parts first, the back's after the top's."""
    import fitz                # PyMuPDF
    k = 72 / 25.4
    tmp = Path(tempfile.mkdtemp())
    try:
        stripped = tmp / "map.kicad_pcb"
        r = subprocess.run([KICAD_PYTHON, "-c", MAP_SCRIPT, str(board), str(stripped), str(tmp / "parts.json")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"designator map: reading the board failed:\n{r.stdout}\n{r.stderr}")
        data = json.loads((tmp / "parts.json").read_text())
        x0, y0, x1, y1 = data["edge"]
        margin = 1.5
        clip = fitz.Rect((x0 - margin) * k, (y0 - margin) * k, (x1 + margin) * k, (y1 + margin) * k)
        doc = fitz.open()
        caption = 3.0
        page = doc.new_page(width=clip.width, height=clip.height + caption * k)
        page.draw_rect(page.rect, color=None, fill=(1, 1, 1))
        for layer, colour in MAP_LAYERS:
            svg = tmp / f"{layer}.svg"
            cli("pcb", "export", "svg", "--mode-single", "--page-size-mode", "0", "--exclude-drawing-sheet",
                "--black-and-white", "--drill-shape-opt", "2", "--layers", layer, "-o", svg, stripped)
            text = svg.read_text(encoding="utf-8").replace("#000000", colour)
            text = re.sub(r"fill:#FFFFFF|fill:#ffffff", "fill:none", text)
            svg.write_text(text, encoding="utf-8")
            plot = fitz.open("pdf", fitz.open(svg).convert_to_pdf())
            page.show_pdf_page(fitz.Rect(0, 0, clip.width, clip.height), plot, 0, clip=clip)
        placed = []
        crowded = []
        parts = [p for p in data["parts"] if not p["ref"].startswith(MAP_LEFT_OUT)]
        area = lambda p: (p["box"][2] - p["box"][0]) * (p["box"][3] - p["box"][1])
        for part in sorted(parts, key=lambda p: (p["back"], area(p))):
            bx0, by0, bx1, by1 = part["box"]
            ref = part["ref"]
            size = MAP_LABEL * (MAP_LARGE_SCALE if area(part) > MAP_LARGE else 1.0)
            w = fitz.get_text_length(ref, fontname="helv", fontsize=size * k) / k + 0.3
            h = size * 1.05
            cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
            gap = 0.1
            spots = [(cx, cy), (cx, by0 - gap - h / 2), (cx, by1 + gap + h / 2),
                     (bx1 + gap + w / 2, cy), (bx0 - gap - w / 2, cy)]
            boxes = [fitz.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2) for x, y in spots]
            free = [b for b in boxes if not any(b.intersects(o) for o in placed)]
            box = free[0] if free else boxes[0]
            if not free:
                crowded.append(ref)
            placed.append(box)
            colour = (0.1, 0.3, 0.8) if part["back"] else (0, 0, 0)
            r = fitz.Rect((box.x0 - x0 + margin) * k, (box.y0 - y0 + margin) * k,
                          (box.x1 - x0 + margin) * k, (box.y1 - y0 + margin) * k)
            page.draw_rect(r, color=colour, fill=(1, 1, 1), width=0.12, fill_opacity=0.9)
            page.insert_text((r.x0 + 0.15 * k, r.y1 - 0.24 * size * k), ref, fontname="helv", fontsize=size * k,
                             color=colour)
        page.insert_text((margin * k, clip.height + 1.6 * k),
                         "ClimaSense revision 2.0 from above. Black: parts on the top; blue: parts on the back, "
                         "seen through the board. Copper: top red, bottom blue; courtyards magenta.",
                         fontname="helv", fontsize=1.2 * k, color=(0, 0, 0))
        page.get_pixmap(dpi=MAP_DPI).save(out)
        if crowded:
            print(f"designator map: no free spot for {', '.join(crowded)} (drawn over another name)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if "--designators" in sys.argv[1:]:
        OUT.mkdir(parents=True, exist_ok=True)
        designators(PCB, OUT / "designators.png")
        print(f"{(OUT / 'designators.png').relative_to(HW.parent.parent)}")
        return
    if "--fast" in sys.argv[1:]:
        out = HW / "build" / "preview-top.png"
        out.parent.mkdir(exist_ok=True)
        render("", 1600, 760, "--side", "top", "--zoom", "1.8", out=out)
        print(f"{out.relative_to(HW.parent.parent)}  {out.stat().st_size / 1024:.0f} kB")
        return
    r = subprocess.run([sys.executable, str(HW / "tools" / "gen_models.py")])
    if r.returncode != 0:
        raise SystemExit("gen_models.py failed - no pictures written.")
    OUT.mkdir(parents=True, exist_ok=True)
    # The angled view is lit from the camera only: KiCad's side lights, on by default, put bright
    # patches of glare on the solder mask there. Seen straight from above it is the other way
    # round (a camera light washes the whole board out), so that view keeps the default lights.
    assembled = HW / "climasense-with-radar.kicad_pcb"
    r = subprocess.run([KICAD_PYTHON, "-c", RADAR_SCRIPT, str(PCB), str(assembled)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"board with the radar module: {r.stdout}\n{r.stderr}")
    try:
        render("board-angle.png", 1600, 800, "--perspective", "--rotate", "-35,0,-20", "--zoom", "1.3", "--pan", "-0.3,0.3,0",
               "--light-side", "0", "--light-camera", "1", board=assembled)
        # from the side, level with the board: how high everything stands (2026-11-24, Norman),
        # the radar module included (2026-12-09)
        render("board-side.png", 1600, 360, "--side", "front", "--zoom", "3.9", "--light-side", "0", "--light-camera", "1",
               board=assembled)
    finally:
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_prl"):
            assembled.with_suffix(ext).unlink(missing_ok=True)
    # close-up of the FPC tail: out of the glass, down in a half circle and back under the panel into J5
    # (aimed at the fold since 2026-12-04; before, it centred on the sensor island and cut the fold off)
    render("board-fpc.png", 1600, 900, "--rotate", "-70,0,-20", "--zoom", "3.6", "--pan", "-2.6,0.2,0",
           "--light-side", "0", "--light-camera", "1")
    # From above and from the back the board is shown without the panel and its tail, which would
    # hide the controller side: a copy of the board without them (gen_pcb.py writes it, next to the
    # board so that the 3D models are found).
    bare = HW / "climasense-without-panel.kicad_pcb"
    r = subprocess.run([KICAD_PYTHON, str(HW / "tools" / "gen_pcb.py"), f"--without-panel={bare}"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"gen_pcb.py --without-panel failed:\n{r.stdout}\n{r.stderr}")
    try:
        render("board-top.png", 1600, 760, "--side", "top", "--zoom", "1.8", board=bare)
        # the back, with the test pads and their labels
        render("board-bottom.png", 1600, 760, "--side", "bottom", "--zoom", "1.8", board=bare)
        # close-up of the sensor island from above: the four sensors of 1.0, the light sensor at the
        # top edge and the microphone at the bottom (2026-12-06; pan and zoom found by trying: the
        # pan's unit depends on the zoom)
        render("board-island.png", 1000, 1000, "--side", "top", "--zoom", "3.0", "--pan", "-4.45,0,0", board=bare)
    finally:
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_prl"):
            bare.with_suffix(ext).unlink(missing_ok=True)
    copper("copper-top.svg", "F.Cu")
    copper("copper-bottom.svg", "B.Cu")
    designators(PCB, OUT / "designators.png")
    for f in sorted(OUT.iterdir()):
        print(f"{f.relative_to(HW.parent.parent)}  {f.stat().st_size / 1024:.0f} kB")


if __name__ == "__main__":
    main()
