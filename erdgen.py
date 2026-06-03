# Simple ERD SVG generator: entities (boxes with attributes) + relationship lines with cardinality labels.
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

def make_erd(filename, w, h, entities, relations, title=None):
    # entities: {name: {"x":,"y":,"attrs":[("col","pk"/"fk"/"")]}}
    HDR=26; ROW=19; PAD=10
    boxes={}
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, Arial, sans-serif">']
    parts.append('<style>.en{fill:#fff;stroke:#1a73e8;stroke-width:2;}.hd{fill:#1a73e8;}.ht{fill:#fff;font-size:13px;font-weight:700;text-anchor:middle;}.at{font-size:11.5px;fill:#202124;font-family:SFMono-Regular,Consolas,monospace;}.pk{font-weight:700;fill:#188038;}.fk{fill:#d93025;}.rel{stroke:#5f6368;stroke-width:1.6;fill:none;}.card{font-size:12px;fill:#5f6368;font-weight:700;}.tt{font-size:14px;font-weight:700;fill:#1a73e8;text-anchor:middle;}</style>')
    if title:
        parts.append(f'<text x="{w/2}" y="22" class="tt">{esc(title)}</text>')
    # compute box geometry
    for name,e in entities.items():
        attrs=e["attrs"]
        bw=max(150, 9*max([len(name)]+[len(a[0])+ (4 if a[1] else 0) for a in attrs]))
        bh=HDR+ROW*len(attrs)+8
        boxes[name]=(e["x"],e["y"],bw,bh)
    # auto-grow canvas to fit boxes
    maxr=max((bx+bw for (bx,by,bw,bh) in boxes.values()), default=w)
    maxb=max((by+bh for (bx,by,bw,bh) in boxes.values()), default=h)
    w=max(w,int(maxr)+20); h=max(h,int(maxb)+18)
    parts[0]=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, Arial, sans-serif">'
    # draw relations first (behind boxes): center to center
    def center(n):
        x,y,bw,bh=boxes[n]; return (x+bw/2,y+bh/2,bw,bh)
    for r in relations:
        a,b,ca,cb=r[0],r[1],r[2],r[3]
        ax,ay,abw,abh=center(a); bx,by,bbw,bbh=center(b)
        parts.append(f'<line class="rel" x1="{ax:.0f}" y1="{ay:.0f}" x2="{bx:.0f}" y2="{by:.0f}"/>')
        # cardinality labels near ends
        lx1=ax+(bx-ax)*0.18; ly1=ay+(by-ay)*0.18
        lx2=ax+(bx-ax)*0.82; ly2=ay+(by-ay)*0.82
        parts.append(f'<text class="card" x="{lx1:.0f}" y="{ly1:.0f}">{ca}</text>')
        parts.append(f'<text class="card" x="{lx2:.0f}" y="{ly2:.0f}">{cb}</text>')
    # draw boxes
    for name,e in entities.items():
        x,y,bw,bh=boxes[name]
        parts.append(f'<rect class="en" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6"/>')
        parts.append(f'<rect class="hd" x="{x}" y="{y}" width="{bw}" height="{HDR}" rx="6"/>')
        parts.append(f'<rect class="hd" x="{x}" y="{y+HDR-8}" width="{bw}" height="8"/>')
        parts.append(f'<text class="ht" x="{x+bw/2}" y="{y+18}">{esc(name)}</text>')
        for i,(col,kind) in enumerate(e["attrs"]):
            ty=y+HDR+ROW*(i+1)-5
            cls="at"
            label=esc(col)
            if kind=="pk": label="PK "+label; cls="at pk"
            elif kind=="fk": label="FK "+label; cls="at fk"
            parts.append(f'<text class="{cls}" x="{x+PAD}" y="{ty}">{label}</text>')
    parts.append('</svg>')
    open(filename,'w').write("\n".join(parts))
    return filename
