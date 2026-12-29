# Builds the wiring diagrams as plain SVG (white background, readable on GitHub light/dark).
import html
C = dict(v24='#7b3fb5', v5='#d62728', v33='#ff7f0e', gnd='#222222', clk='#1f77b4',
         data='#2ca02c', ctl='#8c564b', spk='#e377c2', usb='#17becf', mains='#b8860b', dsi='#555555')
class S:
    def __init__(s, w, h, title):
        s.w, s.h = w, h
        s.o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, Helvetica, sans-serif">',
               f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
               f'<text x="20" y="34" font-size="22" font-weight="bold" fill="#111">{html.escape(title)}</text>']
    def box(s, x, y, w, h, title, sub=None, fill='#f4f4f4'):
        s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#333" stroke-width="1.5"/>')
        s.o.append(f'<text x="{x+w/2}" y="{y+22}" font-size="15" font-weight="bold" text-anchor="middle" fill="#111">{html.escape(title)}</text>')
        if sub:
            for i, line in enumerate(sub.split('\n')):
                s.o.append(f'<text x="{x+w/2}" y="{y+40+i*15}" font-size="12" text-anchor="middle" fill="#444">{html.escape(line)}</text>')
    def pin(s, x, y, label, side='l', bold=False):
        # side: 'l' = pin on left edge (label inside to the right), 'r' = right edge
        s.o.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#333"/>')
        if side == 'l':
            s.o.append(f'<text x="{x+8}" y="{y+4}" font-size="12.5" fill="#111"{" font-weight=\"bold\"" if bold else ""}>{html.escape(label)}</text>')
        else:
            s.o.append(f'<text x="{x-8}" y="{y+4}" font-size="12.5" text-anchor="end" fill="#111"{" font-weight=\"bold\"" if bold else ""}>{html.escape(label)}</text>')
    def wire(s, pts, color, label=None, lx=None, ly=None, dash=False, width=2.5):
        d = ' '.join(f'{x},{y}' for x, y in pts)
        s.o.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{" stroke-dasharray=\"7 5\"" if dash else ""}/>')
        if label:
            if lx is None:
                (x0, y0), (x1, y1) = pts[0], pts[1]
                lx, ly = (x0+x1)/2, y0 - 6
            s.o.append(f'<text x="{lx}" y="{ly}" font-size="11.5" text-anchor="middle" fill="{color}" font-weight="bold">{html.escape(label)}</text>')
    def dot(s, x, y, color):
        s.o.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{color}"/>')
    def text(s, x, y, t, size=12.5, color='#333', anchor='start', bold=False):
        s.o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{" font-weight=\"bold\"" if bold else ""}>{html.escape(t)}</text>')
    def legend(s, x, y, items):
        for i, (c, t) in enumerate(items):
            yy = y + i*20
            s.o.append(f'<line x1="{x}" y1="{yy}" x2="{x+30}" y2="{yy}" stroke="{C[c]}" stroke-width="3"/>')
            s.text(x+38, yy+4, t, 12)
    def save(s, p):
        s.o.append('</svg>'); open(p, 'w').write('\n'.join(s.o))

# ---------------------------------------------------------------- ROOM
s = S(1280, 760, 'Room station wiring (x7)')
s.box(20, 70, 210, 230, 'In-wall cable', 'old MC602 home run,\n4 wires to the master')
for y, t in ((150, '+22V (pair A)'), (180, '0V (pair A)'), (240, 'spare (pair B)'), (265, 'spare (pair B)')):
    s.pin(230, y, t, 'r')
