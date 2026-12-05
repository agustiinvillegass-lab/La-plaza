"""Touchgrass - generador de personajes por piezas (estilo A: pixel doble, contorno tinta, 3 tonos).
Dibuja a 32x64 y exporta al doble (64x128). Uso: python3 personajes.py <carpeta_salida>"""
from PIL import Image, ImageDraw, ImageOps
import os, sys
W,HC=32,64
def H(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)
def mix(a,b,t): return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))+(255,)
INK=H('0b0e1a'); WHITE=H('eef0f7'); CORAL=H('ff8e72'); LUZ=H('ffe9a8'); CLEAR=(0,0,0,0)
def tone(hx,sh=.36,hi=.32): b=H(hx); return (b,mix(b,INK,sh),mix(b,H('ffffff'),hi))
SKINS={1:('f2c9a0','cf9a78'),2:('d9a273','b07a52'),3:('a86f4a','84523a'),4:('6e4530','4f2f22')}
HAIRCOL={'negro':'25223a','castano':'4a3230','cobrizo':'a4532c','rubio':'d2a650','gris':'9aa2bd','rosado':'e0567a'}
BODY={'delgado':(10,22,5,10),'medio':(9,23,5,10),'ancho':(7,25,6,9)}   # torso x0,x1, ancho pierna, x pierna trasera
POSES=[('quieto',{}),('camina-1',dict(lf=(2,0),lb=(-1,1),ab=1,af=-1)),('camina-2',dict(dy=-1,lb=(0,2))),
       ('camina-3',dict(lf=(-1,1),lb=(2,0),ab=-1,af=1)),('camina-4',dict(dy=-1,lf=(0,2))),
       ('saluda-1',dict(wave=0)),('saluda-2',dict(wave=1)),('sentado',dict(sit=True,dy=7))]
VIEWS=['frente','espalda']
TOPS={'polera-btc':('f08a2e','corta'),'polera-tg':('47916a','corta'),
      'poleron':('2bb3a3','larga'),'chaqueta':('e0567a','larga'),'camisa':('5aa9ff','larga'),'chaleco':('e8a33d','larga')}
PRINTS={'btc':('BTC','eef0f7'),'tg':('','ffe9a8')}
BOTTOMS={'jeans':('41609e','eef0f7'),'negro':('2b3050','8a5a3c'),'short':('a8845c','ff8e72'),'falda':('7a4fb0','eef0f7')}
ACCS=['gorro','lentes','mochila','audifonos']
HAIRS=['corto','melena','largo','afro','tomate','rapado']
FONT={'B':'110101110101110','T':'111010010010010','C':'011100100100011','E':'111100110100111','H':'101101111101101',
      'X':'101101010101101','L':'100100100100111','M':'101111111101101'}

def geo(bt,p,view):
    tx0,tx1,lw,bx=BODY[bt]; dy=p.get('dy',0); g=dict(dy=dy,tx0=tx0,tx1=tx1)
    g['torso']=(tx0,27+dy,tx1,45+dy); ab,af=p.get('ab',0),p.get('af',0)
    g['armB']=(tx0-2+ab,29+dy,tx0+ab,41+dy); g['handB']=(tx0-2+ab,42+dy,tx0+ab,44+dy)
    if 'wave' in p:
        w=p['wave']; g['armUp']=(tx1-1,28+dy,tx1+3,32+dy); g['armF']=(tx1+1+w,18+dy,tx1+4+w,30+dy); g['handF']=(tx1+1+w,14+dy,tx1+4+w,17+dy)
    else:
        g['armF']=(tx1-1+af,29+dy,tx1+2+af,41+dy); g['handF']=(tx1-1+af,42+dy,tx1+2+af,44+dy)
    if p.get('sit'):
        if view=='frente':
            g['thighB']=(bx+2,49,22,53); g['shinB']=(19,54,22,57); g['shoeB']=(19,58,24,60)
            g['thighF']=(15,50,26,54); g['shinF']=(23,55,26,57); g['shoeF']=(23,58,29,60)
        else:
            g['thighB']=(bx,50,bx+lw-1,53); g['thighF']=(17,50,17+lw-1,53); g['shinB']=(bx,54,bx+lw-1,56); g['shinF']=(17,54,17+lw-1,56)
            g['shoeB']=(bx,57,bx+lw-1,58); g['shoeF']=(17,57,17+lw-1,58)
    else:
        dx,l=p.get('lb',(0,0)); g['legB']=(bx+dx,44,bx+dx+lw-1,57-l)
        fx,fl=p.get('lf',(0,0)); g['legF']=(17+fx,44,17+fx+lw-1,57-fl)
        if view=='frente': g['shoeB']=(bx+dx-1,58-l,bx+dx+lw,60-l); g['shoeF']=(17+fx,58-fl,17+fx+lw+2,60-fl)
        else: g['shoeB']=(bx+dx-1,58-l,bx+dx+lw-1,60-l); g['shoeF']=(17+fx-1,58-fl,17+fx+lw-1,60-fl)
    return g
