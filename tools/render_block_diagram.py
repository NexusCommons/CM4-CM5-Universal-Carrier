# SPDX-License-Identifier: GPL-3.0-only
"""Generate the Rev A carrier architecture block diagram (SVG)."""
from __future__ import annotations

from html import escape

W, H = 1500, 960
BG = "#081a30"
PANEL = "#0f2b4e"
PANEL2 = "#123761"
LINE = "#2a527f"
TEXT = "#eaf2fb"
MUTED = "#a7bdd5"
CYAN = "#4cc9f0"
ORANGE = "#ffb454"
RED = "#ff6b6b"
GREEN = "#5dd39e"
YELLOW = "#ffd166"


def box(x, y, w, h, title, lines, accent=CYAN, fill=PANEL, title_size=17, line_size=13, rx=14):
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{LINE}" stroke-width="1.5"/>',
             f'<rect x="{x}" y="{y}" width="6" height="{h}" rx="3" fill="{accent}"/>']
    parts.append(f'<text x="{x+24}" y="{y+30}" font-size="{title_size}" font-weight="700" fill="{TEXT}">{escape(title)}</text>')
    for i, line in enumerate(lines):
        parts.append(f'<text x="{x+24}" y="{y+53+i*19}" font-size="{line_size}" fill="{MUTED}">{escape(line)}</text>')
    return "".join(parts)


def arrow(x1, y1, x2, y2, color=LINE, width=2, dash=None, marker="arr"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" '
            f'marker-end="url(#{marker})"{d}/>')


