#!/usr/bin/env python3
"""Φτιάχνει το images/assignment-architecture.svg (assignment/assignment.md, «Η αρχιτεκτονική με μια ματιά»).

Εκτέλεση:  python3 images/src/assignment-architecture.py
"""
import html, os, sys

OUT_NAME = 'assignment-architecture.svg'
SANS = "'Segoe UI', 'Noto Sans', 'DejaVu Sans', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'DejaVu Sans Mono', monospace"

# Χρώματα: ένα ανά «είδος» κομματιού
BLUE = '#2e6da4'    # controllers, HTTP
GREEN = '#1e8449'   # βάση, JDBC
ORANGE = '#d35400'  # REST, JSON
PURPLE = '#7d3c98'  # φίλτρα, session
GREY = '#555'

o = []


def t(x, y, s, size=14, fill='#222', w='normal', fam=SANS, anchor='start', italic=False):
    st = ' font-style="italic"' if italic else ''
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" '
             f'font-family="{fam}" text-anchor="{anchor}"{st}>{html.escape(s)}</text>')


def box(x, y, w, h, color, title, lines=(), fill=None, dash=False, title_size=14.5):
    fill = fill or color + '14'
    d = ' stroke-dasharray="6 4"' if dash else ''
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{color}" '
             f'stroke-width="2"{d}/>')
    t(x + w / 2, y + 22, title, title_size, color, 'bold', anchor='middle')
    for i, (txt, mono) in enumerate(lines):
        t(x + w / 2, y + 42 + 17 * i, txt, 12 if mono else 12.5, '#333', fam=MONO if mono else SANS,
          anchor='middle')


