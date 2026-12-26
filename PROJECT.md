# ClimaSense

ESP32-based indoor environment sensor. Measures ambient data periodically and publishes it via MQTT to a broker. Wi-Fi credentials are configured through a captive portal served by the device.

The repository contains both the **hardware** (KiCad PCB) and the **firmware**.

These instructions are shared by every coding agent (Codex reads this file, Claude Code reads it through `CLAUDE.md`). Keep them short: rules and commands here, history and reasons in `docs/`. A line that only one agent can act on says so.

## Language

- Everything in this repository is written in **English**: code, comments, commit messages, docs, schematic labels.
- Reply to the user in English, even if they write in German.

## Repository layout

```
hardware/   one folder per board revision: rev-1.0/, rev-2.0/, each a complete KiCad project
            (schematic, PCB, libraries, its own generator scripts, fabrication outputs)
hardware/case/  printed cases per revision (build123d scripts)
firmware/   ESP32 firmware
docs/       Design notes, research, decisions
            docs/hardware/ is flat: pages for one revision are named rev-X.Y-*.md (decided 2026-11-30;
            the frozen rev-1.0 folder links to the shared notes there). Exception: docs/hardware/reviews/
            holds the early design reviews of revision 2.0 (REVIEW*.md), moved from the root 2026-12-23
preorder/   one folder per pre-order check: findings, evidence, frozen order files (large or
            third-party files stay unversioned)
```

## Where things are