def new(): im=Image.new('RGBA',(W,HC)); return im,ImageDraw.Draw(im)
def srect(d,box,c,frac=.34,rim=False):
    x0,y0,x1,y1=box; d.rectangle(box,fill=c[0]); k=max(1,round((x1-x0+1)*frac)); d.rectangle((x0,y0,x0+k-1,y1),fill=c[1])
    if rim: d.rectangle((x1,y0,x1,y1),fill=c[2])

def L_body(view,bt,p,skin):
    s,ss=H(SKINS[skin][0]),H(SKINS[skin][1]); c=(s,ss,mix(s,LUZ,.5)); im,d=new(); g=geo(bt,p,view); dy=g['dy']
    for k in ('legB','thighB','shinB','shoeB'):
        if k in g: d.rectangle(g[k],fill=ss)
    for k in ('legF','thighF','shinF','shoeF'):
        if k in g: srect(d,g[k],c,.25)
    d.rectangle(g['armB'],fill=ss); d.rectangle(g['handB'],fill=ss)
    srect(d,g['torso'],c); x0,y0,x1,y1=g['torso']; d.point([(x0,y0),(x1,y0)],fill=CLEAR)
    if 'armUp' in g: d.rectangle(g['armUp'],fill=s)
    srect(d,g['armF'],c,.25,True); d.rectangle(g['handF'],fill=s)
    d.rectangle((14,23+dy,18,27+dy),fill=ss)
    if view=='frente':
        d.ellipse((9,8+dy,26,25+dy),fill=s); d.rectangle((10,21+dy,12,23+dy),fill=ss)
        d.rectangle((16,15+dy,17,17+dy),fill=INK); d.rectangle((22,15+dy,23,17+dy),fill=INK)
        d.point([(16,15+dy),(22,15+dy)],fill=WHITE); d.rectangle((18,21+dy,21,21+dy),fill=ss)
        d.point([(14,19+dy),(24,19+dy)],fill=mix(s,CORAL,.45))
        for y in range(12+dy,22+dy):
            if im.getpixel((25,y))[3]: im.putpixel((25,y),c[2])
    else:
        d.ellipse((7,8+dy,25,25+dy),fill=s); d.rectangle((8,14+dy,9,20+dy),fill=ss); d.rectangle((6,15+dy,7,18+dy),fill=ss)
    return im

def L_bottom(view,bt,p,kind):
    col,shoe=BOTTOMS[kind]; c=tone(col); sc=tone(shoe); im,d=new(); g=geo(bt,p,view); tx0,tx1=g['tx0'],g['tx1']
    def leg(k,dark):
        if k not in g: return
        x0,y0,x1,y1=g[k]
        if kind=='falda': return
        if kind=='short':
            if k.startswith('shin'): return
            y1=min(y1,50)
        if dark: d.rectangle((x0,y0,x1,y1),fill=c[1])
        else: srect(d,(x0,y0,x1,y1),c,.25)
    for k in ('legB','thighB','shinB'): leg(k,True)
    if 'shoeB' in g: d.rectangle(g['shoeB'],fill=sc[1])
    for k in ('legF','thighF','shinF'): leg(k,False)
    if 'shoeF' in g:
        x0,y0,x1,y1=g['shoeF']; d.rectangle(g['shoeF'],fill=sc[0]); d.rectangle((x0,y1,x1,y1),fill=sc[1])
    if kind=='falda':
        if p.get('sit'):
            box=(12,48,26,55) if view=='frente' else (tx0-1,48,tx1+1,54); srect(d,box,c)
        else:
            d.polygon([(tx0,44),(tx1,44),(tx1+1,53),(tx0-1,53)],fill=c[0]); d.polygon([(tx0,44),(tx0+4,44),(tx0+3,53),(tx0-1,53)],fill=c[1])
            d.line((tx0-1,53,tx1+1,53),fill=c[1])
    elif not p.get('sit'):
        d.rectangle((tx0+1,44,tx1-1,45),fill=c[1])
    if kind=='negro' and 'legF' in g:
        x0,y0,x1,y1=g['legF']; d.rectangle((x1-1,49,x1,51),fill=c[2])
    return im