def arrow(points, color, both=False, dash=False, width=2):
    d = 'M' + ' L'.join(f'{x},{y}' for x, y in points)
    m = color.lstrip('#')
    start = f' marker-start="url(#a{m})"' if both else ''
    da = ' stroke-dasharray="6 4"' if dash else ''
    o.append(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" marker-end="url(#a{m})"'
             f'{start}{da}/>')


def label(x, y, s, color, size=12.5, anchor='middle', w='bold'):
    t(x, y, s, size, color, w, anchor=anchor)


# ---- Επικεφαλίδες ζωνών
t(20, 34, 'Η αρχιτεκτονική της εφαρμογής: τι τρέχει πού', 19, '#222', 'bold')
for x, s in [(20, 'ΣΤΟΝ ΥΠΟΛΟΓΙΣΤΗ ΤΟΥ ΧΡΗΣΤΗ'), (330, 'ΣΤΟΝ SERVER'), (945, 'ΣΕ ΑΛΛΑ ΣΥΣΤΗΜΑΤΑ')]:
    t(x, 70, s, 13.5, GREY, 'bold')
for x in (290, 905):
    o.append(f'<line x1="{x}" y1="56" x2="{x}" y2="720" stroke="#ddd" stroke-width="2" stroke-dasharray="4 6"/>')

# ---- Browser
BX, BY, BW, BH = 20, 90, 230, 500
o.append(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="8" fill="#fff" stroke="{GREY}" stroke-width="2"/>')
o.append(f'<path d="M{BX},{BY + 8} a8,8 0 0 1 8,-8 h{BW - 16} a8,8 0 0 1 8,8 v24 h-{BW} z" fill="#e4e4e4"/>')
o.append(f'<line x1="{BX}" y1="{BY + 32}" x2="{BX + BW}" y2="{BY + 32}" stroke="{GREY}" stroke-width="1.5"/>')
for i, c in enumerate(['#ec6a5e', '#f4bf4f', '#61c554']):
    o.append(f'<circle cx="{BX + 16 + 16 * i}" cy="{BY + 16}" r="5" fill="{c}"/>')
t(BX + BW / 2 + 20, BY + 21, 'Browser', 13, '#333', 'bold', anchor='middle')
box(BX + 15, 150, BW - 30, 92, BLUE, 'Σελίδες HTML',
    [('φτιαγμένες από τις JSP', False), ('φόρμες → GET / POST', False), ('λίγο CSS', False)])
box(BX + 15, 262, BW - 30, 76, ORANGE, 'JavaScript',
    [('fetch("/api/...")', True), ('→ ενημερώνει τη σελίδα', False)])
box(BX + 15, 358, BW - 30, 76, PURPLE, 'Cookie',
    [('JSESSIONID=8F3A...', True), ('σε κάθε request', False)])
t(BX + BW / 2, 470, 'Τίποτα από τον κώδικα Java', 12.5, GREY, anchor='middle', italic=True)
t(BX + BW / 2, 488, 'δεν τρέχει εδώ: ο browser', 12.5, GREY, anchor='middle', italic=True)
t(BX + BW / 2, 506, 'βλέπει μόνο HTML και JSON.', 12.5, GREY, anchor='middle', italic=True)

# ---- Tomcat
TX, TY, TW, TH = 330, 90, 530, 630
o.append(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="10" fill="#fafafa" stroke="{GREY}" '
         f'stroke-width="2"/>')
t(TX + 16, TY + 24, 'Apache Tomcat', 15, '#222', 'bold')
t(TX + TW - 16, TY + 24, 'JVM, θύρα 8080', 12.5, GREY, anchor='end')
WX, WY, WW, WH = 345, 125, 500, 495
o.append(f'<rect x="{WX}" y="{WY}" width="{WW}" height="{WH}" rx="8" fill="#fff" stroke="{GREY}" '
         f'stroke-width="1.5" stroke-dasharray="7 5"/>')
t(WX + 14, WY + 21, 'η εφαρμογή σας: roombooking.war', 13, '#333', 'bold', fam=SANS)

# στήλες μέσα στο war
CA, CAW = 360, 118     # JSP, Model, context.xml
CB, CBW = 533, 137     # Controllers
CC, CCW = 685, 145     # REST

box(CA, 160, CC + CCW - CA, 58, PURPLE, 'Φίλτρα (Filters)',
    [('AuthenticationFilter: login (όχι για /api);  AdminFilter: ADMIN, αλλιώς 403', False)])
box(CB, 262, CBW, 96, BLUE, 'Controllers',
    [('Servlets', False), ('/rooms /bookings', True), ('/login /admin/…', True)])
box(CC, 262, CCW, 96, ORANGE, 'REST resources',
    [('Jersey, /api/*', False), ('επιστρέφουν', False), ('JSON (Jackson)', False)])
box(CA, 262, CAW, 96, BLUE, 'JSP (View)',
    [('WEB-INF/views', False), ('JSTL + EL', False), ('→ HTML', False)])
box(CB, 400, CC + CCW - CB, 70, GREEN, 'Repositories (όλη η SQL)',
    [('UserRepository, RoomRepository,', False), ('BookingRepository', False)])
box(CA, 400, CAW, 70, GREY, 'Model',
    [('User, Room,', False), ('Booking', False)], fill='#f4f4f4', dash=True)
box(CB, 512, CC + CCW - CB, 70, GREEN, 'DatabaseConnection',
    [('getConnection(): μία σύνδεση JDBC', False)])
box(CA, 512, CAW, 70, GREY, 'context.xml',
    [('URL, χρήστης,', False), ('κωδικός', False)], fill='#f4f4f4')

# HttpSession
box(WX, 638, WW, 64, PURPLE, 'HttpSession (στη μνήμη του Tomcat)',
    [('ένα ανά browser · κρατά τον συνδεδεμένο χρήστη (user)', False)], fill='#7d3c9810')

# ---- Εξωτερικά συστήματα
EX, EY, EW, EH = 945, 130, 240, 120
box(EX, EY, EW, EH, ORANGE, 'Εξωτερικά συστήματα',
    [('οθόνη αίθουσας, app κινητού,', False), ('γραμματεία, curl / Postman', False),
     ('χωρίς login, χωρίς cookie', False)])

# ---- Βάση
DX, DY, DW, DH = 945, 300, 240, 290
t(DX, DY - 14, 'ΣΤΗ ΒΑΣΗ ΔΕΔΟΜΕΝΩΝ', 13.5, GREY, 'bold')
o.append(f'<rect x="{DX}" y="{DY}" width="{DW}" height="{DH}" rx="10" fill="#fafafa" stroke="{GREY}" '
         f'stroke-width="2"/>')
t(DX + DW / 2, DY + 26, 'MySQL server', 15, '#222', 'bold', anchor='middle')
t(DX + DW / 2, DY + 44, '(ή PostgreSQL, SQLite), θύρα 3306', 12, GREY, anchor='middle')
cx, cy, rw, rh, ch = DX + DW / 2, DY + 70, 85, 14, 180
o.append(f'<path d="M{cx - rw},{cy} v{ch} a{rw},{rh} 0 0 0 {2 * rw},0 v-{ch}" fill="{GREEN}14" stroke="{GREEN}" '
         f'stroke-width="2"/>')
o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rw}" ry="{rh}" fill="#fff" stroke="{GREEN}" stroke-width="2"/>')
t(cx, cy + 42, 'βάση roombooking', 13.5, GREEN, 'bold', anchor='middle')
for i, tbl in enumerate(['users', 'rooms', 'bookings']):
    yy = cy + 62 + 34 * i
    o.append(f'<rect x="{cx - 55}" y="{yy}" width="110" height="26" rx="4" fill="#fff" stroke="{GREEN}" '
             f'stroke-width="1.3"/>')
    t(cx, yy + 18, tbl, 13, '#222', fam=MONO, anchor='middle')

# ---- Βέλη: browser ↔ Tomcat
arrow([(BX + BW, 190), (CA, 190)], BLUE, both=True)
label((BX + BW + CA) / 2, 166, 'σελίδες:', BLUE, 11)
label((BX + BW + CA) / 2, 180, 'GET/POST ⇄ HTML', BLUE, 11)
arrow([(BX + BW, 300), (262 + 0, 300)], ORANGE)  # placeholder, αντικαθίσταται παρακάτω
o.pop()
# fetch: από το JavaScript, πάνω από τη ζώνη, μέσα στα φίλτρα
arrow([(BX + BW, 300), (272, 300), (272, 210), (CA, 210)], ORANGE, both=True)
label(280, 244, 'fetch /api', ORANGE, 11, anchor='start')
label(280, 259, '⇄ JSON', ORANGE, 11, anchor='start')

# εξωτερικά συστήματα → φίλτρα (μόνο /api)
arrow([(EX, 190), (CC + CCW, 190)], ORANGE, both=True)
label((CC + CCW + EX) / 2, 176, 'GET /api', ORANGE, 11)
label((CC + CCW + EX) / 2, 208, '⇄ JSON', ORANGE, 11)

# ---- Βέλη μέσα στο war
arrow([(CB + CBW / 2, 218), (CB + CBW / 2, 262)], PURPLE)
arrow([(CC + CCW / 2, 218), (CC + CCW / 2, 262)], PURPLE)
label(CB + CBW / 2 + 8, 245, 'αν επιτρέπεται', PURPLE, 11, anchor='start', w='normal')
arrow([(CB, 310), (CA + CAW, 310)], BLUE)
label((CB + CA + CAW) / 2, 302, 'forward', BLUE, 10.5)
arrow([(CB + CBW / 2, 358), (CB + CBW / 2, 400)], GREEN)
arrow([(CC + CCW / 2, 358), (CC + CCW / 2, 400)], GREEN)
arrow([(CB + CBW / 2, 470), (CB + CBW / 2, 512)], GREEN)
label(CB + CBW / 2 + 8, 495, 'getConnection()', GREEN, 11, anchor='start', w='normal')
arrow([(CA + CAW, 547), (CB, 547)], GREY, dash=True)
# φίλτρα ↔ session
arrow([(CA - 5, 200), (WX - 3, 200), (WX - 3, 630), (WX + 20, 630), (WX + 20, 638)], PURPLE, dash=True, width=1.6)
o.pop()
arrow([(CA + 8, 218), (CA + 8, 250)], PURPLE, dash=True, width=1.4)
o.pop()

# ---- Repositories → βάση
arrow([(CC + CCW, 435), (DX, 435)], GREEN, both=True)
label((CC + CCW + DX) / 2 + 2, 425, 'SQL μέσω JDBC', GREEN, 11)
label((CC + CCW + DX) / 2 + 2, 452, 'PreparedStatement', GREEN, 10.5, w='normal')

W, H = 1205, 740
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">
  <title>Αρχιτεκτονική: ο browser στέλνει requests στον Tomcat, και τα εξωτερικά συστήματα καλούν το /api χωρίς login. Μέσα στην εφαρμογή, τα φίλτρα ελέγχουν το login, οι controllers και τα REST resources καλούν τα repositories, που μιλούν με τη MySQL μέσω JDBC. Οι JSP φτιάχνουν HTML, τα REST resources JSON. Το session κρατά τον συνδεδεμένο χρήστη.</title>
  <defs>''' + ''.join(
    f'<marker id="a{c.lstrip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
    f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    for c in (BLUE, GREEN, ORANGE, PURPLE, GREY)) + f'''</defs>
  <rect width="{W}" height="{H}" fill="#fff"/>
  ''' + '\n  '.join(o) + '\n</svg>\n'

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', OUT_NAME)
open(out, 'w', encoding='utf-8').write(svg)
print('wrote', os.path.normpath(out))