s.text(30, 322, 'Insulate and fold back the spare pair', 11.5, '#666')
s.text(30, 337, '(or parallel it with pair A for less voltage drop)', 11.5, '#666')
# Amp4 Pro
s.box(400, 70, 300, 330, 'HiFiBerry Amp4 Pro', 'HAT stacked on the Pi 5', fill='#eef2fb')
s.pin(400, 150, 'DC in +', 'l'); s.pin(400, 180, 'DC in -', 'l')
s.wire([(230, 150), (400, 150)], C['v24'], '+22V', 315, 142, width=3.5)
s.wire([(230, 180), (400, 180)], C['gnd'], '0V', 315, 196, width=3.5)
s.text(412, 230, 'Runs off 12-24V and powers the Pi 5', 11.5, '#444')
s.text(412, 246, 'through the header (no separate Pi supply)', 11.5, '#444')
s.text(412, 262, 'Uses GPIO 2, 3, 18-21', 11.5, '#444')
s.pin(700, 140, 'L+', 'r'); s.pin(700, 170, 'L-', 'r')
s.pin(700, 210, 'R+ / R-', 'r')
s.text(690, 228, 'unused', 11, '#888', 'end')
s.pin(700, 320, '5V out (up to 5A)', 'r'); s.pin(700, 350, 'GND', 'r')
s.box(860, 100, 200, 100, 'Speaker', 'PUI AS09008PO-11-R\n8 ohm, 5W (8W max)')
s.wire([(700, 140), (860, 140)], C['spk']); s.wire([(700, 170), (860, 170)], C['spk'])
s.text(780, 132, '+', 13, C['spk'], 'middle', True); s.text(780, 162, '-', 13, C['spk'], 'middle', True)
# Pi
s.box(400, 450, 300, 250, 'Raspberry Pi 5', 'under the Amp4 Pro', fill='#eef6ee')
s.wire([(550, 400), (550, 450)], C['dsi'], width=8)
s.text(560, 430, '40-pin header (stacked)', 11.5, '#444')
s.pin(700, 520, 'DISP 1 port', 'r')
s.pin(700, 640, 'USB-A port', 'r')
# display
s.box(860, 250, 260, 330, 'Touch Display 2, 7" or 5"', 'landscape, Pi on its back')
s.pin(860, 320, 'power lead red (5V)', 'l'); s.pin(860, 350, 'power lead black (GND)', 'l')
s.pin(860, 520, 'DSI connector', 'l')
s.wire([(700, 320), (860, 320)], C['v5']); s.wire([(700, 350), (860, 350)], C['gnd'])
s.wire([(700, 520), (860, 520)], C['dsi'], 'DSI ribbon', 780, 512, width=6)
# mic
s.box(860, 600, 260, 130, 'USB mini mic dongle', 'on a short USB-A extension,\nface to the bezel mic port')
s.pin(860, 690, 'USB-A plug', 'l')
s.wire([(700, 640), (780, 640), (780, 690), (860, 690)], C['usb'], 'USB-A extension', 780, 632, width=3.5)
s.legend(30, 385, [('v24', '22V DC'), ('v5', '5V'), ('gnd', 'ground / 0V'), ('spk', 'speaker'),
                   ('usb', 'USB'), ('dsi', 'ribbon / header')])
for i, t in enumerate(['Display power: the Amp4 Pro covers GPIO pins 4',
                       'and 6, so take the display lead from the Amp4 Pro',
                       '5V output instead (solder a 2-pin header or the',
                       'lead itself if it is bare pads).',
                       '',
                       'Speaker on the left channel only; never connect',
                       'a speaker lead to ground. Do not bridge L and R.']):
    s.text(30, 530 + i*18, t, 12)
s.save('docs/img/wiring-room.svg')

# ---------------------------------------------------------------- MASTER
s = S(1280, 820, 'Master station wiring')
s.box(20, 80, 200, 90, '22V from the fuse block', 'shared supply, own 3A fuse', fill='#f3ecfa')
s.box(560, 60, 260, 300, 'HiFiBerry Amp4 Pro', 'HAT stacked on the Pi 5', fill='#eef2fb')
s.pin(560, 125, 'DC in (12-24V)', 'l')
s.wire([(220, 125), (560, 125)], C['v24'], '+22V / 0V', 390, 117, width=3.5)
s.pin(820, 140, 'L+', 'r'); s.pin(820, 170, 'L-', 'r'); s.pin(820, 230, 'R+', 'r'); s.pin(820, 260, 'R-', 'r')
s.text(572, 200, 'Uses GPIO 2, 3, 18-21', 11.5, '#444')
s.text(572, 216, 'Powers the Pi 5 through the header', 11.5, '#444')
s.text(572, 232, '(no separate Pi power supply)', 11.5, '#444')
s.pin(820, 300, '5V out (up to 5A)', 'r'); s.pin(820, 330, 'GND', 'r')
s.box(920, 110, 150, 90, 'Left speakers', '2x 71x41 mm in series\n(8 ohm, left end cap)')
s.box(920, 210, 150, 90, 'Right speakers', '2x 71x41 mm in series\n(8 ohm, right end cap)')
s.wire([(820, 140), (920, 140)], C['spk']); s.wire([(820, 170), (920, 170)], C['spk'])
s.wire([(820, 230), (920, 230)], C['spk']); s.wire([(820, 260), (920, 260)], C['spk'])
s.text(870, 132, '+', 13, C['spk'], 'middle', True); s.text(870, 222, '+', 13, C['spk'], 'middle', True)
s.box(560, 400, 260, 300, 'Raspberry Pi 5', 'under the Amp4 Pro', fill='#eef6ee')
s.wire([(690, 360), (690, 400)], C['dsi'], width=8)
s.text(700, 385, '40-pin header (stacked)', 11.5, '#444')
s.pin(820, 460, 'DISP 1 port', 'r')
s.pin(560, 520, 'USB-A port', 'l')
s.box(940, 400, 230, 230, 'Touch Display 2, 10.1"', 'landscape, Pi on its back')
s.pin(940, 460, 'DSI connector', 'l'); s.pin(940, 560, 'power lead red (5V)', 'l'); s.pin(940, 590, 'power lead black (GND)', 'l')
s.wire([(820, 460), (940, 460)], C['dsi'], 'DSI', 850, 452, width=6)
s.wire([(820, 300), (880, 300), (880, 560), (940, 560)], C['v5']); s.wire([(820, 330), (900, 330), (900, 590), (940, 590)], C['gnd'])
s.box(240, 440, 220, 150, 'reSpeaker Flex core board', 'XVF3800, in the wall box')
s.pin(460, 520, 'USB-C', 'r')
s.wire([(460, 520), (560, 520)], C['usb'], 'USB-C to USB-A', 510, 512, width=3.5)
s.pin(240, 520, 'FPC 24-pin', 'l')
s.box(20, 620, 220, 100, 'Linear mic board', '4 mics, 110 mm\n(behind slots above display)')
s.wire([(240, 520), (200, 520), (200, 620)], C['dsi'], '20 cm FPC ribbon', 150, 570, width=6)
s.text(350, 612, 'Leave its speaker JST and 3.5 mm jack unconnected', 11, '#666', 'middle')
s.legend(30, 220, [('v24', '22V DC'), ('v5', '5V'), ('gnd', 'ground'), ('spk', 'speaker'),
                   ('usb', 'USB'), ('dsi', 'ribbon / header')])
