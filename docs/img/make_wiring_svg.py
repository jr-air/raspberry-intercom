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
s = S(1280, 820, 'Room station wiring (x7)')
# in-wall cable
s.box(20, 70, 210, 210, 'In-wall cable', 'old MC602 home run,\n4 conductors to the\nmaster location')
for y, t in ((150, '+24V (pair A)'), (180, '0V (pair A)'), (230, 'spare (pair B)'), (255, 'spare (pair B)')):
    s.pin(230, y, t, 'r')
# buck
s.box(330, 100, 190, 110, 'Buck converter', '24V -> 5.1V, 5A')
s.pin(330, 150, 'IN+', 'l'); s.pin(330, 180, 'IN-', 'l')
s.pin(520, 150, 'OUT+', 'r'); s.pin(520, 180, 'OUT-', 'r')
s.wire([(230, 150), (330, 150)], C['v24'], '+24V')
s.wire([(230, 180), (330, 180)], C['gnd'])
s.text(240, 290, 'Insulate and fold back the spare pair', 11.5, '#666')
s.text(240, 305, '(or parallel it with pair A for less voltage drop)', 11.5, '#666')
# Pi
s.box(620, 70, 190, 700, 'Raspberry Pi 5', 'pins = physical numbers\non the 40-pin header', fill='#eef6ee')
s.pin(620, 150, 'USB-C  VBUS', 'l'); s.pin(620, 180, 'USB-C  GND', 'l')
s.wire([(520, 150), (620, 150)], C['v5'], 'USB-C pigtail, 20 AWG', 570, 140)
s.wire([(520, 180), (620, 180)], C['gnd'])
pi = {'DSI': 150, 4: 260, 6: 290, 2: 360, 34: 390, 36: 420, 40: 450, 12: 480, 35: 510, 38: 580, 1: 610, 39: 640}
lab = {'DSI': 'DISP 1 port', 4: 'pin 4  5V', 6: 'pin 6  GND', 2: 'pin 2  5V', 34: 'pin 34  GND', 36: 'pin 36  GPIO16',
       40: 'pin 40  GPIO21', 12: 'pin 12  GPIO18', 35: 'pin 35  GPIO19', 38: 'pin 38  GPIO20', 1: 'pin 1  3.3V', 39: 'pin 39  GND'}
for k, y in pi.items(): s.pin(810, y, lab[k], 'r')
# display
s.box(940, 70, 220, 260, 'Touch Display 2, 7"', 'Pi mounts on its back')
s.pin(940, 150, 'DSI connector', 'l'); s.pin(940, 260, 'power lead red (5V)', 'l'); s.pin(940, 290, 'power lead black (GND)', 'l')
s.wire([(810, 150), (940, 150)], C['dsi'], 'DSI ribbon', 875, 142, width=6)
s.wire([(810, 260), (940, 260)], C['v5'])
s.wire([(810, 290), (940, 290)], C['gnd'])
# amp
s.box(940, 345, 200, 190, 'MAX98357A amp', None)
amp = {'VIN': 360+0, 'GND': 390, 'SD': 420, 'DIN': 450, 'BCLK': 480, 'LRC': 510}
amp = {'VIN': 360, 'GND': 390, 'SD (enable)': 420, 'DIN': 450, 'BCLK': 480, 'LRC': 510}
for (k, y) in amp.items(): s.pin(940, y, k, 'l')
s.text(1040, 532, 'GAIN: leave open (9 dB)', 11, '#666', 'middle')
s.pin(1140, 410, '+', 'r'); s.pin(1140, 450, '-', 'r')
s.wire([(810, 360), (940, 360)], C['v5'])
s.wire([(810, 390), (940, 390)], C['gnd'])
s.wire([(810, 420), (940, 420)], C['ctl'])
s.wire([(810, 450), (940, 450)], C['data'], 'audio out', 897, 444)
s.wire([(810, 480), (940, 480)], C['clk'], 'bit clock', 897, 474)
s.wire([(810, 510), (940, 510)], C['clk'], 'word select', 897, 504)
s.box(1185, 390, 80, 80, 'Speaker', '40x28 mm')
s.wire([(1140, 410), (1185, 410)], C['spk']); s.wire([(1140, 450), (1185, 450)], C['spk'])
# mic
s.box(940, 560, 200, 210, 'INMP441 mic', None)
mic = {'SD': 580, 'VDD': 610, 'GND': 640, 'L/R': 670, 'SCK': 710, 'WS': 740}
for (k, y) in mic.items(): s.pin(940, y, k, 'l')
s.wire([(810, 580), (940, 580)], C['data'], 'audio in', 897, 574)
s.wire([(810, 610), (940, 610)], C['v33'], '3.3V only', 897, 604)
s.wire([(810, 640), (940, 640)], C['gnd'])
s.wire([(940, 670), (915, 670), (915, 640)], C['gnd']); s.dot(915, 640, C['gnd'])
s.text(1040, 690, 'L/R to GND = left channel', 11, '#666', 'middle')
s.wire([(830, 480), (830, 710), (940, 710)], C['clk']); s.dot(830, 480, C['clk'])
s.wire([(848, 510), (848, 740), (940, 740)], C['clk']); s.dot(848, 510, C['clk'])
s.legend(30, 360, [('v24', '24V DC'), ('v5', '5V'), ('v33', '3.3V'), ('gnd', 'ground / 0V'), ('clk', 'I2S clocks (shared)'),
                   ('data', 'I2S audio data'), ('ctl', 'amp enable'), ('spk', 'speaker'), ('dsi', 'display ribbon')])
