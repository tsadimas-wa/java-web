#!/usr/bin/env python3
"""Φτιάχνει το images/assignment-booking-wireframe.svg (assignment/assignment.md, απαίτηση Α3).

Εκτέλεση:  python3 images/src/assignment-booking-wireframe.py
"""
import html,os,sys
OUT_NAME='assignment-booking-wireframe.svg'
SANS="'Segoe UI', 'Noto Sans', 'DejaVu Sans', Arial, sans-serif"
MONO="'JetBrains Mono', Consolas, 'DejaVu Sans Mono', monospace"
G='#555'; L='#bbb'; F='#f4f4f4'; ANN='#2e6da4'; ERR='#c0392b'
o=[]
def t(x,y,s,size=14,fill='#222',w='normal',fam=SANS,anchor='start',style=''):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" font-family="{fam}" text-anchor="{anchor}" {style}>{html.escape(s)}</text>')
def r(x,y,w,h,fill='#fff',stroke=G,sw=1.5,rx=4,dash=''):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
def field(x,y,w,label,value,select=False,ph=False):
    t(x,y-8,label,13.5,'#333','bold')
    r(x,y,w,32,'#fff',G,1.5,4)
    t(x+10,y+21,value,14,'#999' if ph else '#222')
    if select:
        o.append(f'<path d="M{x+w-22},{y+13} l6,7 l6,-7" stroke="{G}" stroke-width="1.8" fill="none"/>')