s.text(20, 755, 'Display power: the Amp4 Pro covers GPIO pins 4 and 6, so take the display lead from the Amp4 Pro 5V output instead.', 12.5, '#111')
s.text(20, 775, 'Check the 5V/GND marking on your board; if it is bare pads, solder a 2-pin header or the lead itself. One regulator feeds the Pi, display and mic.', 12.5, '#111')
s.save('docs/img/wiring-master.svg')

# ---------------------------------------------------------------- POWER
s = S(1280, 600, 'Power distribution at the master location')
s.box(20, 80, 170, 90, '110V circuit', 'old MC602 feed\n(breaker OFF to work)', fill='#fff6e0')
s.box(260, 70, 230, 130, 'Mean Well LRS-350-24', 'output trimmed to 22V,\nin a closed enclosure,\nterminal cover on')
s.wire([(190, 110), (260, 110)], C['mains'], 'L', 225, 102, width=3); s.wire([(190, 130), (260, 130)], '#2e5bd8', 'N', 225, 145, width=3)
s.wire([(190, 150), (260, 150)], '#2ca02c', 'G', 225, 166, width=3)
s.pin(490, 150, '+V', 'r'); s.pin(490, 175, '-V', 'r')
s.box(580, 60, 220, 500, 'Fuse block + 0V bus', 'one fuse per run')
s.wire([(490, 150), (580, 150)], C['v24'], '+22V', 535, 142, width=4); s.wire([(490, 175), (580, 175)], C['gnd'], '0V', 535, 192, width=4)
runs = [('Master (Amp4 Pro, at the supply)', '3A'), ('Room 01', '2A'), ('Room 02', '2A'), ('Room 03', '2A'), ('Room 04', '2A'),
        ('Room 05', '2A'), ('Gameroom', '2A'), ('Backyard', '2A'), ('Door station (buck to 5V at the door)', '1A')]
for i, (r, f) in enumerate(runs):
    y = 210 + i*38
    s.pin(800, y, f'F{i+1} {f}', 'r')
    s.wire([(800, y), (1010, y)], C['v24']); s.wire([(800, y+12), (1010, y+12)], C['gnd'])
    s.text(1020, y+10, f'{r}', 12.5, '#111')
s.legend(30, 260, [('mains', 'line (hot)'), ('v24', '+22V'), ('gnd', '0V')])
for i, t in enumerate(['Trim the supply to 22V with nothing',
                       'connected: the Amp4 Pro is rated',
                       '24V absolute maximum.',
                       '',
                       'Every room and the master run off',
                       '22V through their Amp4 Pro, which',
                       'also powers the Pi (no buck converters).',
                       'Label both ends of every run.',
                       '',
                       'Mains wiring: if you are not',
                       'comfortable with 110V, have an',
                       'electrician fit the supply.']):
    s.text(30, 360 + i*18, t, 12)
s.save('docs/img/wiring-power.svg')
print('ok')