s.text(30, 560, 'Before connecting the Pi:', 13, '#111', bold=True)
for i, t in enumerate(['1. Power the buck from 24V with nothing on its output.',
                       '2. Set its output to 5.1-5.2V with a meter.',
                       '3. Then connect the USB-C pigtail.',
                       '4. Only set PSU_MAX_CURRENT=5000 if the',
                       '   buck is genuinely rated 5A or more.',
                       '',
                       'Same I2S pins are shared by amp and mic:',
                       'one Pi pin drives BCLK + SCK, one drives',
                       'LRC + WS (dtoverlay=googlevoicehat-soundcard).']):
    s.text(30, 582 + i*18, t, 12)
s.save('docs/img/wiring-room.svg')

# ---------------------------------------------------------------- MASTER
s = S(1280, 820, 'Master station wiring')
s.box(20, 80, 170, 90, '110V receptacle', 'at the master location', fill='#fff6e0')
s.box(260, 80, 200, 90, '20V 4A supply', 'plug-in brick\n(e.g. HiFiBerry 20V 4A)')
s.wire([(190, 125), (260, 125)], C['mains'], '110V AC', 225, 117, width=4)
s.box(560, 60, 260, 300, 'HiFiBerry Amp4 Pro', 'HAT stacked on the Pi 5', fill='#eef2fb')
s.pin(560, 125, 'DC in (12-24V)', 'l')
s.wire([(460, 125), (560, 125)], C['v24'], '20V DC', 510, 117, width=3.5)
s.pin(820, 140, 'L+', 'r'); s.pin(820, 170, 'L-', 'r'); s.pin(820, 230, 'R+', 'r'); s.pin(820, 260, 'R-', 'r')
s.text(572, 200, 'Uses GPIO 2, 3, 16, 18-21', 11.5, '#444')
s.text(572, 216, 'Powers the Pi 5 through the header', 11.5, '#444')
s.text(572, 232, '(no separate Pi power supply)', 11.5, '#444')
s.pin(820, 300, '5V out (up to 5A)', 'r'); s.pin(820, 330, 'GND', 'r')
s.box(920, 110, 150, 90, 'Left speakers', '2x 71x41 mm in series\n(8 ohm, left end cap)')
s.box(920, 210, 150, 90, 'Right speakers', '2x 71x41 mm in series\n(8 ohm, right end cap)')
s.wire([(820, 140), (920, 140)], C['spk']); s.wire([(820, 170), (920, 170)], C['spk'])
s.wire([(820, 230), (920, 230)], C['spk']); s.wire([(820, 260), (920, 260)], C['spk'])
s.text(870, 132, '+', 13, C['spk'], 'middle', True); s.text(870, 222, '+', 13, C['spk'], 'middle', True)
# Pi
s.box(560, 400, 260, 300, 'Raspberry Pi 5', 'under the Amp4 Pro', fill='#eef6ee')
s.wire([(690, 360), (690, 400)], C['dsi'], width=8)
s.text(700, 385, '40-pin header (stacked)', 11.5, '#444')
s.pin(820, 460, 'DISP 1 port', 'r')
s.pin(560, 520, 'USB-A port', 'l')
s.box(940, 400, 230, 230, 'Touch Display 2, 10.1"', 'landscape, Pi on its back')
s.pin(940, 460, 'DSI connector', 'l'); s.pin(940, 560, 'power lead red (5V)', 'l'); s.pin(940, 590, 'power lead black (GND)', 'l')
s.wire([(820, 460), (940, 460)], C['dsi'], 'DSI', 850, 452, width=6)
s.wire([(820, 300), (880, 300), (880, 560), (940, 560)], C['v5']); s.wire([(820, 330), (900, 330), (900, 590), (940, 590)], C['gnd'])
# mic
s.box(240, 440, 220, 150, 'reSpeaker Flex core board', 'XVF3800, in the wall box')
s.pin(460, 520, 'USB-C', 'r')
s.wire([(460, 520), (560, 520)], C['usb'], 'USB-C to USB-A', 510, 512, width=3.5)
s.pin(240, 520, 'FPC 24-pin', 'l')
s.box(20, 620, 220, 100, 'Linear mic board', '4 mics, 110 mm\n(behind slots above display)')
s.wire([(240, 520), (200, 520), (200, 620)], C['dsi'], '20 cm FPC ribbon', 150, 570, width=6)
s.text(350, 612, 'Leave its speaker JST and 3.5 mm jack unconnected', 11, '#666', 'middle')
s.legend(30, 220, [('mains', '110V AC'), ('v24', '20V DC'), ('v5', '5V'), ('gnd', 'ground'), ('spk', 'speaker'),
                   ('usb', 'USB'), ('dsi', 'ribbon / header')])
