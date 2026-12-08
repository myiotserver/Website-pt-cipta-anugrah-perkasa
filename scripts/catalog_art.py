"""Original vector product illustrations and data charts for the CAP catalogue.

Illustrations are generic, stylised renderings of a product type drawn for CAP;
they are not manufacturer artwork and do not depict exact models. Place an
official photo at assets/catalog/photos/<series-id>.(jpg|png|webp) to replace one.
"""
import math

RED = '#EC3223'
DARK = '#2f3237'
MID = '#5b6068'
LINE = '#1f2226'

DEFS = f'''<defs>
<linearGradient id="gSteel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f5f7"/><stop offset=".45" stop-color="#d9dce1"/><stop offset="1" stop-color="#a9aeb6"/></linearGradient>
<linearGradient id="gSteelH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b3b8bf"/><stop offset=".5" stop-color="#f2f3f5"/><stop offset="1" stop-color="#9da2aa"/></linearGradient>
<linearGradient id="gBody" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbfbfc"/><stop offset="1" stop-color="#d7dade"/></linearGradient>
<linearGradient id="gDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4e55"/><stop offset="1" stop-color="#25282c"/></linearGradient>
<linearGradient id="gRed" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f25a4d"/><stop offset="1" stop-color="#c8241a"/></linearGradient>
<linearGradient id="gBlue" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5d7da6"/><stop offset="1" stop-color="#2f4b70"/></linearGradient>
<linearGradient id="gScreen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b4a5c"/><stop offset="1" stop-color="#16202b"/></linearGradient>
<radialGradient id="gShadow"><stop offset="0" stop-color="#000" stop-opacity=".22"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
</defs>'''


def shadow(cx, cy, rx, ry=7):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#gShadow)"/>'


def box3d(x, y, w, h, d=14, front='url(#gBody)', side='#b9bdc3', top='#eef0f2', stroke=LINE):
    """Simple oblique box: front face at (x,y,w,h), depth d to the upper right."""
    return (f'<path d="M{x},{y} l{d},{-d*0.6} h{w} l{-d},{d*0.6} z" fill="{top}" stroke="{stroke}" stroke-width=".8"/>'
            f'<path d="M{x+w},{y} l{d},{-d*0.6} v{h} l{-d},{d*0.6} z" fill="{side}" stroke="{stroke}" stroke-width=".8"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{front}" stroke="{stroke}" stroke-width=".8"/>')


def motor(x, y, w, h, color='url(#gBlue)', fins=True, flange=True):
    """Side view of a TEFC motor body, shaft to the left."""
    out = [f'<rect x="{x-14}" y="{y+h/2-3}" width="16" height="6" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>']
    if flange:
        out.append(f'<rect x="{x}" y="{y-4}" width="7" height="{h+8}" rx="2" fill="{color}" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="{x+6}" y="{y}" width="{w}" height="{h}" rx="{h*0.18}" fill="{color}" stroke="{LINE}" stroke-width=".8"/>')
    if fins:
        n = int(w / 7)
        for i in range(1, n):
            fx = x + 6 + i * w / n
            out.append(f'<line x1="{fx:.1f}" y1="{y+3}" x2="{fx:.1f}" y2="{y+h-3}" stroke="#000" stroke-opacity=".22" stroke-width="1.4"/>')
    out.append(f'<rect x="{x+6}" y="{y+3}" width="{w}" height="{h*0.22:.1f}" rx="3" fill="#fff" fill-opacity=".18"/>')
    # fan cowl
    out.append(f'<path d="M{x+6+w},{y+2} q{h*0.28:.1f},{h*0.1:.1f} {h*0.28:.1f},{h/2-2:.1f} q0,{h/2-2:.1f} {-h*0.28:.1f},{h/2-2:.1f} z" fill="url(#gDark)" stroke="{LINE}" stroke-width=".8"/>')
    # terminal box
    tw = min(30, w * 0.35)
    out.append(f'<rect x="{x+6+w*0.38:.1f}" y="{y-h*0.2:.1f}" width="{tw:.1f}" height="{h*0.22:.1f}" rx="2" fill="{color}" stroke="{LINE}" stroke-width=".8"/>')
    return ''.join(out)


def feet(x, y, w):
    return f'<path d="M{x},{y} h{w} l4,6 h{-w-8} z" fill="url(#gDark)"/>'


def drive_unit(x, y, w, h, keypad=True, accent=RED):
    out = [box3d(x, y, w, h, d=12)]
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h*0.1:.1f}" fill="{accent}"/>')
    if keypad:
        kx, ky, kw = x + w * 0.18, y + h * 0.18, w * 0.64
        out.append(f'<rect x="{kx:.1f}" y="{ky:.1f}" width="{kw:.1f}" height="{h*0.42:.1f}" rx="3" fill="url(#gDark)"/>')
        out.append(f'<rect x="{kx+4:.1f}" y="{ky+4:.1f}" width="{kw-8:.1f}" height="{h*0.14:.1f}" rx="1.5" fill="#9ad1a8"/>')
        for r in range(2):
            for c in range(3):
                out.append(f'<circle cx="{kx+kw*(0.25+c*0.25):.1f}" cy="{ky+h*(0.27+r*0.08):.1f}" r="{max(1.6,w*0.035):.1f}" fill="#c9ccd1"/>')
    for i in range(5):
        out.append(f'<line x1="{x+w*0.2:.1f}" y1="{y+h*(0.72+i*0.045):.1f}" x2="{x+w*0.8:.1f}" y2="{y+h*(0.72+i*0.045):.1f}" stroke="{MID}" stroke-width="1.2"/>')
    return ''.join(out)


def volute(cx, cy, r, color='url(#gBlue)'):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" stroke="{LINE}" stroke-width=".9"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.55:.1f}" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="1.2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*0.18:.1f}" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')