def L_top(view,bt,p,kind):
    col,sl=TOPS[kind]; c=tone(col,.30 if kind=='polera-tg' else .36); im,d=new(); g=geo(bt,p,view); dy=g['dy']; tx0,tx1=g['tx0'],g['tx1']
    def sleeve(box,dark,rim=False):
        x0,y0,x1,y1=box
        if sl=='corta': y1=min(y1,y0+5)
        if dark: d.rectangle((x0,y0,x1,y1),fill=c[1])
        else: srect(d,(x0,y0,x1,y1),c,.25,rim)
    sleeve(g['armB'],True)
    x0,y0,x1,y1=g['torso']; srect(d,g['torso'],c,.34,True); d.point([(x0,y0),(x1,y0)],fill=CLEAR)
    fr=view=='frente'
    if kind.startswith('polera'):
        if fr: d.rectangle((14,y0,18,y0),fill=c[1])
    elif kind=='poleron':
        if fr:
            d.rectangle((12,25+dy,20,27+dy),fill=c[1]); d.rectangle((14,25+dy,18,26+dy),fill=CLEAR)
            d.rectangle((13,38+dy,20,42+dy),fill=c[1]); d.point([(15,29+dy),(15,30+dy),(18,29+dy),(18,30+dy)],fill=WHITE)
        else: d.rectangle((11,25+dy,21,32+dy),fill=c[1]); d.rectangle((12,25+dy,20,25+dy),fill=c[0])
    elif kind=='chaqueta':
        if fr:
            d.rectangle((15,y0,18,y1),fill=WHITE); d.rectangle((15,y0,15,y1),fill=mix(WHITE,INK,.25))
            d.point([(14,y0),(14,y0+1),(19,y0),(19,y0+1)],fill=c[2])
        else: d.rectangle((12,26+dy,20,27+dy),fill=c[2]); d.rectangle((16,30+dy,16,y1),fill=c[1])
    elif kind=='camisa':
        for yy in range(y0+3,y1,4): d.rectangle((x0,yy,x1,yy),fill=c[1])
        for xx in range(x0+3,x1,4): d.rectangle((xx,y0+1,xx,y1),fill=mix(c[0],c[1],.5))
        if fr:
            d.point([(14,y0),(15,y0+1),(18,y0),(17,y0+1)],fill=WHITE)
            for yy in range(y0+3,y1,3): d.point((16,yy),fill=WHITE)
    elif kind=='chaleco':
        for yy in range(y0+2,y1,4): d.rectangle((x0,yy,x1,yy+1),fill=c[2]); d.rectangle((x0,yy,x0+3,yy+1),fill=c[0])
        d.rectangle((x0,y1-1,x1,y1),fill=c[1])
        if fr: d.rectangle((13,y0,19,y0+1),fill=c[1])
    if 'armUp' in g: d.rectangle(g['armUp'],fill=c[0])
    if 'wave' in p:
        if sl=='larga': srect(d,g['armF'],c,.25,True)
    else: sleeve(g['armF'],False,True)
    return im

