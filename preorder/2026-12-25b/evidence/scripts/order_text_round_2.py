"""Points of the fresh reader of the order texts. usage: order_text_round_2.py <repo> [--write]"""
import sys, pathlib
repo = pathlib.Path(sys.argv[1])
E = {
'docs/hardware/ordering.md': [
 # B1
 ("Mouse-bite tabs only (mm from notch end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 needed). Holes max 0.4mm inside edge. Keep notch open. Mask as drawn",
  "Mouse-bite tabs only (mm from notched end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 tab here). Holes max 0.4mm inside edge. Notch open. Mask as drawn"),
 ("On the production file measure all tabs from the notch end (U4), seen from the component side.",
  "On the production file measure all tabs from the outer end of the board with the notch (U4), not from the notch's inner side, seen from the component side."),
 ("The numbers are mm along the long edge, counted from the short edge with the notch.",
  "The numbers are mm along the long edge, counted from the short edge with the notch (0 mm is the outer edge of the board, not the inner side of the notch)."),
 # B3, C4
 ("no air on U6/U11. Do not bake", "no air on U5/U6/U11. Do not bake"),
 ("X-ray U6-U8 U11 U15 on every board; NO rework", "X-ray U6-U8 U11 U15 each board; NO rework"),
 ("U3: side with 3 pins points to top edge.", "U3: side with 3 pins faces SW1/SW2 edge."),
 # B2
 ("if you must dry it on its tape, at most 45 C. Will you dry any of these three, and how?",
  "if you must dry it on its tape, at most 45 C. Will you dry any of these three, and how? Before anything is mounted, please send us a photo of the label on the reel of U6 (C3659362): it must show Sensirion product number 3.000.960 (SCD41-D-R1)."),
 ("Ask about the laser-marked data matrix on the cap side as supporting evidence. No complete reel history is required.",
  "Ask about the laser-marked data matrix on the cap side as supporting evidence. No complete reel history is required. A question ready to paste into the chat before paying:\n\n"
  "```\n"
  "Part C3659362 (Sensirion SCD41-D-R1): which Sensirion product number is printed on the label of the reel you would use? We need 3.000.960. Could you send a photo of the label?\n"
  "```\n\n"
  "Point 5 of the [message](#revision-20) asks for the label again after the order."),
 # C3
 ("The 0.20 mm copper rings at the shell legs of J1 stay as drawn.",
  "The 0.20 mm copper rings at the shell legs of J1 stay as drawn. The vias inside the round test pads on the back stay open, as in our mask layer; all other vias are tented."),
 # B5
 ("Fixed limits at U6 and U7: at most 245 C everywhere, also on the cap of U6; less than 30 s at the peak, less than 60 s above 220 C, heating below 3 C/s, cooling below 4 C/s. Please aim for a peak of 235 to 245 C, about 60 s above 217 C (U4 needs it) and at most 40 s above 230 C (SW1, SW2). If not everything fits, the fixed limits come first. Which peak and which times will you set, and where on the board do you measure them?",
  "Limits at U6 and U7: at most 245 C everywhere, also on the cap of U6; less than 30 s at the peak, less than 60 s above 220 C, heating below 3 C/s, cooling below 4 C/s. Limit at SW1 and SW2: at most 40 s above 230 C. Please aim for a peak of 235 to 245 C and about 60 s above 217 C (U4 needs it). If not everything fits, the limits at U6 and U7 come first. Which peak, times and preheat will you set, and where on the board do you measure them?"),
 # C5
 ("U8: rubber collet on the closed middle of the lid, not on its two small holes, at most 5 N, low acceleration.",
  "U8: on the closed middle of the lid, not on its two small holes, with a rubber collet if you have one, at most 5 N, low acceleration."),
 ("The times for U4 and the buttons are wishes: an answer that keeps the fixed limits and misses one of them is no reason to stop.",
  "No reason to stop is an answer that keeps the limits at U6 and U7 and misses only one of these: the 60 s for U4, a wish; the 40 s at the buttons, which Alps lists under its recommended conditions (too much heat can weaken their click); the rubber collet at U8, which Bosch recommends for a sister part. Write such an answer down."),
 ("or a tab stands elsewhere, do not approve:", "a tab stands elsewhere, or the label of U6 shows another number than 3.000.960, do not approve:"),
 # C8
 ("**Stop** if a point is refused or the production file differs", "**Stop** if one of points 1 to 7 is refused (the few exceptions and point 8: \"Stop\" under the message) or the production file differs"),
 # B4
 ("At 0.10 mm, the gas sensor uses enlarged openings", "Sensirion recommends a foil of 0.125 to 0.150 mm for the gas sensor (U7). At 0.10 mm it uses openings enlarged to the same amount of paste"),
],
'docs/hardware/rev-2.0-bring-up.md': [
 ("but pink polyethylene bags, bubble foil and foam outgas and offset the SHT45 and the SGP41 (Sensirion's handling instructions for both; [`ordering.md`](ordering.md), assembly remark).",
  "but pink polyethylene bags, bubble foil and foam give off gases that offset the sensors. Sensirion forbids them for the SCD41 and warns of them for the SHT45 and the SGP41 (handling instructions of each; [`ordering.md`](ordering.md), assembly remark)."),
],
'docs/hardware/next-revision.md': [
 ("give them names of our own (F534).", "give them names of our own (F534); the mark for D6's stripe is two short dashes on the board: draw a full bar."),
],
'docs/decisions.md': [
 ("no air on the CO₂ sensor (U6) and the microphone (U11), the notch stays open,", "no air on the humidity sensor (U5), the CO₂ sensor (U6) and the microphone (U11), the notch stays open,"),
],
}
for f, L in E.items():
    p = repo / f; raw = p.read_bytes(); crlf = b'\r\n' in raw; t = raw.decode('utf-8').replace('\r\n', '\n')
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:80])
        t = t.replace(a, b)
    print(f, len(L), 'passages')
    if '--write' in sys.argv: p.write_bytes((t.replace('\n', '\r\n') if crlf else t).encode('utf-8'))
