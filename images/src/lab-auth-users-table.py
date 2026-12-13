#!/usr/bin/env python3
"""Φτιάχνει το images/lab-auth-users-table.svg (lab-sessions-auth.md, ενότητα 19).

Εκτέλεση:  python3 images/src/lab-auth-users-table.py
Τα δύο hashes είναι πραγματικά bcrypt hashes (jBCrypt, cost 12) του κωδικού secret123.
"""
import html,os,sys
h=['$2a$12$h0xBLc4XCLHIIWaJmRbjwuZ0NYjFI17DWVWzxGNmP7vY0kZCzLjdC', '$2a$12$OI0rDlJdxaxurh8WUBUN3ONg/lYKuBJav9Tjn1OYC/UAQHEuGQipq']
OUT_NAME='lab-auth-users-table.svg'
SANS="'Segoe UI', 'Noto Sans', 'DejaVu Sans', Arial, sans-serif"
MONO="'JetBrains Mono', Consolas, 'DejaVu Sans Mono', monospace"
FS=14; CW=FS*0.602; LH=22
GREY='#777'; SALT='#d35400'; HASH='#2e6da4'; TXT='#222'
X0=40; Y0=110
rows=[('id','username','password_hash','role'),('1','maria',h[0],'USER'),('2','nikos',h[1],'USER')]
w=[4,8,60,4]
sep='+'+'+'.join('-'*(n+2) for n in w)+'+'
def seg_row(r,hdr=False):
    segs=[]
    for i,(v,n) in enumerate(zip(r,w)):
        segs.append(('| ' if i==0 else ' | ',GREY))
        if i==2 and not hdr:
            segs+= [(v[:7],TXT),(v[7:29],SALT),(v[29:],HASH)]
        else:
            pad=v.rjust(n) if (i==0 and not hdr) else v.ljust(n)
            segs.append((pad,TXT))
    segs.append((' |',GREY))
    return segs
lines=[[('mysql> ',GREY),('SELECT id, username, password_hash, role FROM users;',TXT)],
       [(sep,GREY)],seg_row(rows[0],True),[(sep,GREY)],seg_row(rows[1]),seg_row(rows[2]),[(sep,GREY)],
       [('2 rows in set',GREY)]]
ncols=len(sep)
termW=int(ncols*CW)+40
W=termW+2*X0-20
out=[]
def t(x,y,s,size=15,fill=TXT,weight='normal',fam=SANS,anchor='start'):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" font-family="{fam}" text-anchor="{anchor}">{html.escape(s)}</text>')
# terminal
tx=X0-20; ty=60; th=LH*len(lines)+50
out.append(f'<rect x="{tx}" y="{ty}" width="{termW}" height="{th}" rx="8" fill="#fbfbfb" stroke="#555" stroke-width="2"/>')
out.append(f'<path d="M{tx},{ty+8} a8,8 0 0 1 8,-8 h{termW-16} a8,8 0 0 1 8,8 v20 h-{termW} z" fill="#e4e4e4"/>')
out.append(f'<line x1="{tx}" y1="{ty+28}" x2="{tx+termW}" y2="{ty+28}" stroke="#555" stroke-width="1.5"/>')
for i,c in enumerate(['#ec6a5e','#f4bf4f','#61c554']):
    out.append(f'<circle cx="{tx+14+16*i}" cy="{ty+14}" r="5" fill="{c}"/>')
t(tx+termW/2,ty+19,'mysql -u studentlab -p studentlab',12.5,'#333',fam=MONO,anchor='middle')
y=Y0
for ln in lines:
    sp=''.join(f'<tspan fill="{c}">{html.escape(s)}</tspan>' for s,c in ln)
    L=sum(len(x) for x,_ in ln)
    out.append(f'<text x="{X0}" y="{y}" font-size="{FS}" font-family="{MONO}" xml:space="preserve" textLength="{L*CW:.1f}" lengthAdjust="spacingAndGlyphs">{sp}</text>')
    y+=LH
# column x of hash start
hx=X0+len('| '+' '*4+' | '+' '*8+' | ')*CW
row1y=Y0+4*LH; row2y=row1y+LH
# braces under the table for hash parts
by=ty+th+22
def brace(x1,x2,color,label,sub):
    out.append(f'<path d="M{x1:.1f},{by-8} v8 h{x2-x1:.1f} v-8 M{(x1+x2)/2:.1f},{by} v10" stroke="{color}" stroke-width="2" fill="none"/>')
    t((x1+x2)/2,by+30,label,14.5,color,'bold',anchor='middle')
    t((x1+x2)/2,by+50,sub,13,'#555',anchor='middle')
brace(hx,hx+7*CW,'#555','αλγόριθμος','και cost')
brace(hx+7*CW+2,hx+29*CW,SALT,'salt','τυχαίο, νέο κάθε φορά')
brace(hx+29*CW+2,hx+60*CW,HASH,'hash','του salt + κωδικός')
# title
t(X0-20,34,'Ίδιος κωδικός (secret123), διαφορετικά hashes',18,TXT,'bold')
# note at bottom
ny=by+92
t(X0-20,ny,'Οι maria και nikos έχουν τον ίδιο κωδικό. Επειδή το salt (πορτοκαλί) είναι διαφορετικό,',14.5,'#333')
t(X0-20,ny+22,'βγαίνει και διαφορετικό hash (μπλε). Ο κωδικός secret123 δεν φαίνεται πουθενά.',14.5,'#333')
H=int(ny+45)
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">
  <title>SELECT στον πίνακα users: δύο χρήστες με τον ίδιο κωδικό έχουν διαφορετικό salt και διαφορετικό hash</title>
  <rect width="{W}" height="{H}" fill="#fff"/>
  '''+'\n  '.join(out)+'\n</svg>\n'
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',OUT_NAME)
open(out,'w',encoding='utf-8').write(svg)
print('wrote',os.path.normpath(out))