def ann(x1,y1,x2,y2):
    o.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{ANN}" stroke-width="1.6" fill="none" stroke-dasharray="5 4" marker-end="url(#arr)"/>')
def note(x,y,w,lines,num):
    h=22+20*len(lines)
    r(x,y,w,h,'#eef4fb',ANN,1.5,8)
    o.append(f'<circle cx="{x}" cy="{y}" r="12" fill="{ANN}"/>')
    t(x,y+5,str(num),13,'#fff','bold',anchor='middle')
    for i,l in enumerate(lines):
        t(x+14,y+26+20*i,l,13.5,'#1d3f63')
    return h
# browser window
BX,BY,BW,BH=20,60,720,640
win_idx=len(o); o.append('')
o.append(f'<path d="M{BX},{BY+8} a8,8 0 0 1 8,-8 h{BW-16} a8,8 0 0 1 8,8 v28 h-{BW} z" fill="#e4e4e4"/>')
o.append(f'<line x1="{BX}" y1="{BY+36}" x2="{BX+BW}" y2="{BY+36}" stroke="{G}" stroke-width="1.5"/>')
for i,c in enumerate(['#ec6a5e','#f4bf4f','#61c554']):
    o.append(f'<circle cx="{BX+16+16*i}" cy="{BY+18}" r="5" fill="{c}"/>')
r(BX+70,BY+7,BW-90,22,'#fff','#bbb',1,11)
t(BX+84,BY+23,'localhost:8080/roombooking/bookings/new',12.5,'#333',fam=MONO)
# menu
MY=BY+36
r(BX+1,MY,BW-2,40,F,F,0,0)
o.append(f'<line x1="{BX}" y1="{MY+40}" x2="{BX+BW}" y2="{MY+40}" stroke="{L}" stroke-width="1"/>')
t(BX+20,MY+26,'Κρατήσεις αιθουσών',14,'#222','bold')
x=BX+190
for m in ['Αίθουσες','Νέα κράτηση','Οι κρατήσεις μου']:
    t(x,MY+26,m,13.5,'#1a55c4',style='text-decoration="underline"'); x+=len(m)*7.6+24
t(BX+BW-128,MY+26,'maria',13.5,'#222','bold',anchor='end')
r(BX+BW-118,MY+9,102,24,'#fff',G,1.2,4); t(BX+BW-67,MY+26,'Αποσύνδεση',12.5,'#222',anchor='middle')
# content
CX=BX+40; y=MY+82
t(CX,y,'Νέα κράτηση',24,'#222','bold'); y+=46
field(CX,y,400,'Αίθουσα','Κ16.101 · Εργαστήριο Δικτύων (30 θέσεις)',True)
field(CX+420,y,220,'Ημερομηνία','15/01/2027'); 
o.append(f'<rect x="{CX+420+190}" y="{y+8}" width="16" height="15" rx="2" fill="none" stroke="{G}" stroke-width="1.3"/><line x1="{CX+610}" y1="{y+13}" x2="{CX+626}" y2="{y+13}" stroke="{G}" stroke-width="1.3"/>')
sel_y=y
y+=62
# availability strip
SX=CX; SW=640; SY=y
r(SX-12,SY-6,SW+24,112,'#fafafa',L,1.2,6,'6 4')
t(SX,SY+14,'Διαθεσιμότητα στις 15/01/2027',13.5,'#333','bold')
hours=list(range(8,21)); cw=SW/len(hours); by=SY+28
booked={10,11,14}
for i,hh in enumerate(hours):
    x=SX+i*cw
    fill='#9a9a9a' if hh in booked else '#fff'
    o.append(f'<rect x="{x:.1f}" y="{by}" width="{cw:.1f}" height="34" fill="{fill}" stroke="{G}" stroke-width="1.2"/>')
    if hh in booked:
        o.append(f'<path d="M{x+4:.1f},{by+30} l{cw-8:.1f},-26" stroke="#7a7a7a" stroke-width="1"/>')
for i,hh in enumerate(hours+[21]):
    t(f'{SX+i*cw:.1f}',by+52,str(hh),12,'#555',anchor='middle')
# legend
ly=by+74
o.append(f'<rect x="{SX}" y="{ly-11}" width="14" height="14" fill="#fff" stroke="{G}"/>'); t(SX+20,ly,'ελεύθερη',12.5,'#555')
o.append(f'<rect x="{SX+100}" y="{ly-11}" width="14" height="14" fill="#9a9a9a" stroke="{G}"/>'); t(SX+120,ly,'κλεισμένη (10–12, 14–15)',12.5,'#555')
strip_mid=SY+50
y=SY+138
field(CX,y,150,'Ώρα έναρξης','11',True)
field(CX+170,y,150,'Ώρα λήξης','13',True)
field(CX+340,y,120,'Άτομα','20')
t(CX,y+52,'Η αίθουσα είναι κλεισμένη 10–12. Διαλέξτε άλλη ώρα.',13,ERR,'bold')
err_y=y+48
y+=92
field(CX,y,640,'Σκοπός','π.χ. Μελέτη για Βάσεις Δεδομένων',ph=True)
y+=56
r(CX,y,130,36,'#e4e4e4',G,1.5,5); t(CX+65,y+23,'Κράτηση',14.5,'#222','bold',anchor='middle')
btn_y=y+18
# annotations on the right
NX=790; NW=310; GAP=18
ny=sel_y-14
h1=note(NX,ny,NW,['Όταν αλλάζει η αίθουσα ή η','ημερομηνία, η σελίδα καλεί με fetch:'],1)
r(NX,ny+h1+6,NW,46,'#fff',ANN,1.2,6)
t(NX+12,ny+h1+26,'GET /api/rooms/3/bookings',12.5,'#1d3f63',fam=MONO)
t(NX+12,ny+h1+44,'    ?date=2027-01-15',12.5,'#1d3f63',fam=MONO)
ann(NX-8,ny+30,CX+640+8,sel_y+16)
ny=ny+h1+52+GAP+6
h2=note(NX,ny,NW,['Η απάντηση (JSON) γεμίζει τη λωρίδα:','[{"start":10,"end":12},',' {"start":14,"end":15}]','χωρίς να ξαναφορτωθεί η σελίδα.'],2)
ann(NX-8,ny+40,SX+SW+16,strip_mid+12)
ny=max(ny+h2+GAP+6,err_y-30)
h3=note(NX,ny,NW,['Ο server ξαναελέγχει τα πάντα στο','POST (Α4). Αν αποτύχει, η φόρμα','ξαναεμφανίζεται με τις τιμές και το','μήνυμα λάθους.'],3)
ann(NX-8,ny+40,CX+520,err_y-2)
ny=max(ny+h3+GAP+6,btn_y-20)
h4=note(NX,ny,NW,['Επιτυχία → redirect στο','«Οι κρατήσεις μου» (PRG).'],4)
ann(NX-8,ny+30,CX+140,btn_y)
notes_end=ny+h4
# window
BH=max(btn_y+48, notes_end+10)-BY
o[win_idx]=f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="8" fill="#fff" stroke="{G}" stroke-width="2"/>'
# title
t(20,34,'Ενδεικτικό wireframe: η σελίδα «Νέα κράτηση»',19,'#222','bold')
t(20,BY+BH+30,'Η εμφάνιση (χρώματα, διάταξη, αν οι ώρες είναι λωρίδα, πίνακας ή λίστα) είναι δική σας επιλογή.',13.5,'#555',style='font-style="italic"')
W=1120; H=BY+BH+50
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">
  <title>Ενδεικτικό wireframe της σελίδας νέας κράτησης: επιλογή αίθουσας και ημερομηνίας, λωρίδα διαθεσιμότητας 8–21 που φορτώνεται με fetch, ώρες έναρξης και λήξης, άτομα, σκοπός, κουμπί Κράτηση</title>
  <defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ANN}"/></marker></defs>
  <rect width="{W}" height="{H}" fill="#fff"/>
  '''+'\n  '.join(o)+'\n</svg>\n'
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',OUT_NAME)
open(out,'w',encoding='utf-8').write(svg)
print('wrote',os.path.normpath(out))