def L_print(view,p,kind,side='der'):
    im,d=new()
    if view!='frente': return im
    txt,col=PRINTS[kind]; dy=p.get('dy',0); x=11 if side=='der' else 10
    if kind=='tg':   # brizna de pasto: tres hojas sobre una línea de suelo
        ox=x+2; hoja=H(col); suelo=H('eef0f7')
        for px,py in [(1,2),(1,3),(1,4),(0,1),(3,0),(3,1),(3,2),(3,3),(3,4),(4,-1),(5,3),(5,4),(6,2)]: im.putpixel((ox+px,33+dy+py),hoja)
        for px in range(0,7): im.putpixel((ox+px,38+dy),suelo)
        return im
    for ch in txt:
        for i,b in enumerate(FONT[ch]):
            if b=='1': im.putpixel((x+i%3,33+dy+i//3),H(col))
        x+=4
    return im

def L_hair(view,p,style,color):
    c=tone(HAIRCOL[color],.34,.26); b,s,h=c; im,d=new(); dy=p.get('dy',0); E=lambda box,f: d.ellipse((box[0],box[1]+dy,box[2],box[3]+dy),fill=f)
    R=lambda box,f: d.rectangle((box[0],box[1]+dy,box[2],box[3]+dy),fill=f)
    def tex(pts,f):
        for x,y in pts:
            if 0<=y+dy<HC and im.getpixel((x,y+dy))[3]: im.putpixel((x,y+dy),f)
    if view=='frente':
        if style=='melena': R((6,10,11,28),b); R((6,12,7,28),s); R((6,28,11,28),s)
        if style=='largo': R((5,10,11,38),b); R((5,12,6,38),s); R((5,38,11,38),s)
        if style=='afro': E((2,0,30,25),b)
        if style!='rapado': E((6,2,26,22),b)
        E((9,8,26,25),CLEAR)
        if style=='afro':
            E((3,0,29,13),b); R((5,11,10,22),b); R((27,10,29,17),b)
            tex([(8,5),(9,5),(17,3),(18,3),(25,7),(12,8)],h); tex([(4,14),(6,19),(8,16),(9,21),(28,14),(14,10),(23,10)],s)
        elif style=='rapado':
            E((7,2,25,13),b); E((9,9,26,25),CLEAR); R((8,10,9,15),b); R((11,4,17,4),h)
        else:
            E((7,1,25,12),b); R((9,12,11,18 if style in('corto','tomate') else 22),b); R((12,4,18,5),h)
            if style=='melena': R((25,12,26,23),s)
            if style=='largo': R((24,13,26,33),b); R((24,13,24,33),s)
            if style=='tomate': E((4,1,12,8),b); R((6,7,10,8),s); R((6,3,8,3),h)
            if style=='corto': R((19,11,24,12),b)
    else:
        if style=='afro':
            E((2,0,30,26),b); tex([(8,5),(9,5),(17,3),(18,3),(25,7),(12,9),(20,12)],h)
            tex([(4,15),(6,20),(10,22),(16,23),(22,22),(27,18),(9,14),(18,18)],s)
        elif style=='rapado': E((7,2,25,15),b); R((11,4,17,4),h); R((8,13,24,13),s)
        else:
            E((6,2,26,22),b); R((12,4,18,5),h)
            if style in('corto','tomate'): R((9,19,23,22),b); R((9,22,23,22),s)
            if style=='melena': R((6,12,26,28),b); R((6,28,26,28),s); R((6,12,7,28),s); d.point([(6,28+dy),(26,28+dy)],fill=CLEAR)
            if style=='largo':
                R((6,12,26,38),b); R((6,38,26,38),s); R((6,12,7,38),s); d.point([(6,38+dy),(26,38+dy)],fill=CLEAR)
                for x in (11,16,21): R((x,22,x,37),s)
            if style=='tomate': E((12,0,21,8),b); R((14,7,19,8),s); R((14,2,16,2),h)
    return im

def L_acc(view,bt,p,kind):
    im,d=new(); dy=p.get('dy',0); fr=view=='frente'
    if kind=='gorro':
        c=tone('8b6cf0'); d.ellipse((6,0+dy,26,18+dy),fill=c[0]); d.rectangle((0,13+dy,W,HC),fill=CLEAR)
        d.rectangle((6,6+dy,8,12+dy),fill=c[1]); d.rectangle((6,10+dy,26,12+dy),fill=c[2]); d.rectangle((6,10+dy,9,12+dy),fill=c[0])
    elif kind=='lentes' and fr:
        f=H('1d2236')
        for x0 in (15,21): d.rectangle((x0,13+dy,x0+4,19+dy),outline=f)
        d.point([(20,15+dy),(11,15+dy),(12,15+dy),(13,15+dy),(14,15+dy)],fill=f)
    elif kind=='mochila':
        c=tone('ffd166',.4)
        if fr:
            for x in (11,20): d.rectangle((x,27+dy,x+1,38+dy),fill=c[1])
        else:
            srect(d,(11,27+dy,21,43+dy),c,.28,True); d.rectangle((13,36+dy,19,41+dy),fill=c[1]); d.rectangle((14,37+dy,18,40+dy),fill=c[0])
            d.rectangle((14,26+dy,18,26+dy),fill=c[1]); d.rectangle((11,43+dy,21,43+dy),fill=c[1])
    elif kind=='audifonos':
        c=tone('ff8e72'); b=H('2f3650')
        d.ellipse((5,0+dy,27,24+dy),fill=b); d.ellipse((7,2+dy,25,24+dy),fill=CLEAR); d.rectangle((0,11+dy,W,HC),fill=CLEAR)
        d.rectangle((5,12+dy,8,19+dy),fill=c[1]); d.rectangle((6,13+dy,7,18+dy),fill=c[0])
        x=25 if fr else 24; d.rectangle((x,12+dy,x+3,19+dy),fill=c[0]); d.rectangle((x+3,13+dy,x+3,18+dy),fill=c[2])
    return im

def outline(layer,bodymask=None):
    src=layer.load(); out=layer.copy(); o=out.load(); bm=bodymask.load() if bodymask else None
    for y in range(HC):
        for x in range(W):
            if src[x,y][3]==0 and not (bm and bm[x,y][3]):
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    nx,ny=x+dx,y+dy
                    if 0<=nx<W and 0<=ny<HC and src[nx,ny][3]>0: o[x,y]=INK; break
    return out
def up(im,k=2): return im.resize((im.width*k,im.height*k),Image.NEAREST)

def layers(spec,view,p,side='der'):
    """Devuelve la lista ordenada de capas (ya con contorno) de un personaje."""
    bt=spec.get('cuerpo','medio'); raw=L_body(view,bt,p,spec['piel']); L=[('cuerpo',outline(raw))]
    def add(n,im,ol=True): L.append((n,outline(im,raw) if ol else im))
    add('inferior',L_bottom(view,bt,p,spec['inferior'])); add('superior',L_top(view,bt,p,spec['superior']))
    if spec['superior'].startswith('polera-'): add('estampado',L_print(view,p,spec['superior'][7:],side),False)
    accs=spec.get('accesorios',[])
    if 'mochila' in accs: add('mochila',L_acc(view,bt,p,'mochila'))
    if spec.get('pelo'): add('pelo',L_hair(view,p,spec['pelo'],spec.get('color','castano')))
    for a in accs:
        if a!='mochila': add(a,L_acc(view,bt,p,a))
    return L
def render(spec,view='frente',pose='quieto',side='der'):
    p=dict(POSES)[pose]; out=Image.new('RGBA',(W,HC))
    for n,im in layers(spec,view,p,'der'):
        if n=='estampado' and side=='izq': continue
        out.alpha_composite(im)
    if side=='izq':
        out=ImageOps.mirror(out)
        if spec['superior'].startswith('polera-'): out.alpha_composite(L_print(view,p,spec['superior'][7:],'izq'))
    return out
def sheet(fn):
    """Hoja de 8 columnas (cuadros) x 2 filas (frente, espalda), 512x256."""
    im=Image.new('RGBA',(W*8,HC*2))
    for r,v in enumerate(VIEWS):
        for c,(name,p) in enumerate(POSES): im.alpha_composite(fn(v,p),(c*W,r*HC))
    return up(im)

EJEMPLOS={
 'camila':dict(cuerpo='medio',piel=2,pelo='melena',color='castano',superior='polera-tg',inferior='jeans',accesorios=['lentes']),
 'diego':dict(cuerpo='ancho',piel=3,pelo='corto',color='negro',superior='poleron',inferior='negro',accesorios=['audifonos']),
 'valentina':dict(cuerpo='delgado',piel=4,pelo='afro',color='negro',superior='chaqueta',inferior='falda',accesorios=['mochila']),
 'matias':dict(cuerpo='medio',piel=1,pelo='corto',color='cobrizo',superior='polera-btc',inferior='short',accesorios=['gorro']),
}
def export(root):
    P=os.path.join(root,'piezas'); os.makedirs(P,exist_ok=True); n=0
    def body(bt): return lambda v,p: L_body(v,bt,p,2)
    for bt in BODY:
        for sk in SKINS: sheet(lambda v,p: outline(L_body(v,bt,p,sk))).save(f'{P}/cuerpo-{bt}-piel{sk}.png'); n+=1
        for k in TOPS: sheet(lambda v,p: outline(L_top(v,bt,p,k),L_body(v,bt,p,2))).save(f'{P}/superior-{k}-{bt}.png'); n+=1
        for k in BOTTOMS: sheet(lambda v,p: outline(L_bottom(v,bt,p,k),L_body(v,bt,p,2))).save(f'{P}/inferior-{k}-{bt}.png'); n+=1
    for st in HAIRS:
        for col in HAIRCOL: sheet(lambda v,p: outline(L_hair(v,p,st,col),L_body(v,'medio',p,2))).save(f'{P}/pelo-{st}-{col}.png'); n+=1
    for a in ACCS: sheet(lambda v,p: outline(L_acc(v,'medio',p,a),L_body(v,'medio',p,2))).save(f'{P}/accesorio-{a}.png'); n+=1
    for k in PRINTS:
        for side in ('der','izq'): sheet(lambda v,p: L_print(v,p,k,side)).save(f'{P}/estampado-{k}-{side}.png'); n+=1
    for name,spec in EJEMPLOS.items():
        D=os.path.join(root,name); os.makedirs(D,exist_ok=True)
        sheet(lambda v,p: render(spec,v,[k for k,q in POSES if q is p][0])).save(f'{D}/{name}-hoja.png'); n+=1
        for pose,_ in POSES:
            suf='' if pose=='quieto' else '-'+pose
            up(render(spec,'frente',pose)).save(f'{D}/{name}-frente{suf}.png'); up(render(spec,'espalda',pose)).save(f'{D}/{name}-espalda{suf}.png'); n+=2
            if spec['superior'].startswith('polera-'): up(render(spec,'frente',pose,'izq')).save(f'{D}/{name}-frente-izq{suf}.png'); n+=1
    return n
def pix(rows,pal,k=2):
    im=Image.new('RGBA',(len(rows[0]),len(rows)))
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch in pal: im.putpixel((x,y),pal[ch])
    return up(im,k)
def senales(root):
    S=os.path.join(root,'senales'); os.makedirs(S,exist_ok=True); pal={'#':INK,'o':CORAL,'w':WHITE,'g':H('9aa2bd'),'y':H('ffd166'),'b':H('2f3650')}
    pix(['..####......','.#oooo#.....','#oo##oo###..','#o#..#oooo#.','#o#.#oo##oo#','#oo##o#..#o#','.#oooo#..#o#','..###oo##oo#','.....#oooo#.','......####..'],pal).save(f'{S}/conectado.png')
    pix(['...######...','..#gggggg#.#','.#gg####g##.','#gg#wwww##g#','#g#ww####wg#','#gg###ww#gg#','.##g####gg#.','#.#gggggg#..','...######...'],pal).save(f'{S}/no-visible.png')
    g=Image.new('RGBA',(48,22)); d=ImageDraw.Draw(g); d.rounded_rectangle((0,0,47,16),4,fill=WHITE,outline=INK)
    d.polygon([(10,16),(16,16),(9,21)],fill=WHITE); d.line((10,16,9,21),fill=INK); d.line((16,16,9,21),fill=INK); d.line((11,16,15,16),fill=WHITE)
    d.rectangle((1,14,46,15),fill=H('c9cede')); d.point([(1,14),(46,14)],fill=WHITE); up(g).save(f'{S}/globo.png')
    sh=Image.new('RGBA',(W,HC)); ImageDraw.Draw(sh).ellipse((5,56,27,63),fill=INK[:3]+(120,)); up(sh).save(f'{S}/sombra.png')
    def anon(v,p):
        m=L_body(v,'medio',p,2); m.alpha_composite(L_hair(v,p,'corto','negro')); a=Image.new('RGBA',(W,HC),H('2f3650')); a.putalpha(m.getchannel('A'))
        d=ImageDraw.Draw(a); px=a.load()
        for y in range(HC):
            for x in range(W):
                if px[x,y][3] and (x+y)%2==0: px[x,y]=H('3d4878')
        return outline(a)
    sheet(anon).save(f'{S}/anonimo-hoja.png'); up(anon('frente',{})).save(f'{S}/anonimo-frente.png'); up(anon('espalda',{})).save(f'{S}/anonimo-espalda.png')
    return 7
if __name__=='__main__': print(export(sys.argv[1])+senales(sys.argv[1]),'archivos')