def generate() -> str:
    p = []
    p.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Rev A universal carrier architecture block diagram">')
    p.append('<defs>'
             '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#4cc9f0"/></marker>'
             '<marker id="arrw" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#ffb454"/></marker>'
             '<marker id="arrg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#5dd39e"/></marker>'
             '<radialGradient id="glow" cx="50%" cy="0%" r="80%"><stop offset="0%" stop-color="#1a4a80"/><stop offset="100%" stop-color="#081a30"/></radialGradient>'
             '</defs>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#glow)"/>')
    p.append(f'<text x="46" y="52" font-size="30" font-weight="750" fill="{TEXT}">CM4 / CM5 Universal Carrier <tspan fill="{CYAN}">— Rev A architecture</tspan></text>')
    p.append(f'<text x="46" y="80" font-size="14.5" fill="{MUTED}">Matrix-derived baseline · one dual 100-pin module site · 12 V input · profile jumpers, not firmware trust</text>')

    # ── Peripheral blocks ────────────────────────────────────────────────
    p.append(box(40, 112, 350, 96, "HDMI 0 — Type-A", ["TMDS 170/172/176/178/182/184/188/190", "CEC 151 · HPD 153 · DDC 199/200 · ESD + level shift"], CYAN))
    p.append(box(1110, 112, 350, 96, "Gigabit Ethernet — MagJack", ["MDI pairs 3/4/5/6 · 9/10/11/12", "Integrated magnetics · Bob Smith termination · LEDs DNP"], GREEN))
    p.append(box(40, 236, 350, 96, "USB 2.0 OTG — host baseline", ["D+/D− 105/103 · ID 101 → GND", "USB-A + 1.5 A VBUS switch · DNP USB-C device option"], CYAN))
    p.append(box(1110, 236, 350, 96, "M.2 M-key — PCIe x1 NVMe", ["102 CLKREQ# · 109 PERST# · 110/112 REFCLK", "116/118 RX · 122/124 TX · 3.3 V via gated 3 A switch"], CYAN))
    p.append(box(40, 360, 350, 96, "microSD — 4-bit SDMMC0", ["57/61/62/63/67/69 · power enable 75", "pin 76 selector: SD_DET / CR2032 VBAT / OPEN"], ORANGE))
    p.append(box(1110, 360, 350, 96, "USB 3.0 host — optional DNP", ["Pi CM5 only: 111 + 128/130/134/136/140/142", "USB-A · 0.1 µF TX coupling · VBUS switch by pin 111"], ORANGE))

    # ── Central module site ──────────────────────────────────────────────
    p.append(f'<rect x="440" y="112" width="620" height="470" rx="18" fill="{PANEL2}" stroke="{CYAN}" stroke-width="2"/>')
    p.append(f'<text x="470" y="148" font-size="20" font-weight="750" fill="{TEXT}">Universal module site — top side</text>')
    p.append(f'<text x="470" y="171" font-size="13.5" fill="{MUTED}">2 × 100-pin mezzanine sockets · 4.0 mm stack (2.5 mm under-module clearance)</text>')
    # socket A and B
    for x, label, rng in ((480, "Connector A", "pins 1–100"), (870, "Connector B", "pins 101–200")):
        p.append(f'<rect x="{x}" y="196" width="150" height="250" rx="10" fill="#0a203b" stroke="{CYAN}" stroke-width="1.8"/>')
        p.append(f'<text x="{x+75}" y="232" text-anchor="middle" font-size="17" font-weight="700" fill="{CYAN}">{label}</text>')
        p.append(f'<text x="{x+75}" y="255" text-anchor="middle" font-size="13" fill="{MUTED}">{rng}</text>')
        for k in range(9):
            yy = 278 + k * 17
            p.append(f'<rect x="{x+22}" y="{yy}" width="106" height="5" rx="2.5" fill="#1f4f84"/>')
    # third connector keepout
    p.append(f'<rect x="648" y="196" width="204" height="250" rx="10" fill="rgba(255,107,107,.08)" stroke="{RED}" stroke-width="1.5" stroke-dasharray="7 6"/>')
    p.append(f'<text x="750" y="292" text-anchor="middle" font-size="15" font-weight="700" fill="#ff9c9c">THIRD CONNECTOR</text>')
    p.append(f'<text x="750" y="314" text-anchor="middle" font-size="15" font-weight="700" fill="#ff9c9c">KEEPOUT</text>')
    p.append(f'<text x="750" y="342" text-anchor="middle" font-size="12.5" fill="#ffd0d0">Radxa CM3 / CM5 J1</text>')
    p.append(f'<text x="750" y="362" text-anchor="middle" font-size="12.5" fill="#ffd0d0">no socket · no 5 V</text>')
    p.append(f'<text x="750" y="382" text-anchor="middle" font-size="12.5" fill="#ffd0d0">no tall parts / exposed pads</text>')
    p.append(f'<text x="470" y="482" font-size="13" fill="{TEXT}" font-weight="650">Guardrails for this site</text>')
    p.append(f'<text x="470" y="504" font-size="12.6" fill="{MUTED}">• 50 GND pins bonded · pin 167 deliberately open (Libre GPIOX_9)</text>')
    p.append(f'<text x="470" y="524" font-size="12.6" fill="{MUTED}">• pin 76 → SD_DET / VBAT / OPEN selector · pin 78 → CM_3V3 or CM_1V8</text>')
    p.append(f'<text x="470" y="544" font-size="12.6" fill="{MUTED}">• pin 106 → 5 V_HDMI jumper only for Radxa CM5 at 4.0 V · otherwise open</text>')

    # ── Arrows peripheral ↔ sockets ──────────────────────────────────────
    p.append(arrow(390, 160, 478, 228))
    p.append(arrow(1110, 160, 1022, 228))
    p.append(arrow(390, 284, 478, 302))
    p.append(arrow(1110, 284, 1022, 302))
    p.append(arrow(390, 408, 478, 382))
    p.append(arrow(1110, 408, 1022, 382))
    p.append(f'<text x="405" y="190" font-size="11.5" fill="{MUTED}">TMDS / DDC / CEC / HPD</text>')
    p.append(f'<text x="1020" y="190" font-size="11.5" fill="{MUTED}" text-anchor="end">4 × MDI pairs</text>')
    p.append(f'<text x="405" y="270" font-size="11.5" fill="{MUTED}">USB 2.0</text>')
    p.append(f'<text x="1020" y="270" font-size="11.5" fill="{MUTED}" text-anchor="end">PCIe x1</text>')
    p.append(f'<text x="405" y="440" font-size="11.5" fill="{MUTED}">SDMMC0</text>')
    p.append(f'<text x="1020" y="440" font-size="11.5" fill="{MUTED}" text-anchor="end">DNP CM5 option</text>')

    # ── Power tree ───────────────────────────────────────────────────────
    y0 = 622
    p.append(f'<rect x="40" y="{y0}" width="1420" height="250" rx="18" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>')
    p.append(f'<text x="66" y="{y0+34}" font-size="19" font-weight="750" fill="{TEXT}">Power tree and profile controls</text>')
    p.append(f'<text x="66" y="{y0+56}" font-size="13" fill="{MUTED}">12 V nominal (9–24 V) · 4 A adapter minimum · all carrier load switches gated by module CM_3V3 sense</text>')
    # input + protection
    p.append(box(66, y0 + 78, 210, 134, "12 V DC input", ["2.1 × 5.5 mm barrel", "reverse-polarity FET", "eFuse / fuse + TVS", "input bulk caps"], ORANGE, "#0a203b", 16, 12.5))
    # module rail
    p.append(box(330, y0 + 78, 330, 134, "VSYS_CM — module rail", ["dedicated buck · 4 A continuous / 6 A peak", "VSEL: OFF / 5V0 / 4V0 (break-before-make)", "4.75–5.25 V for Pi · 4.0 V for Radxa/ArmSoM", "6× 22 µF + 100 nF at pins 77/79/81/83/85/87"], ORANGE, "#0a203b", 16, 12.5))
    # carrier rails
    p.append(box(714, y0 + 78, 330, 134, "Carrier rails", ["5V_SYS 5.0 V / 3 A → USB VBUS · HDMI · DNP USB3", "3V3_SYS 3.3 V / 4 A → M.2 (3 A switch) · SD", "M.2 & SD power enabled only after CM_3V3 valid", "module 3V3/1V8 outputs are sense/reference only"], CYAN, "#0a203b", 16, 12.5))
    # module outputs
    p.append(box(1098, y0 + 78, 330, 134, "Module reference outputs", ["pins 84/86 CM_3V3 → pin 78 VREF (3.3 V default)", "pins 88/90 CM_1V8 → optional 1.8 V VREF", "pin 99 → open-drain PWR KEY to GND only", "no external pull-up into module before VSYS_CM"], GREEN, "#0a203b", 16, 12.5))
    p.append(arrow(276, y0 + 145, 330, y0 + 145, ORANGE, 2, marker="arrw"))
    p.append(arrow(660, y0 + 145, 714, y0 + 145, ORANGE, 2, marker="arrw"))
    p.append(arrow(1044, y0 + 145, 1098, y0 + 145, GREEN, 2, marker="arrg"))
    # control jumpers bottom strip
    jy = y0 + 220
    p.append(f'<text x="66" y="{jy}" font-size="12.4" fill="{MUTED}"><tspan fill="{TEXT}" font-weight="700">Install-time selections:</tspan>  VSEL (OFF/5V0/4V0) · RADXA_5V_HDMI (Radxa 4 V only) · SD_DET_VBAT (pin 76) · VREF_SEL (pin 78) · BOOT_RECOVERY (Pi only) · EEPROM_WP · USB2_ROLE</text>')
    p.append(f'<text x="66" y="{jy+22}" font-size="12.4" fill="{MUTED}"><tspan fill="{TEXT}" font-weight="700">Software contract:</tspan>  one Debian/Ubuntu ARM64 userspace · per-module U-Boot, kernel and device tree · carrier ID from DTB compatible string + install-time profile</text>')

    # candidate modules footer line
    p.append(f'<text x="46" y="{H-18}" font-size="12" fill="#7f99b6">Candidates: Raspberry Pi CM4 / CM5 · Radxa CM5 / CM5 Lite / CM3 · ArmSoM CM5 · Libre Alta / Solitude · Pine64 SOQuartz     ·     Not a fabrication drawing; no PCB layout yet.</text>')
    p.append('</svg>')
    return "\n".join(p) + "\n"


if __name__ == "__main__":
    from pathlib import Path
    out = Path(__file__).resolve().parents[1] / "docs" / "images" / "carrier-block-diagram.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(generate(), encoding="utf-8")
    print("wrote", out)