s.text(20, 755, 'Display power: the Amp4 Pro covers GPIO pins 4 and 6, so take the display lead from the Amp4 Pro 5V output instead.', 12.5, '#111')
s.text(20, 775, 'Check the 5V/GND marking on your board; if it is bare pads, solder a 2-pin header or the lead itself. One regulator feeds the Pi, display and mic.', 12.5, '#111')
s.save('docs/img/wiring-master.svg')

# ---------------------------------------------------------------- POWER
s = S(1280, 560, 'Power distribution at the master location')
s.box(20, 80, 170, 90, '110V circuit', 'old MC602 feed\n(breaker OFF to work)', fill='#fff6e0')
s.box(260, 70, 230, 130, 'Mean Well LRS-150-24', '24V 6.5A, in a closed\nenclosure, terminal cover on')
s.wire([(190, 110), (260, 110)], C['mains'], 'L', 225, 102, width=3); s.wire([(190, 130), (260, 130)], '#2e5bd8', 'N', 225, 145, width=3)
s.wire([(190, 150), (260, 150)], '#2ca02c', 'G', 225, 166, width=3)
s.pin(490, 150, '+V', 'r'); s.pin(490, 175, '-V', 'r')
s.box(580, 60, 220, 460, 'Fuse block + 0V bus', 'one 2A fuse per run')
s.wire([(490, 150), (580, 150)], C['v24'], '+24V', 535, 142, width=4); s.wire([(490, 175), (580, 175)], C['gnd'], '0V', 535, 192, width=4)
runs = ['Kitchen', 'Living', 'Gameroom', 'Main bedroom', 'Bedroom 2', 'Bedroom 3', 'Office', 'Door station']
for i, r in enumerate(runs):
    y = 210 + i*38
    s.pin(800, y, f'F{i+1} 2A', 'r')
    s.wire([(800, y), (1010, y)], C['v24']); s.wire([(800, y+12), (1010, y+12)], C['gnd'])
    s.text(1020, y+10, f'{r}: pair A (+24V / 0V)', 12.5, '#111')
s.legend(30, 260, [('mains', 'line (hot)'), ('v24', '+24V'), ('gnd', '0V')])
for i, t in enumerate(['Label both ends of every run.',
                       'The master itself is NOT on this',
                       'supply: it has its own 20V brick.',
                       '',
                       'Mains wiring: if you are not',
                       'comfortable with 110V, have an',
                       'electrician fit the supply, or use',
                       'a plug-in 24V supply instead.']):
    s.text(30, 360 + i*18, t, 12)
s.save('docs/img/wiring-power.svg')
print('ok')