def flange_v(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>'


def flange_h(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>'


def art_vfd_small():
    return shadow(120, 160, 50) + drive_unit(92, 40, 52, 116)


def art_vfd():
    return shadow(120, 162, 60) + drive_unit(86, 28, 64, 132)


def art_vfd_large():
    return shadow(120, 166, 78) + drive_unit(80, 14, 78, 150) + f'<rect x="88" y="128" width="62" height="8" fill="{MID}" opacity=".5"/>'


def art_softstarter():
    out = [shadow(120, 160, 64), box3d(78, 46, 84, 108, d=12)]
    out.append(f'<rect x="78" y="46" width="84" height="12" fill="{RED}"/>')
    out.append(f'<rect x="92" y="70" width="56" height="26" rx="2" fill="url(#gScreen)"/>')
    for i in range(3):
        out.append(f'<rect x="97" y="{75+i*6}" width="{30+i*6}" height="2.5" fill="#8fd0ff" opacity=".8"/>')
    for i in range(4):
        out.append(f'<rect x="{94+i*14}" y="104" width="9" height="6" rx="1.5" fill="{MID}"/>')
    for i in range(3):
        out.append(f'<circle cx="{96+i*24}" cy="140" r="5" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".6"/>')
    return ''.join(out)


def art_cylinder():
    out = [shadow(120, 140, 95, 8)]
    out.append(f'<rect x="40" y="84" width="26" height="6" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')  # rod
    out.append(f'<rect x="64" y="70" width="18" height="34" rx="2" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="82" y="73" width="110" height="28" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>')
    for yy in (78, 96):
        out.append(f'<line x1="84" y1="{yy}" x2="190" y2="{yy}" stroke="#7c828a" stroke-width="1"/>')
    out.append(f'<rect x="192" y="70" width="18" height="34" rx="2" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<circle cx="73" cy="64" r="4" fill="{DARK}"/><circle cx="201" cy="64" r="4" fill="{DARK}"/>')
    out.append(f'<rect x="69" y="60" width="8" height="10" fill="{MID}"/><rect x="197" y="60" width="8" height="10" fill="{MID}"/>')
    out.append(f'<rect x="120" y="69" width="26" height="5" rx="2" fill="{RED}"/>')  # sensor
    out.append(f'<rect x="30" y="80" width="12" height="14" rx="2" fill="url(#gDark)"/>')
    return ''.join(out)


def art_valve_terminal():
    out = [shadow(120, 150, 100, 8), box3d(30, 110, 180, 24, d=10, front='url(#gSteel)')]
    for i in range(8):
        x = 38 + i * 21
        out.append(box3d(x, 52, 17, 58, d=8, front='url(#gBody)'))
        out.append(f'<rect x="{x}" y="52" width="17" height="10" fill="{DARK}"/>')
        out.append(f'<circle cx="{x+8.5}" cy="70" r="2" fill="{RED if i % 3 == 0 else "#9aa0a8"}"/>')
    out.append(box3d(8, 70, 22, 64, d=10, front='url(#gDark)', side='#24272b', top='#55595f'))
    out.append(f'<circle cx="19" cy="90" r="5" fill="#9aa0a8"/>')
    for i in range(8):
        out.append(f'<circle cx="{46+i*21}" cy="122" r="3.2" fill="#3c4046"/>')
    return ''.join(out)


def art_frl():
    out = [shadow(120, 162, 80, 8), f'<rect x="40" y="52" width="160" height="16" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>']
    for i, (cap, bowl) in enumerate([('#d9dce1', True), (RED, False), ('#d9dce1', True)]):
        x = 52 + i * 50
        out.append(box3d(x, 40, 36, 38, d=8))
        out.append(f'<circle cx="{x+18}" cy="30" r="10" fill="{cap}" stroke="{LINE}" stroke-width=".8"/>' if not bowl else f'<rect x="{x+10}" y="22" width="16" height="18" rx="3" fill="{DARK}"/>')
        if bowl:
            out.append(f'<path d="M{x+6},78 h24 v44 q-12,14 -24,0 z" fill="#cfe6f5" fill-opacity=".85" stroke="{LINE}" stroke-width=".8"/>')
            out.append(f'<rect x="{x+12}" y="120" width="12" height="16" fill="{MID}"/>')
        else:
            out.append(f'<circle cx="{x+18}" cy="98" r="15" fill="#fff" stroke="{LINE}" stroke-width=".8"/>')
            out.append(f'<line x1="{x+18}" y1="98" x2="{x+26}" y2="90" stroke="{RED}" stroke-width="1.6"/>')
    out.append(f'<rect x="20" y="54" width="20" height="12" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/><rect x="200" y="54" width="20" height="12" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    return ''.join(out)


def art_servo():
    out = [shadow(118, 160, 100, 8)]
    out.append(drive_unit(24, 40, 52, 112, keypad=False))
    out.append(f'<rect x="34" y="62" width="32" height="20" rx="2" fill="url(#gScreen)"/>')
    out.append(f'<rect x="96" y="80" width="98" height="56" rx="6" fill="url(#gDark)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="96" y="76" width="22" height="64" rx="3" fill="url(#gDark)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="80" y="104" width="18" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="150" y="68" width="18" height="14" rx="2" fill="{RED}"/>')
    out.append(f'<path d="M76,132 C110,170 150,170 159,82" fill="none" stroke="{RED}" stroke-width="3"/>')
    return ''.join(out)


def art_pump_endsuction():
    out = [shadow(120, 158, 100, 8), f'<rect x="22" y="140" width="196" height="10" fill="url(#gDark)"/>']
    out.append(volute(68, 92, 36))
    out.append(flange_v(26, 80, 8, 26))
    out.append(f'<rect x="34" y="84" width="10" height="18" fill="url(#gBlue)"/>')
    out.append(flange_h(55, 40, 26, 8) + f'<rect x="59" y="48" width="18" height="12" fill="url(#gBlue)"/>')
    out.append(f'<rect x="104" y="84" width="20" height="16" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="108" y="78" width="12" height="28" fill="{RED}" opacity=".9"/>')
    out.append(motor(138, 68, 62, 48))
    out.append(f'<path d="M50,128 h40 v12 h-40 z M146,118 h50 v22 h-50 z" fill="url(#gDark)"/>')
    return ''.join(out)


def art_pump_inline():
    out = [shadow(120, 166, 60, 8)]
    out.append(flange_v(40, 128, 8, 26) + flange_v(192, 128, 8, 26))
    out.append(f'<rect x="48" y="132" width="144" height="18" fill="url(#gBlue)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<path d="M88,150 v-34 h64 v34 z" fill="url(#gBlue)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="96" y="100" width="48" height="16" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<g transform="rotate(-90 120 60)">{motor(80, 36, 70, 48)}</g>')
    return ''.join(out)


def art_pump_split():
    out = [shadow(120, 160, 104, 8), f'<rect x="20" y="144" width="200" height="8" fill="url(#gDark)"/>']
    out.append(f'<path d="M30,96 q0,-46 54,-46 q54,0 54,46 z" fill="url(#gBlue)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<path d="M30,96 q0,34 54,34 q54,0 54,-34 z" fill="#3a5a84" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<line x1="24" y1="96" x2="144" y2="96" stroke="{LINE}" stroke-width="2"/>')
    for i in range(7):
        out.append(f'<circle cx="{36+i*16}" cy="96" r="2.2" fill="#c9ccd1"/>')
    out.append(flange_h(52, 128, 22, 8) + flange_h(94, 128, 22, 8))
    out.append(f'<rect x="56" y="136" width="14" height="8" fill="#3a5a84"/><rect x="98" y="136" width="14" height="8" fill="#3a5a84"/>')
    out.append(f'<rect x="138" y="90" width="22" height="12" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(motor(170, 72, 42, 48, fins=True))
    return ''.join(out)


def art_pump_vertical():
    out = [shadow(120, 172, 50, 6)]
    out.append(f'<rect x="60" y="100" width="120" height="10" fill="url(#gDark)"/>')
    out.append(f'<rect x="108" y="110" width="24" height="44" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<path d="M100,154 h40 l-4,16 h-32 z" fill="url(#gBlue)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<path d="M92,100 v-26 h56 v26 z" fill="url(#gBlue)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="148" y="78" width="30" height="16" fill="url(#gBlue)" stroke="{LINE}" stroke-width=".8"/>' + flange_v(178, 72, 8, 28))
    out.append(f'<g transform="rotate(-90 120 40)">{motor(84, 16, 54, 46)}</g>')
    out.append(f'<path d="M40,130 q20,-6 40,0 t40,0 t40,0 t40,0 t40,0" fill="none" stroke="#5aa9e6" stroke-width="2" opacity=".7"/>')
    return ''.join(out)


def art_booster():
    out = [shadow(120, 166, 108, 8), f'<rect x="16" y="148" width="208" height="10" fill="url(#gDark)"/>']
    out.append(f'<rect x="24" y="124" width="192" height="10" rx="5" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>')
    for i in range(3):
        x = 50 + i * 56
        out.append(f'<rect x="{x}" y="96" width="20" height="52" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
        out.append(f'<g transform="rotate(-90 {x+10} 68)">{motor(x-20, 50, 40, 32, color="url(#gSteel)")}</g>')
    out.append(box3d(198, 40, 22, 60, d=6, front='url(#gBody)'))
    out.append(f'<rect x="201" y="46" width="16" height="10" fill="url(#gScreen)"/><rect x="198" y="40" width="22" height="5" fill="{RED}"/>')
    out.append(f'<path d="M22,110 q0,-40 14,-40 q14,0 14,40 z" fill="{RED}" stroke="{LINE}" stroke-width=".8"/>')
    return ''.join(out)


def art_firepump():
    out = [shadow(120, 162, 108, 8), f'<rect x="14" y="146" width="212" height="10" fill="url(#gDark)"/>']
    out.append(volute(56, 104, 30, color='url(#gRed)'))
    out.append(flange_h(43, 60, 26, 8) + f'<rect x="47" y="68" width="18" height="10" fill="url(#gRed)"/>')
    out.append(f'<rect x="86" y="98" width="18" height="12" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(motor(116, 80, 70, 48, color='url(#gRed)'))
    out.append(f'<circle cx="48" cy="48" r="9" fill="#fff" stroke="{LINE}" stroke-width=".8"/><line x1="48" y1="48" x2="53" y2="43" stroke="{RED}" stroke-width="1.4"/><rect x="46" y="56" width="4" height="4" fill="{MID}"/>')
    out.append(box3d(196, 34, 26, 70, d=6, front='url(#gRed)', side='#a51d14', top='#f36a5e'))
    out.append(f'<rect x="200" y="42" width="18" height="10" fill="url(#gScreen)"/><circle cx="204" cy="62" r="2.4" fill="#8be08b"/><circle cx="212" cy="62" r="2.4" fill="#ffd24a"/>')
    return ''.join(out)


def art_motor_lv():
    return shadow(126, 152, 90, 8) + motor(56, 68, 118, 70) + feet(80, 138, 80)


def art_motor_large():
    out = [shadow(124, 160, 100, 8)]
    out.append(f'<rect x="40" y="56" width="164" height="92" rx="4" fill="url(#gBlue)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<rect x="60" y="30" width="124" height="30" rx="3" fill="#3a5a84" stroke="{LINE}" stroke-width=".9"/>')
    for i in range(10):
        out.append(f'<line x1="{68+i*12}" y1="34" x2="{68+i*12}" y2="56" stroke="#000" stroke-opacity=".25" stroke-width="2"/>')
    out.append(f'<rect x="22" y="96" width="20" height="10" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="132" y="70" width="36" height="24" rx="2" fill="#3a5a84" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="46" y="62" width="152" height="10" fill="#fff" fill-opacity=".14"/>')
    out.append(feet(56, 148, 132))
    return ''.join(out)


def art_motor_ie():
    out = [shadow(124, 152, 90, 8), motor(60, 66, 112, 68, color='url(#gSteel)'), feet(82, 134, 76)]
    out.append(f'<rect x="132" y="74" width="34" height="20" rx="3" fill="{RED}"/><text x="149" y="88" font-size="10" font-weight="700" fill="#fff" text-anchor="middle" font-family="Noto Sans, sans-serif">IE5+</text>')
    return ''.join(out)


def art_plc_compact():
    out = [shadow(120, 156, 90, 8), f'<rect x="24" y="44" width="192" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".6"/>']
    out.append(box3d(36, 56, 56, 92, d=10))
    out.append(f'<rect x="36" y="56" width="56" height="14" fill="{DARK}"/>')
    for r in range(4):
        out.append(f'<circle cx="{46}" cy="{84+r*9}" r="2.2" fill="{["#45c06a", "#45c06a", "#ffd24a", RED][r]}"/>')
    out.append(f'<rect x="56" y="80" width="28" height="18" rx="1.5" fill="#d5d9de" stroke="{MID}" stroke-width=".6"/>')
    out.append(f'<rect x="56" y="120" width="10" height="9" fill="{MID}"/><rect x="70" y="120" width="10" height="9" fill="{MID}"/>')
    for i in range(4):
        x = 104 + i * 26
        out.append(box3d(x, 60, 22, 88, d=8))
        out.append(f'<rect x="{x}" y="60" width="22" height="10" fill="{DARK}"/>')
        for r in range(6):
            out.append(f'<rect x="{x+5}" y="{78+r*10}" width="12" height="4" fill="#b8bdc4"/>')
    return ''.join(out)


def art_plc_modular():
    out = [shadow(120, 160, 104, 8), f'<rect x="12" y="34" width="216" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".6"/>']
    out.append(box3d(18, 46, 30, 106, d=10, front='url(#gDark)', side='#24272b', top='#55595f'))
    out.append(box3d(50, 46, 46, 106, d=10, front='url(#gDark)', side='#24272b', top='#55595f'))
    out.append(f'<rect x="56" y="56" width="34" height="24" rx="1.5" fill="url(#gScreen)"/><rect x="60" y="61" width="22" height="3" fill="#8fd0ff"/><rect x="60" y="67" width="16" height="3" fill="#8fd0ff"/>')
    for i in range(5):
        x = 98 + i * 24
        out.append(box3d(x, 46, 22, 106, d=8, front='url(#gDark)', side='#24272b', top='#55595f'))
        out.append(f'<rect x="{x+3}" y="54" width="16" height="4" fill="#45c06a"/>')
        out.append(f'<rect x="{x+3}" y="64" width="16" height="78" rx="1" fill="#3d4147"/>')
    return ''.join(out)


def art_io_slice():
    out = [shadow(120, 158, 100, 8), f'<rect x="14" y="40" width="212" height="7" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".6"/>']
    out.append(box3d(20, 50, 40, 100, d=10))
    out.append(f'<rect x="20" y="50" width="40" height="12" fill="{DARK}"/><rect x="27" y="80" width="26" height="14" rx="2" fill="{MID}"/><rect x="27" y="100" width="26" height="14" rx="2" fill="{MID}"/>')
    colors = ['#ffffff', '#ffffff', RED, '#ffffff', '#ffffff', '#ffffff', '#f2d54a', '#ffffff', '#ffffff']
    for i, c in enumerate(colors):
        x = 62 + i * 17
        out.append(box3d(x, 54, 15, 96, d=6))
        out.append(f'<rect x="{x}" y="54" width="15" height="7" fill="{c if c != "#ffffff" else "#c9cdd2"}"/>')
        for r in range(8):
            out.append(f'<circle cx="{x+7.5}" cy="{70+r*9}" r="1.7" fill="#7a8088"/>')
    return ''.join(out)


def art_software():
    out = [shadow(120, 160, 90, 7), f'<rect x="38" y="30" width="164" height="104" rx="6" fill="url(#gDark)" stroke="{LINE}"/>']
    out.append(f'<rect x="46" y="38" width="148" height="88" rx="2" fill="#f4f6f8"/>')
    out.append(f'<rect x="46" y="38" width="148" height="10" fill="#1d6f87"/>')
    out.append(f'<rect x="50" y="52" width="34" height="70" fill="#e3e7eb"/>')
    for i in range(6):
        out.append(f'<rect x="53" y="{56+i*10}" width="{22+(i%3)*3}" height="4" fill="#9aa4ad"/>')
    for r in range(3):
        y = 58 + r * 22
        out.append(f'<line x1="92" y1="{y+6}" x2="186" y2="{y+6}" stroke="#57606a" stroke-width="1"/>')
        out.append(f'<rect x="100" y="{y}" width="14" height="12" fill="#fff" stroke="#57606a"/><rect x="130" y="{y}" width="14" height="12" fill="#fff" stroke="#57606a"/>')
        out.append(f'<rect x="160" y="{y}" width="18" height="12" rx="6" fill="#fff" stroke="{RED}" stroke-width="1.2"/>')
    out.append(f'<path d="M100,134 h40 l8,16 h-56 z" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    return ''.join(out)


def art_gateway():
    out = [shadow(120, 154, 86, 8), f'<rect x="30" y="54" width="180" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".6"/>']
    out.append(box3d(56, 50, 124, 92, d=12))
    out.append(f'<rect x="56" y="50" width="124" height="14" fill="{DARK}"/><rect x="62" y="54" width="34" height="6" fill="{RED}"/>')
    for i in range(4):
        out.append(f'<circle cx="{72+i*14}" cy="80" r="2.4" fill="{["#45c06a", "#45c06a", "#ffd24a", "#5aa9e6"][i]}"/>')
    out.append(f'<rect x="68" y="96" width="22" height="16" rx="1.5" fill="{MID}"/><rect x="96" y="96" width="22" height="16" rx="1.5" fill="{MID}"/>')
    for i in range(6):
        out.append(f'<rect x="{126+i*8}" y="98" width="6" height="12" fill="#2a8a3a"/>')
    out.append(f'<rect x="150" y="22" width="5" height="30" rx="2" fill="url(#gDark)"/><rect x="164" y="28" width="5" height="24" rx="2" fill="url(#gDark)"/>')
    return ''.join(out)


def art_edge_io():
    out = [shadow(120, 156, 98, 8), f'<rect x="14" y="44" width="212" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".6"/>']
    out.append(box3d(22, 48, 66, 104, d=10))
    out.append(f'<rect x="22" y="48" width="66" height="12" fill="{DARK}"/><rect x="30" y="72" width="22" height="16" rx="1.5" fill="{MID}"/><rect x="56" y="72" width="22" height="16" rx="1.5" fill="{MID}"/>')
    out.append(f'<rect x="30" y="98" width="48" height="10" fill="#2a8a3a"/>')
    for i in range(3):
        x = 92 + i * 42
        out.append(box3d(x, 54, 38, 98, d=8))
        out.append(f'<rect x="{x}" y="54" width="38" height="9" fill="{[RED, "#5aa9e6", "#f2d54a"][i]}"/>')
        for r in range(8):
            out.append(f'<rect x="{x+6}" y="{70+r*9}" width="26" height="5" fill="#c3c7cd"/>')
    return ''.join(out)


def art_rtu():
    out = [shadow(120, 154, 86, 8), box3d(52, 40, 136, 106, d=12)]
    out.append(f'<rect x="52" y="40" width="136" height="16" fill="{DARK}"/><rect x="58" y="45" width="40" height="6" fill="{RED}"/>')
    for r in range(2):
        for i in range(10):
            out.append(f'<rect x="{60+i*12}" y="{68+r*58}" width="9" height="12" fill="#2a8a3a"/>')
    for i in range(6):
        out.append(f'<circle cx="{70+i*18}" cy="104" r="2.4" fill="{["#45c06a", "#ffd24a", "#45c06a", RED, "#5aa9e6", "#45c06a"][i]}"/>')
    out.append(f'<rect x="176" y="10" width="6" height="34" rx="3" fill="url(#gDark)"/>')
    return ''.join(out)


def art_gauge():
    out = [shadow(120, 168, 50, 6), f'<rect x="110" y="130" width="20" height="18" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>']
    out.append(f'<path d="M106,148 h28 l-3,10 h-22 z" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<circle cx="120" cy="78" r="60" fill="url(#gSteelH)" stroke="{LINE}" stroke-width="1"/>')
    out.append(f'<circle cx="120" cy="78" r="52" fill="#fff" stroke="#9aa0a8" stroke-width="1.2"/>')
    for i in range(0, 41):
        a = math.radians(225 - i * 6.75)
        r1, r2 = (44, 50) if i % 5 == 0 else (47, 50)
        out.append(f'<line x1="{120+r1*math.cos(a):.1f}" y1="{78-r1*math.sin(a):.1f}" x2="{120+r2*math.cos(a):.1f}" y2="{78-r2*math.sin(a):.1f}" stroke="{LINE}" stroke-width="{1.4 if i % 5 == 0 else .7}"/>')
    a0, a1 = math.radians(225 - 32 * 6.75), math.radians(225 - 40 * 6.75)
    out.append(f'<path d="M{120+48*math.cos(a0):.1f},{78-48*math.sin(a0):.1f} A48,48 0 0,1 {120+48*math.cos(a1):.1f},{78-48*math.sin(a1):.1f}" fill="none" stroke="{RED}" stroke-width="3"/>')
    a = math.radians(225 - 22 * 6.75)
    out.append(f'<line x1="120" y1="78" x2="{120+40*math.cos(a):.1f}" y2="{78-40*math.sin(a):.1f}" stroke="{RED}" stroke-width="2.4"/><circle cx="120" cy="78" r="4.5" fill="{DARK}"/>')
    out.append(f'<text x="120" y="108" font-size="9" fill="{MID}" text-anchor="middle" font-family="Noto Sans, sans-serif">bar</text>')
    return ''.join(out)


def art_transmitter():
    out = [shadow(120, 166, 40, 6)]
    out.append(f'<rect x="104" y="138" width="32" height="10" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<path d="M108,148 h24 v14 h-24 z" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    for i in range(4):
        out.append(f'<line x1="108" y1="{151+i*3}" x2="132" y2="{151+i*3}" stroke="#7c828a" stroke-width=".8"/>')
    out.append(f'<rect x="100" y="54" width="40" height="84" rx="6" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<rect x="100" y="96" width="40" height="8" fill="{RED}"/>')
    out.append(f'<rect x="108" y="28" width="24" height="26" rx="3" fill="url(#gDark)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="114" y="16" width="12" height="12" rx="2" fill="{MID}"/>')
    return ''.join(out)


def art_rtd():
    out = [shadow(120, 170, 30, 5)]
    out.append(f'<rect x="114" y="92" width="12" height="76" rx="5" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<path d="M106,84 h28 v10 h-28 z" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="108" y="72" width="24" height="12" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<path d="M84,34 q36,-20 72,0 v34 q-36,10 -72,0 z" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<ellipse cx="120" cy="34" rx="36" ry="9" fill="#eef0f2" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="150" y="44" width="18" height="12" rx="2" fill="{MID}"/>')
    out.append(f'<rect x="114" y="150" width="12" height="18" rx="5" fill="{RED}" opacity=".85"/>')
    return ''.join(out)


def art_gearmotor():
    out = [shadow(122, 160, 104, 8)]
    out.append(f'<path d="M30,60 h70 l8,10 v66 l-8,10 h-70 z" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<rect x="40" y="146" width="56" height="10" fill="url(#gDark)"/>')
    out.append(f'<circle cx="62" cy="102" r="20" fill="none" stroke="#8a9098" stroke-width="2"/><circle cx="62" cy="102" r="8" fill="{DARK}"/>')
    out.append(f'<rect x="14" y="98" width="18" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(motor(114, 76, 90, 54, color='url(#gSteel)', flange=True))
    out.append(f'<rect x="150" y="82" width="26" height="6" fill="{RED}"/>')
    return ''.join(out)


def art_gearunit():
    out = [shadow(120, 164, 106, 8), f'<rect x="16" y="150" width="208" height="8" fill="url(#gDark)"/>']
    out.append(box3d(40, 52, 130, 98, d=18, front='url(#gSteel)', side='#a9aeb6', top='#e6e8eb'))
    for i in range(6):
        out.append(f'<line x1="{52+i*20}" y1="58" x2="{52+i*20}" y2="146" stroke="#000" stroke-opacity=".12" stroke-width="3"/>')
    out.append(f'<circle cx="80" cy="100" r="26" fill="none" stroke="#7c828a" stroke-width="3"/><circle cx="80" cy="100" r="10" fill="url(#gSteel)" stroke="{LINE}"/>')
    out.append(f'<rect x="12" y="94" width="30" height="12" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="170" y="86" width="22" height="10" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="192" y="74" width="34" height="34" rx="4" fill="{RED}" stroke="{LINE}" stroke-width=".8"/>')
    return ''.join(out)


def art_inverter():
    out = [shadow(120, 160, 96, 8)]
    out.append(drive_unit(24, 40, 62, 114))
    out.append(motor(120, 92, 70, 50, color='url(#gSteel)'))
    out.append(box3d(136, 58, 46, 32, d=8, front='url(#gBody)'))
    out.append(f'<rect x="136" y="58" width="46" height="7" fill="{RED}"/><circle cx="148" cy="76" r="3" fill="#45c06a"/><rect x="156" y="72" width="20" height="8" fill="{MID}"/>')
    return ''.join(out)


def art_temp_controller():
    out = [shadow(120, 158, 98, 8), f'<rect x="14" y="44" width="212" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".6"/>']
    for i in range(4):
        x = 22 + i * 50
        out.append(box3d(x, 50, 44, 102, d=8, front='url(#gBody)'))
        out.append(f'<rect x="{x+5}" y="58" width="34" height="20" rx="1.5" fill="url(#gScreen)"/>')
        out.append(f'<text x="{x+22}" y="73" font-size="11" fill="#ff5a4a" text-anchor="middle" font-family="DejaVu Sans Mono, monospace">{[185, 210, 172, 240][i]}</text>')
        out.append(f'<circle cx="{x+12}" cy="88" r="2.2" fill="#45c06a"/><circle cx="{x+22}" cy="88" r="2.2" fill="{RED}"/><circle cx="{x+32}" cy="88" r="2.2" fill="#ffd24a"/>')
        for r in range(4):
            out.append(f'<rect x="{x+8}" y="{100+r*11}" width="28" height="6" fill="#c3c7cd"/>')
    return ''.join(out)


def art_prox_sensor():
    out = [shadow(120, 152, 92, 7)]
    out.append(f'<rect x="58" y="80" width="118" height="30" rx="3" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>')
    for i in range(22):
        out.append(f'<line x1="{62+i*5}" y1="81" x2="{62+i*5}" y2="109" stroke="#7c828a" stroke-width=".8"/>')
    out.append(f'<rect x="80" y="76" width="10" height="38" rx="2" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="146" y="76" width="10" height="38" rx="2" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="40" y="82" width="20" height="26" rx="4" fill="{RED}" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="176" y="86" width="16" height="18" rx="2" fill="url(#gDark)"/><path d="M192,95 C214,95 210,140 228,140" fill="none" stroke="{DARK}" stroke-width="5"/>')
    for i in range(3):
        out.append(f'<path d="M{34-i*8},{80-i*4} q-8,15 0,30" fill="none" stroke="#5aa9e6" stroke-width="1.6" opacity="{.9-i*.25}"/>')
    return ''.join(out)


def art_photo_sensor():
    out = [shadow(120, 152, 70, 7), box3d(84, 54, 40, 86, d=12, front='url(#gDark)', side='#24272b', top='#55595f')]
    out.append(f'<circle cx="104" cy="76" r="7" fill="#c4302b" stroke="#fff" stroke-width="1"/><circle cx="104" cy="96" r="7" fill="#20252b" stroke="#888" stroke-width="1"/>')
    out.append(f'<circle cx="96" cy="120" r="2.4" fill="#ffd24a"/><circle cx="106" cy="120" r="2.4" fill="#45c06a"/>')
    out.append(f'<path d="M104,76 L28,64 L28,88 z" fill="{RED}" opacity=".18"/><line x1="104" y1="76" x2="28" y2="76" stroke="{RED}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    out.append(f'<rect x="16" y="64" width="14" height="24" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<path d="M110,140 C110,160 160,150 190,160" fill="none" stroke="{DARK}" stroke-width="5"/>')
    return ''.join(out)


def art_radar():
    out = [shadow(120, 170, 60, 6)]
    out.append(f'<path d="M60,150 h120" stroke="{MID}" stroke-width="2"/>')
    out.append(f'<path d="M96,100 l-20,50 h88 l-20,-50 z" fill="{RED}" opacity=".14"/>')
    for i in range(3):
        out.append(f'<path d="M{100-i*8},{112+i*14} q20,8 40,0" fill="none" stroke="{RED}" stroke-width="1.4" opacity="{.8-i*.2}"/>')
    out.append(f'<rect x="96" y="84" width="48" height="10" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<path d="M104,94 h32 l-4,10 h-24 z" fill="#2f3237"/>')
    out.append(f'<rect x="108" y="60" width="24" height="24" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<ellipse cx="120" cy="40" rx="34" ry="24" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<ellipse cx="120" cy="34" rx="26" ry="12" fill="#f4f5f7" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="150" y="38" width="14" height="10" rx="2" fill="{MID}"/>')
    return ''.join(out)


def art_gwr_probe():
    out = [f'<rect x="70" y="82" width="100" height="88" rx="4" fill="#e9eef3" stroke="{MID}" stroke-width="1"/>']
    out.append(f'<rect x="71" y="128" width="98" height="41" fill="#5aa9e6" opacity=".35"/><rect x="71" y="112" width="98" height="16" fill="#d9a84a" opacity=".35"/>')
    out.append(f'<rect x="118" y="70" width="4" height="96" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".5"/>')
    out.append(f'<rect x="104" y="62" width="32" height="8" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="108" y="42" width="24" height="20" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<ellipse cx="120" cy="30" rx="30" ry="18" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<path d="M126,74 l6,6 l-6,6 l6,6 l-6,6 l6,6" fill="none" stroke="{RED}" stroke-width="1.4"/>')
    return ''.join(out)


def art_fork_switch():
    out = [shadow(120, 170, 40, 5)]
    out.append(f'<rect x="114" y="102" width="12" height="40" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<path d="M112,142 h6 v26 h-6 z M122,142 h6 v26 h-6 z" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<path d="M106,96 h28 v8 h-28 z" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".7"/>')
    out.append(f'<rect x="108" y="70" width="24" height="26" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    out.append(f'<rect x="96" y="36" width="48" height="34" rx="6" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<circle cx="110" cy="52" r="3" fill="#45c06a"/><rect x="118" y="48" width="18" height="8" rx="2" fill="{RED}"/>')
    for i in range(2):
        out.append(f'<path d="M{104-i*6},{150-i*4} q-6,10 0,20" fill="none" stroke="#5aa9e6" stroke-width="1.4" opacity="{.8-i*.3}"/>')
        out.append(f'<path d="M{136+i*6},{150-i*4} q6,10 0,20" fill="none" stroke="#5aa9e6" stroke-width="1.4" opacity="{.8-i*.3}"/>')
    return ''.join(out)


def cable(sheath, sheath_hi, cores, screen=None, foil=False, width=30):
    """Stylised cable: a curved sheath ending in a stripped section with fanned cores."""
    path = 'M8,146 C70,146 96,92 150,92'
    out = [shadow(96, 164, 92, 6)]
    out.append(f'<path d="{path}" fill="none" stroke="{LINE}" stroke-width="{width + 2}" stroke-linecap="butt"/>')
    out.append(f'<path d="{path}" fill="none" stroke="{sheath}" stroke-width="{width}" stroke-linecap="butt"/>')
    out.append(f'<path d="M8,{146 - width * .28:.1f} C70,{146 - width * .28:.1f} 96,{92 - width * .28:.1f} 150,{92 - width * .28:.1f}" fill="none" stroke="{sheath_hi}" stroke-width="{width * .22:.1f}" stroke-linecap="butt" opacity=".7"/>')
    out.append(f'<ellipse cx="150" cy="92" rx="4" ry="{width / 2:.1f}" fill="{sheath}" stroke="{LINE}" stroke-width=".8"/>')
    x0 = 150
    if screen:
        h = width - 6
        out.append(f'<rect x="{x0}" y="{92 - h / 2:.1f}" width="16" height="{h:.1f}" fill="{screen}" stroke="{LINE}" stroke-width=".6"/>')
        for i in range(5):
            out.append(f'<path d="M{x0 + i * 4},{92 - h / 2:.1f} l4,{h:.1f} M{x0 + 4 + i * 4},{92 - h / 2:.1f} l-4,{h:.1f}" stroke="#8a6a3a" stroke-width=".5" opacity=".7"/>')
        x0 += 16
    if foil:
        out.append(f'<rect x="{x0}" y="{92 - (width - 10) / 2:.1f}" width="8" height="{width - 10:.1f}" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".5"/>')
        x0 += 8
    n = len(cores)
    for i, color in enumerate(cores):
        dy = (i - (n - 1) / 2) * (min(9, 44 / max(n - 1, 1)))
        y0 = 92 + dy * .35
        y1 = 92 + dy * 1.9
        end = 216 - abs(dy) * .6
        d = f'M{x0},{y0:.1f} C{x0 + 20},{y0:.1f} {x0 + 18},{y1:.1f} {end - 14:.1f},{y1:.1f}'
        out.append(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="7.4" stroke-linecap="butt"/>')
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="butt"/>')
        out.append(f'<rect x="{end - 14:.1f}" y="{y1 - 1.8:.1f}" width="14" height="3.6" rx="1.2" fill="#d08a4a" stroke="#8a5528" stroke-width=".4"/>')
    return ''.join(out)


def art_cable_control():
    return cable('#8f959c', '#c4c8cd', ['#1f2226', '#1f2226', '#1f2226', '#1f2226', '#6abf4b'])


def art_cable_chain():
    return cable('#7d8d99', '#b5c2cb', ['#1f2226', '#1f2226', '#1f2226', '#1f2226', '#1f2226', '#6abf4b'], foil=True)


def art_cable_vfd():
    return cable('#d9dce1', '#ffffff', ['#6b4a2b', '#1f2226', '#9aa0a8', '#6abf4b'], screen='#c9a06a', foil=True, width=34)


def art_cable_profibus():
    return cable('#8e3f8f', '#c57ec6', ['#d8281c', '#2f9e44'], screen='#c9a06a', foil=True, width=24)


def art_cable_ethernet():
    return cable('#2f9e5b', '#7fd3a0', ['#f2f2f2', '#f0d43a', '#f08a1c', '#2f6db5'], screen='#c9a06a', foil=True, width=26)


def art_cable_gland():
    out = [shadow(120, 162, 46, 6)]
    out.append(f'<rect x="90" y="112" width="60" height="40" fill="url(#gSteelH)" stroke="{LINE}" stroke-width=".8"/>')
    for i in range(8):
        out.append(f'<line x1="90" y1="{116 + i * 4.6:.1f}" x2="150" y2="{114 + i * 4.6:.1f}" stroke="#8a9098" stroke-width=".8"/>')
    out.append(f'<path d="M74,98 h92 l8,7 -8,7 h-92 l-8,-7 z" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<path d="M86,98 C86,64 154,64 154,98 z" fill="url(#gSteel)" stroke="{LINE}" stroke-width=".9"/>')
    out.append(f'<rect x="106" y="28" width="28" height="46" fill="{DARK}" stroke="{LINE}" stroke-width=".8"/><ellipse cx="120" cy="70" rx="17" ry="5" fill="#1f2226"/>')
    out.append(f'<rect x="110" y="28" width="5" height="44" fill="#ffffff" opacity=".15"/>')
    return ''.join(out)


ARTS = {name[4:]: fn for name, fn in globals().items() if name.startswith('art_')}


def illustration(kind):
    return f'<svg viewBox="0 0 240 180" xmlns="http://www.w3.org/2000/svg" role="img">{DEFS}{ARTS[kind]()}</svg>'


# ------------------------------------------------------------------ charts

def _fmt(v):
    if v >= 1000:
        return f'{v:,.0f}'.replace(',', '.')
    return f'{v:g}'.replace('.', ',')


def _fmt_en(v):
    return f'{v:,.0f}' if v >= 1000 else f'{v:g}'


def chart_range(spec, lang, w=520, h=None):
    rows = spec['rows']
    rh = 26
    h = h or 40 + rh * len(rows) + 26
    left, right = int(24 + 6.4 * max(len(r[0]) for r in rows)), w - 20
    lo, hi = math.log10(spec['min']), math.log10(spec['max'])
    sx = lambda v: left + (math.log10(v) - lo) / (hi - lo) * (right - left)
    fmt = _fmt if lang == 'id' else _fmt_en
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    decade = math.floor(lo)
    while decade <= hi:
        v = 10 ** decade
        if spec['min'] <= v <= spec['max']:
            x = sx(v)
            out.append(f'<line x1="{x:.1f}" y1="20" x2="{x:.1f}" y2="{h-24}" stroke="#d6d9dd" stroke-width="1"/>')
            out.append(f'<text x="{x:.1f}" y="{h-8}" font-size="10" fill="#6b7078" text-anchor="middle">{fmt(v)}</text>')
        decade += 1
    for i, (label, a, b) in enumerate(rows):
        y = 26 + i * rh
        out.append(f'<text x="{left-10}" y="{y+12}" font-size="11.5" font-weight="600" fill="#2f3237" text-anchor="end">{label}</text>')
        out.append(f'<rect x="{left}" y="{y+3}" width="{right-left}" height="14" rx="7" fill="#f0f1f3"/>')
        x1, x2 = sx(a), sx(b)
        out.append(f'<rect x="{x1:.1f}" y="{y+3}" width="{max(6, x2-x1):.1f}" height="14" rx="7" fill="url(#cRed)"/>')
        label_txt = f'{fmt(a)}–{fmt(b)} {spec["unit"]}'
        if x2 > right - 90:  # long bar: label inside, right-aligned in white
            out.append(f'<text x="{x2-8:.1f}" y="{y+13.5}" font-size="9.5" font-weight="700" fill="#fff" text-anchor="end">{label_txt}</text>')
        else:
            out.append(f'<text x="{x2+6:.1f}" y="{y+13.5}" font-size="9.5" fill="#4a4e55">{label_txt}</text>')
    out.insert(1, '<defs><linearGradient id="cRed" x1="0" x2="1"><stop offset="0" stop-color="#f4796e"/><stop offset="1" stop-color="#d8281c"/></linearGradient></defs>')
    out.append('</svg>')
    return ''.join(out)


def chart_bars(spec, lang, w=520):
    rows = spec['rows']
    rh = 30
    h = 30 + rh * len(rows) + 10
    left, right = 150, w - 70
    mx = max(v for _, v in rows)
    fmt = _fmt if lang == 'id' else _fmt_en
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart"><defs><linearGradient id="cBar" x1="0" x2="1"><stop offset="0" stop-color="#5b6068"/><stop offset="1" stop-color="#2f3237"/></linearGradient></defs>']
    for i, (label, v) in enumerate(rows):
        label = label[lang] if isinstance(label, dict) else label
        y = 20 + i * rh
        bw = (right - left) * v / mx
        out.append(f'<text x="{left-10}" y="{y+14}" font-size="11.5" font-weight="600" fill="#2f3237" text-anchor="end">{label}</text>')
        out.append(f'<rect x="{left}" y="{y+2}" width="{bw:.1f}" height="18" rx="3" fill="{RED if v == mx else "url(#cBar)"}"/>')
        out.append(f'<text x="{left+bw+8:.1f}" y="{y+15}" font-size="11" font-weight="700" fill="#2f3237">{fmt(v)} {spec["unit"]}</text>')
    out.append('</svg>')
    return ''.join(out)


def chart_envelope(spec, lang, w=520, h=250):
    rows = sorted(spec['rows'], key=lambda r: -r[1] * r[2])
    left, bottom, right, top = 56, h - 34, w - 16, 14
    qx = (math.log10(10), math.log10(10000))
    hy = (math.log10(5), math.log10(400))
    sx = lambda q: left + (math.log10(q) - qx[0]) / (qx[1] - qx[0]) * (right - left)
    sy = lambda v: bottom - (math.log10(v) - hy[0]) / (hy[1] - hy[0]) * (bottom - top)
    fmt = _fmt if lang == 'id' else _fmt_en
    palette = ['#2f3237', '#5b6068', '#8a9098', '#d8281c', '#f4796e']
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    for q in (10, 100, 1000, 10000):
        out.append(f'<line x1="{sx(q):.1f}" y1="{top}" x2="{sx(q):.1f}" y2="{bottom}" stroke="#e1e3e6"/><text x="{sx(q):.1f}" y="{bottom+14}" font-size="10" fill="#6b7078" text-anchor="middle">{fmt(q)}</text>')
    for v in (10, 100):
        out.append(f'<line x1="{left}" y1="{sy(v):.1f}" x2="{right}" y2="{sy(v):.1f}" stroke="#e1e3e6"/><text x="{left-6}" y="{sy(v)+3:.1f}" font-size="10" fill="#6b7078" text-anchor="end">{v}</text>')
    out.append(f'<text x="{(left+right)/2}" y="{h-4}" font-size="10" fill="#4a4e55" text-anchor="middle">Q (m³/h)</text>')
    out.append(f'<text x="14" y="{(top+bottom)/2}" font-size="10" fill="#4a4e55" text-anchor="middle" transform="rotate(-90 14 {(top+bottom)/2})">H (m)</text>')
    for i, row in enumerate(rows):
        label, q, hh = row[:3]
        pos = row[3] if len(row) > 3 else 'tl'
        c = palette[i % len(palette)]
        x2, y2 = sx(q), sy(hh)
        out.append(f'<rect x="{left}" y="{y2:.1f}" width="{x2-left:.1f}" height="{bottom-y2:.1f}" fill="{c}" fill-opacity=".06" stroke="{c}" stroke-width="1.6"/>')
        out.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="3.5" fill="{c}"/>')
        dx = -6 if pos[1] == 'l' else 6
        dy = -6 if pos[0] == 't' else 14
        anchor = 'end' if pos[1] == 'l' else 'start'
        txt = label
        out.append(f'<text x="{x2+dx:.1f}" y="{y2+dy:.1f}" font-size="9.5" font-weight="700" fill="{c}" text-anchor="{anchor}">{txt}</text>')
    out.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#6b7078"/><line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#6b7078"/>')
    out.append('</svg>')
    return ''.join(out)


def _node(x, y, w, h, text, fill='#ffffff', color='#2f3237', stroke='#c9cdd2', bold=True, size=11):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
            f'<text x="{x+w/2}" y="{y+h/2+4}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="middle">{text}</text>')


def _arrow(x1, y1, x2, y2, color='#8a9098'):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.8" marker-end="url(#arr)"/>'


ARROW_DEF = '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#8a9098"/></marker></defs>'


def chart_flow(spec, lang, w=520, h=120):
    steps = spec['steps']
    n = len(steps)
    gap = 18
    bw = (w - gap * (n - 1) - 4) / n
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">{ARROW_DEF}']
    for i, (code, label) in enumerate(steps):
        x = 2 + i * (bw + gap)
        accent = i in (0, n - 1)
        out.append(f'<rect x="{x:.1f}" y="18" width="{bw:.1f}" height="70" rx="8" fill="{"#2f3237" if accent else "#ffffff"}" stroke="{"#2f3237" if accent else "#c9cdd2"}" stroke-width="1.2"/>')
        out.append(f'<rect x="{x:.1f}" y="18" width="{bw:.1f}" height="6" rx="3" fill="{RED}"/>')
        out.append(f'<text x="{x+bw/2:.1f}" y="52" font-size="12" font-weight="700" fill="{"#fff" if accent else "#2f3237"}" text-anchor="middle">{code}</text>')
        out.append(f'<text x="{x+bw/2:.1f}" y="70" font-size="9.5" fill="{"#d5d8dc" if accent else "#5b6068"}" text-anchor="middle">{label[lang]}</text>')
        if i < n - 1:
            out.append(_arrow(x + bw + 2, 53, x + bw + gap - 2, 53))
    out.append('</svg>')
    return ''.join(out)


def chart_arch(spec, lang, w=520, h=240):
    t = lambda v: v[lang] if isinstance(v, dict) else v
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">{ARROW_DEF}']
    out.append(_node(w / 2 - 90, 6, 180, 34, spec['top'], fill='#2f3237', color='#fff', stroke='#2f3237'))
    mids = spec['mid']
    mw = 150
    for i, m in enumerate(mids):
        x = w / 2 - (len(mids) * mw + (len(mids) - 1) * 40) / 2 + i * (mw + 40)
        out.append(_arrow(w / 2, 42, x + mw / 2, 70))
        out.append(_node(x, 72, mw, 40, m, fill='#ffffff', stroke=RED))
        out.append(f'<line x1="{x+mw/2}" y1="112" x2="{x+mw/2}" y2="140" stroke="#2f3237" stroke-width="2"/>')
    out.append(f'<rect x="20" y="140" width="{w-40}" height="18" rx="9" fill="{RED}"/><text x="{w/2}" y="153" font-size="10.5" font-weight="700" fill="#fff" text-anchor="middle">{spec["bus"]}</text>')
    bots = spec['bottom']
    bw = (w - 40 - (len(bots) - 1) * 14) / len(bots)
    for i, b in enumerate(bots):
        x = 20 + i * (bw + 14)
        out.append(f'<line x1="{x+bw/2}" y1="158" x2="{x+bw/2}" y2="186" stroke="#2f3237" stroke-width="2"/>')
        out.append(_node(x, 186, bw, 36, t(b), size=10.5))
    out.append('</svg>')
    return ''.join(out)


def chart_iot(spec, lang, w=520, h=200):
    t = lambda v: v[lang] if isinstance(v, dict) else v
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">{ARROW_DEF}']
    cols = [(10, spec['left'], '#ffffff', '#2f3237'), (190, spec['center'], '#2f3237', '#ffffff'), (370, spec['right'], '#ffffff', '#2f3237')]
    heads = {'id': ['Lapangan', 'BLIIoT', 'Platform'], 'en': ['Field', 'BLIIoT', 'Platform']}[lang]
    for ci, (x, items, fill, color) in enumerate(cols):
        out.append(f'<text x="{x+70}" y="14" font-size="10" font-weight="700" fill="{RED}" text-anchor="middle" letter-spacing="1">{heads[ci].upper()}</text>')
        for i, it in enumerate(items):
            y = 26 + i * 56
            out.append(_node(x, y, 140, 40, t(it), fill=fill, color=color, stroke='#2f3237' if fill != '#ffffff' else '#c9cdd2', size=10.5))
    for i in range(3):
        for j in range(3):
            if i == j:
                out.append(_arrow(152, 46 + i * 56, 188, 46 + j * 56))
                out.append(_arrow(332, 46 + i * 56, 368, 46 + j * 56))
    out.append(f'<text x="350" y="{h-6}" font-size="9.5" fill="#5b6068" text-anchor="middle">MQTT · Modbus TCP</text>')
    out.append(f'<text x="170" y="{h-6}" font-size="9.5" fill="#5b6068" text-anchor="middle">Modbus RTU/TCP · PLC</text>')
    out.append('</svg>')
    return ''.join(out)


def chart_window(spec, lang, w=520, h=230):
    (x0, x1, xu), (y0, y1, yu) = spec['x'], spec['y']
    left, right, top, bottom = 60, w - 20, 14, h - 34
    ax0, ax1, ay0, ay1 = -250, 500, -20, 200
    sx = lambda v: left + (v - ax0) / (ax1 - ax0) * (right - left)
    sy = lambda v: bottom - (v - ay0) / (ay1 - ay0) * (bottom - top)
    out = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    for v in (-200, 0, 200, 400):
        out.append(f'<line x1="{sx(v):.1f}" y1="{top}" x2="{sx(v):.1f}" y2="{bottom}" stroke="#e1e3e6"/><text x="{sx(v):.1f}" y="{bottom+14}" font-size="10" fill="#6b7078" text-anchor="middle">{v}</text>')
    for v in (0, 50, 100, 150):
        out.append(f'<line x1="{left}" y1="{sy(v):.1f}" x2="{right}" y2="{sy(v):.1f}" stroke="#e1e3e6"/><text x="{left-6}" y="{sy(v)+3:.1f}" font-size="10" fill="#6b7078" text-anchor="end">{v}</text>')
    out.append(f'<rect x="{sx(x0):.1f}" y="{sy(y1):.1f}" width="{sx(x1)-sx(x0):.1f}" height="{sy(y0)-sy(y1):.1f}" fill="{RED}" fill-opacity=".14" stroke="{RED}" stroke-width="2" rx="4"/>')
    lab = {'id': 'Area operasi', 'en': 'Operating window'}[lang]
    out.append(f'<text x="{(sx(x0)+sx(x1))/2:.1f}" y="{(sy(y0)+sy(y1))/2:.1f}" font-size="13" font-weight="700" fill="#c8241a" text-anchor="middle">{lab}</text>')
    out.append(f'<text x="{(sx(x0)+sx(x1))/2:.1f}" y="{(sy(y0)+sy(y1))/2+16:.1f}" font-size="10.5" fill="#4a4e55" text-anchor="middle">{x0}…{x1} {xu} · {y0}…{y1} {yu}</text>')
    out.append(f'<text x="{(left+right)/2}" y="{h-4}" font-size="10" fill="#4a4e55" text-anchor="middle">{xu}</text>')
    out.append(f'<text x="16" y="{(top+bottom)/2}" font-size="10" fill="#4a4e55" text-anchor="middle" transform="rotate(-90 16 {(top+bottom)/2})">{yu}</text>')
    out.append('</svg>')
    return ''.join(out)


CHARTS = {'range': chart_range, 'bars': chart_bars, 'envelope': chart_envelope, 'flow': chart_flow, 'arch': chart_arch, 'iot': chart_iot, 'window': chart_window}


def chart(spec, lang):
    return CHARTS[spec['type']](spec, lang)