- For Rev 2.0 engineering, start with the [system register](docs/hardware/rev-2.0-system.md).
  Reuse verified entries across power, interfaces, assembly and fit. During every investigation,
  [record each new datasheet finding](docs/hardware/rev-2.0-system.md#recording-findings)
  even if nothing changes. The live BOM supplies resistor and capacitor selections.
  Blind reviewers use only their brief. The lead records their evidence after independent work.

- Check [decisions](docs/decisions.md) before revisiting a choice. Record consequential decisions there with assumptions, evidence and reasons to revisit. Research and alternatives live in `docs/research/`, future ideas in `docs/hardware/next-revision.md`.
- Revision 1.0: `docs/hardware/schematic.md` (pin map, BOM with JLCPCB numbers), `layout.md` (board concept, zones, design rules, routing approach, open review findings), `footprints.md`, `ordering.md`, `rev-1.0-bring-up.md` (each board's results).
- Revision 2.0: `docs/hardware/rev-2.0.md` (design history and context; differences from 1.0, complete pin table, test pads), `rev-2.0-history.md` (how it got there), `rev-2.0-bring-up.md`, `rev-2.0-case.md`, the last section of `ordering.md` (ordering steps), the pre-order checks `rev-2.0-preorder-check*.md` with their evidence pages (the newest one is in force), reviews in `docs/hardware/reviews/REVIEW*.md` and `docs/hardware/rev-2.0-review-*.md`.
- Firmware structure (tasks, sensor schedule, components, testing): `docs/firmware/architecture.md`; build, flash, releases, display, board revisions: `firmware/README.md`.

## Working rules (Norman's, apply to every agent)

- **Protect normal operation.** Start with the manufacturer's recommended circuit and values. Prefer safeguards that preserve them. Depart from a circuit or value recommendation only with compelling evidence of a net benefit and verified normal operation under the [fault protection policy](docs/hardware/review-policy.md#proportionate-fault-protection). Mandatory limits and the project's footprint rules still apply.
- **No unjustified additions.** Every part, via, track width or margin beyond what the circuit needs names its source: a maker's document, a decision in `docs/decisions.md`, a calculation, or Norman's wish. None by habit. If something seems worth adding without a source, propose it with the reason and check whether the same reasoning applies elsewhere on the board.
- **Show a proposal before routing.** For a placement change or a change to hand-drawn copper, show a to-scale before/after picture with the distances that matter and wait for a yes before a routing run (runs and the files after them take most of an hour). When asking back about alternatives, restate exactly what will be done. Check silkscreen marks against vias and pads yourself: KiCad does not report silkscreen on a covered via. Exception: an unattended run whose prompt says placement is open may place and redraw by itself, but still draws each change to scale for the report.
- **Triage first.** Apply the [prototype decision](docs/hardware/review-policy.md#prototype-decision) and check [current status](docs/hardware/current-status.md). Routine reviews are read-only except for recording Rev 2.0 datasheet findings in the register. Resolve technical questions independently. Group product, budget and material risk decisions into one short list with a recommendation for each.
- **Approval records intent.** Separate product requirements, engineering decisions and accepted risks. A recorded choice or Norman's approval never proves technical correctness. Respect requirements while checking the suitability of every affected part, including ones Norman chose. Recheck conclusions when assumptions change.
- **Explain parts by function.** In everyday discussions, design proposals, troubleshooting and reviews, introduce each relevant part by its plain-English name, what it does on this board and its reference designator in parentheses. Say where it is. When position or connections matter, show an annotated layout or schematic excerpt from the current revision highlighting the affected parts and paths. Label proposed changes clearly.
- **Blind independent review.** A fresh reviewer gets the artefacts to judge (e.g. `list_pads.py` output and the parts list), not the documents, values or expected findings used to make them; it finds the makers' documents itself. Split by part class.
- **No oscilloscope.** Norman has none. A scope measurement never closes a finding or blocker: settle it at the desk (calculation, simulation with assumptions swept, the maker's figures) or with a multimeter, the firmware's own readings or telemetry, and say what remains unproven. Older scope steps in the bring-up notes are not doable. Ask before assuming any other bench instrument.
- **Explain first.** When Norman asks for an explanation, give it in full, with numbers, before continuing other work; long runs come after his decision.
- **Don't wait long.** Check CI and other remote state directly and act at once; no long poll loops.

### Decision — [short title]

Use this format only when Norman needs to choose. Keep each decision to one screen, excluding visuals. Handle calculations and component selection yourself.

- **Recommendation** — Say what you would do and why in one sentence.
- **Context** — Explain the part's purpose, location and role in the issue. Include an annotated layout or schematic when useful.
- **Problem and risk** — Give the key numbers and what could happen in practice. Distinguish observed faults from possible failures. Say how confident you are and what remains unknown.
- **Options** — Compare viable choices in a short table with columns for option, benefit and downside. Put the recommendation first. Explain what happens if nothing changes. Mention cost and repairability when relevant. Skip the table if there is no real alternative.
- **Your decision** — End with one plain-English question that makes clear what Norman would be approving.

## Hardware ground rules

- EDA tool: **KiCad** (all design files live in `hardware/`, versioned as text).
- **One folder per revision** (decided 2026-11-22), each with its own copy of the scripts in `tools/`. A revision whose boards have been ordered is frozen: never change its files. Revision 1.0 is frozen (ordered 2026-11-20). Revision 2.0 (e-paper display, radar, microphone, light sensor) is designed and cleared for the order of two prototypes (26 December 2026), **not ordered**: the order is Norman's. Commands below use `hardware/rev-<N>/` for the revision being worked on.
- The board is **fully manufactured and assembled by a fab** (PCBA, e.g. JLCPCB / PCBWay). The user does not hand-solder (one exception on revision 2.0: the radar module, bought separately and hand-soldered by Norman).
  - Prefer parts stocked by the assembler's parts library (LCSC for JLCPCB). Record the LCSC / manufacturer part number for every BOM line.
  - SMD only where possible; avoid parts that need manual or through-hole assembly unless the fab offers it.
  - Keep fab outputs (Gerbers, BOM, CPL/position files) reproducible from the KiCad project.
- **Footprints.** Check every applicable maker document, including mounting instructions and newer package drawings. Follow recommended lands, solder mask and paste by default, using nominal values or range midpoints. Allow a documented departure from a recommendation when needed for manufacturability. Explain why and assess mechanical fit, electrical function and assembly reliability. Mandatory manufacturer requirements always apply. See [footprint review](docs/hardware/review-policy.md#footprint-review).
- On revision 2.0 the lands are set in `gen_pcb.py` (`LANDS` by JLCPCB part number, `ROW_LANDS`, `J1_LAND`; an unknown chip part stops the run) and the mask openings by `CHIP_MASK`, `PART_MASK`, `MASK_DEFINED` and `JLC_MASK` (`gen_footprints.py`): see `docs/hardware/footprints.md`, "Lands by the makers' drawings", "Lands inside their makers' ranges", "Solder mask round the chip parts' lands".
- Power: **USB-C** first. Battery operation with charging is a possible later revision: don't block it in the layout, don't build it yet unless decided.
- Temperature/humidity accuracy matters: keep T/RH sensors thermally isolated from the ESP32, regulator and other heat sources (board edge, milled slots, no copper pour under them).

## Revision 1.0 configuration (decided, see `docs/decisions.md`)

- MCU: **ESP32-C6-WROOM-1-N8** (ESP32-C5 with 5 GHz was preferred but not sourceable at the fab).
- Sensors on I2C (IO6/IO7, nothing else on that bus): **SHT45** (T/RH), **SCD41** (CO2), **SGP41** (VOC/NOx), **BMP580** (pressure).
- Extras: RGB status LED, Qwiic connector on its own I2C bus (IO19/IO20) with its own switchable supply (`QWIIC_EN`, off by default), two buttons (combined BOOT/user, and RESET). Not populated, for bring-up: a 3-hole UART0 header (`J3`), a 5-hole header on the sensor side (`J4`: GND, 3V3, SDA, SCL, INT) and four test pads on the supplies. No pogo/Tag-Connect footprint.
- Programming: native USB of the C6 through the USB-C port, OTA when deployed. No USB-UART bridge. UART0 (IO16/IO17) on `J3` as a fallback.
- Not in revision 1.0: ambient light sensor, microphone, battery operation. The BME680 of the breadboard prototypes is dropped.
- Quantity: first order (2026-11-20) 5 boards, 2 assembled; the first two arrived 2026-11-30.

## Working on the schematic

- KiCad 10 is installed at `C:\Program Files\KiCad\10.0` (`bin\kicad-cli.exe` for rule checks, netlist and PDF export).
- `python hardware/rev-<N>/tools/check_schematic.py`: runs ERC, compares KiCad's netlist with the intended one, checks every part has a footprint and every symbol pin a same-numbered pad, plots `hardware/rev-<N>/build/climasense.pdf`. Run it after any schematic change.
- `python hardware/rev-<N>/tools/gen_schematic.py` regenerates and **overwrites** `climasense.kicad_sch`. Only use it while the schematic has not been edited by hand in KiCad; check `git log`/diff first. After layout starts, the `.kicad_sch` is the source of truth.
- Project footprints are in `hardware/rev-<N>/lib/climasense.pretty`, generated by `python hardware/rev-<N>/tools/gen_footprints.py` with each dimension referenced to its datasheet drawing. Change dimensions in the script, never in the `.kicad_mod` files. On revision 2.0 a leadless part whose maker names a stencil thickness has its paste scaled to a 0.10 mm stencil (`STENCIL`).
- The ESP32-C6 pulls IO18–IO23 high while in reset; IO10 and IO11 float. Check `docs/hardware/schematic.md` before moving a signal that must be low at power-up.

## Working on the PCB

- **Generator.** `climasense.kicad_pcb` is created by `tools/gen_pcb.py`, run with KiCad's Python: `"C:\Program Files\KiCad\10.0\bin\python.exe" hardware/rev-<N>/tools/gen_pcb.py`. It places, routes (`route_board.py` on the grid router `router.py`; deterministic), stitches ground, fills pours and ties off pour patches with vias. It **overwrites** the board: never run it once the board has been edited by hand in KiCad. `--no-route` stops after placement; `--attempts=N` limits retries.
- On revision 2.0 the router's search runs compiled with numba (`router_fast.py`); install once with `"C:\Program Files\KiCad\10.0\bin\python.exe" -m pip install --user numba`. Without it the same search runs about 25× slower in Python (`CLIMASENSE_PY_ROUTER=1` forces that).
- **Small changes on revision 2.0:** `gen_pcb.py --keep` reuses the copper of every unchanged net and routes the rest (seconds); `--reroute=NET` forces a net; `--seeds=A-B` tries seeds in parallel and keeps the best clean board. Before anything is ordered, a full run without `--keep` must pass the board check. `gen_images.py --fast` gives a quick top view.
- **Hand-drawn copper** (`PREROUTED` and the named groups in `gen_pcb.py`: supply loops, USB at the connector, SCD41 and BMP581 copper, the `BUNDLE` of lines to the sensor island, `MIC_LOCAL`, `MIC_GND_LINK`, the feeds the router joins at their ends, `free_feeds`, and others). Change those there, on the 0.1 mm grid: every point the router may attach to must be on it, and a 0.5 mm-pitch part is placed so its pads are. Why each exists: `docs/hardware/layout.md` and `rev-2.0.md`.
- **Rules found the hard way** (reasons in `docs/hardware/layout.md`):
  - No track or via under the USB connector's top layer. (Revision 2.0's bottom layer there carries the six lines to the island, decided 2026-12-07.)
  - The bottom layer behind the USB connector stays ground (`USB_GROUND_AREAS`).
  - The SCD41's supply link keeps clear of the sensor's vent hole.
  - Revision 2.0: the panel's fold room (`FOLD_ROOM`) and the board in front of J5 stay free of parts; all test pads are on the back (`BACK_SIDE`), on a via of their line where the line is hand-drawn.
  - Router vias keep 0.09 mm plus the land's mask margin from every SMD land (`MASK_TO_COPPER`).
- The board hangs on a wall in landscape with the USB cable down; the sensor side is arranged so heat rises away from the SHT45. Keep that in mind for any placement change, and ask the user before changing placement.
- `python hardware/rev-<N>/tools/check_pcb.py --require-routed`: KiCad DRC including board-versus-schematic comparison and open-connection count, plus a 3D render to `build/pcb_3d_top.png`. Run it after any board, placement or footprint change. Trust KiCad's count of open connections, not the router's own report.
- `"C:\Program Files\KiCad\10.0\bin\python.exe" hardware/rev-<N>/tools/audit_pcb.py`: measures what DRC does not (lengths against the shortest connection, widths, supply-path resistance, parallel runs, tidiness, pad balance, vias near leadless lands; on revision 2.0 also edge clearances, back-side labels and copper in the areas a maker wants free of it, `FORBIDDEN_COPPER`: add the area there when a new part has one). Run it after every re-route, and look at a KiCad plot of the result as well: several router defects were only found by looking.
- `"C:\Program Files\KiCad\10.0\bin\python.exe" hardware/rev-2.0/tools/list_pads.py [board]`: every pad as it is in a board file (position, size, mask, paste, area ratio, net); reads revision 1.0's board too. Measure footprints with it rather than reading the generator or the notes.
- After a placement change on revision 2.0, bring the small parts' outlines in `hardware/case/rev-2.0/gen_case.py` (`LOW_PARTS`, copied by hand from the board's courtyards) in line and run the case script; its collision check is the only one between case and parts. Commit the shells it writes only if they changed. The case scripts need build123d, which is installed only in WSL:
  `wsl -e bash -lc 'cd /mnt/d/Projekte/Hardware/ClimaSense && uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-2.0/gen_case.py'`
- `python hardware/rev-<N>/tools/gen_images.py` writes the pictures in `docs/images/` (revision 2.0: `docs/images/rev-2.0/`). Run it after the board changes; not part of the board check. Simple 3D models come from `tools/gen_models.py`: change shapes there, with faces pointing outwards, or KiCad renders the part black.
- Scripts that import `pcbnew` must call `wx.DisableAsserts()` first, otherwise KiCad debug alerts pop up as dialogs on the user's screen.
- When passing a net name such as `/I2C_SDA` to a script from Git Bash, set `MSYS_NO_PATHCONV=1`, or the leading slash is rewritten into a Windows path.

## Order files

- `python hardware/rev-<N>/tools/gen_fab.py` writes the JLCPCB order files (Gerber archive, BOM, placement file) into `hardware/rev-<N>/fab/` after running the board check. Write them again after any change to the board. The placement file carries measured rotation and centre corrections (`CORRECTIONS`); only JLCPCB's placement preview confirms them.
- Run `python hardware/rev-2.0/tools/check_fab.py` after `gen_fab.py` and before ordering. It compares the files with the board and checks placements against JLCPCB's EasyEDA footprints.
- **Standing download permission.** In every workflow, including delegated reviews, fetch relevant public manufacturer documents, drawings, application notes and supplier part or footprint records (including JLCPCB, LCSC and EasyEDA) without asking. Send only part numbers and document names. Respect task-specific restrictions and evidence isolation. This permission excludes logins, uploads, contacting suppliers, orders and payments.
- For JLCPCB footprints use `fetch_jlc.py`. If the script receives HTTP 403, open its `--urls` output in a real browser (`--missing` for gaps). Check each response's `result.lcsc.number`, part name and package pads before saving the original JSON as `hardware/rev-2.0/jlc/<LCSC>.json` (git-ignored). If the direct record remains unavailable, use the validated JLC Search fallback in `check_fab.py` and preserve the original response separately under `jlc/jlcsearch/`. Never impersonate a browser. Repeat `check_fab.py`.
- Ordering steps and the preview checklist: `docs/hardware/ordering.md`.

## Hardware workflows

Use the shared instructions in `.agents/skills/`. Claude Code uses `/name` and Codex uses
`$name`. Standing permissions apply only inside the named workflow. Never order or pay.

| Workflow | Purpose |
| --- | --- |
| [engineering-loop](.agents/skills/engineering-loop/SKILL.md) | Explicit unattended engineering through full pre-order verification. Includes local corrections, firmware builds and tests, independent reviews and commits. No purchase or deployment. |
| [hardware-review](.agents/skills/hardware-review/SKILL.md) | Default read-only review of a change or concern |
| [review-fix](.agents/skills/review-fix/SKILL.md) | Independent review and bounded fixes. Use [`resolve [ID ...]`](.agents/skills/review-fix/resolve.md) for unattended follow-through on reported holds, or `since <commit or date>` for changes |
| [preorder-check](.agents/skills/preorder-check/SKILL.md) | Explicit final verification, full or eligible delta, with independent models per `runtimes.md` |
| [order-check](.agents/skills/order-check/SKILL.md) | Explicit comparison of the frozen files with supplier evidence |

For `preorder-check`, resolve the worktree on `refs/heads/main` with `git worktree list --porcelain`
before loading the workflow. Use that local checkout's instructions, skill and committed candidate
even when the chat starts elsewhere. Stop as incomplete if local main cannot be verified.

Keep [current status](docs/hardware/current-status.md) updated when the candidate changes.
Only the final review can freeze a candidate for order preparation. A missing required
review is incomplete. Never convert a partial review into clearance to order.

## Firmware ground rules

- Periodic measurement → publish via MQTT. Captive portal (SoftAP) for Wi-Fi provisioning.
- Framework: **ESP-IDF 6.1, in C++**: no exceptions, no RTTI, no heap-allocating containers in the measurement path; vendor drivers stay C. Project in `firmware/`, built with `idf.py`.
- `firmware/partitions.csv` is fixed once boards are deployed (changing it needs a USB flash of every board): ask before changing it. Since 2026-12-11 it uses two 3.875 MB slots; a board flashed before keeps its 3 MB slots until a full USB flash, so an image must stay below 3 MB while such a board is in use (the build does not check this). Crash and log diagnostics: `components/diagnostics`; reading a core dump: `firmware/README.md`.
- **Settings.** Every run-time setting must be changeable in the captive portal: code takes a settings record (like `net::NetSettings`), never `CONFIG_...` values directly; Kconfig and `sdkconfig.defaults.local` only provide defaults. Wi-Fi credentials go in the git-ignored `firmware/sdkconfig.defaults.local`, never in `sdkconfig.defaults`. Every setting except the Wi-Fi network and the broker must also be changeable over MQTT: a JSON command on `<base>/<id>/set/config`, the retained report on `<base>/<id>/config`, the answer on `<base>/<id>/config/result` (`settings/remote_config.h`; a portal checkbox switches it off). Two more exceptions, portal only: `dedicated_usb_a` (Norman, 2026-12-25; MQTT reports it) and the release of the sensor supply after a fault, which is an action and not a setting. A new setting goes into the portal, `apply_config` and `config_json` together. The sensors have one portal section each (`sensors::SensorSettings`).
- **Bluetooth tag scan** (`components/ble`, portal switch, on by default, runs only with a broker set): passive scan for Find Hub tag frames, published on `<base>/<id>/ble`. The tags' keys never go onto a board or into this repository. The scan stays paused while the setup portal is open and during an update. Background: `docs/research/presence-sensing.md`.
- **E-paper display** (`components/display`, revision 2.0 only; written, not run on a board). Refresh rules in `display/refresh_policy.h`. A display setting is offered in the portal and over MQTT only on a board with a display (`PageModel::display`, `has_display` in `apply_config` and `config_json`). `src/fonts.cpp` is written by `firmware/tools/gen_fonts.py` from the typeface in `components/display/vendor/aileron/`: change sizes and character sets there, never in the file. After a layout change, check the screens with `firmware/tools/screen_preview.cpp` and renew `docs/images/firmware/display-screens.png` with `screen_sheet.py` (`firmware/README.md`, "Display"). `display::kOrientation` is an assumption until a panel shows it.
- **Radar** (`components/radar`, revision 2.0 only; never run on a board): reads an LD2412 or LD2410S and finds out by itself which one is fitted. The setting `radar_installed` is off by default. Presence goes out on `<base>/<id>/presence`.
- **Supplies on revision 2.0** (`components/board`; never run on a board). IO2 reads the board's input current. **Never drive IO2 low**: it raises the input switch's limit. Only the cut-off may drive it high, through `board/cut_ramp.h`, never at a start or as a self-test. The test at every start uses only the chip's pull-up. A supply that was switched off after a fault stays off; every new load must go through the same checks. On a weak USB-A charger the display is the last load to go. Rules: `docs/firmware/architecture.md`.
- Registry components (so far `espressif/mqtt`) are pinned to exact versions in the using component's `idf_component.yml`; `firmware/dependencies.lock` is versioned. Our MQTT component is `telemetry`: the name `mqtt` belongs to the registry component.
- Third-party code lives unchanged in a `vendor/` folder of the component that uses it, with its licence and a README giving source, version, commit and file hashes. Never edit it; update by replacing it with a newer release.
- Pin map in code: `firmware/components/board/include/board/pins.h`, one map per board revision; the firmware reads the board ID (IO2) at start and picks the map. Keep it in step with `docs/hardware/schematic.md` and `docs/hardware/rev-2.0.md`. A new revision needs its own ID level and map, and `board::kFirstRevisionAwareFirmware` must stay 0.9.0.
- Hardware-independent logic stays free of ESP-IDF includes and is covered by GoogleTest unit tests in `firmware/test/host/` (built with g++ in WSL, command in `firmware/README.md`).

## Build, CI and releases

- Build: in PowerShell, `. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1`, then `idf.py build` in `firmware/`. Not needed after a change or before a push: build or test locally only when asked or to debug a CI failure.
- GitHub Actions (`.github/workflows/firmware.yml`) runs the unit tests and `idf.py build` in `espressif/idf:v6.1.1` on every push to `main` that touches `firmware/`. Keep that image tag on the same ESP-IDF version as the local install.
- When the user asks to push, push without building or testing first. Check the CI run afterwards and say whether it passed; until it has, say the push is not verified. Say that new code and tests have not been built or run until CI has done so, and say clearly what has only been built and not run on a board.
- **Signed updates.** Devices install only images signed with our key, and only release builds are signed: `.github/workflows/release.yml` signs on a pushed tag vX.Y.Z or when started by hand on `main` (Actions → Release → Run workflow), with the repository secret `OTA_SIGNING_KEY`. The key's file is `../climasense-keys/ota_signing_key.pem`, outside the repo: **never copy it into the repo or print it**. The repository is public. A board accepts updates only after a signed release was flashed onto it over USB.
- The version comes from git (`firmware/cmake/version.cmake`): `X.Y.Z+<hash>` on a tag, `<branch>-<hash>[-dirty]` otherwise. Devices refuse older versions unless forced, and from 0.11.0 also the running version and one that failed its trial on that board; `force` counts only in a command received live.
- A published release reaches the boards through the homelab service `climasense-ota` by itself, all boards at once. `firmware/tools/ota_rollout.py` (`devices`, `wait-release`, `push`; broker in the git-ignored `firmware/tools/broker.ini`, a copy of `broker.ini.example`) is for looking and test rollouts. **Tagging or starting a release and sending an update are the user's call: ask before each**, and pass `push --yes` only after the user has agreed to that version for those devices. No `--one-at-a-time` unless asked. Details: `firmware/README.md`, "Rolling out a release".
- The deployed boards' data is in Norman's homelab Grafana: Prometheus metrics `climasense_*` (labels `device`, `name`), Loki logs (warnings, errors and the log around a restart only). Raw MQTT logs of the self-heating runs of 2026-12: `docs/research/data/self-heating-2026-12/`.
