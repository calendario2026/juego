"""Genera el pixel art original PROVISIONAL en src/assets. Uso: python3 tools/generar_graficos.py
Spritesheet: fotograma 24x32, 4 columnas (quieto, paso A, quieto, paso B),
4 filas (abajo, izquierda, derecha, arriba)."""
from PIL import Image, ImageDraw
import random, os
OUT=os.path.join(os.path.dirname(__file__),'..','src','assets'); os.makedirs(OUT,exist_ok=True)
OL=(45,30,44,255)
def img(w,h): return Image.new('RGBA',(w,h),(0,0,0,0))
def shade(c,f): return tuple(max(0,min(255,int(v*f))) for v in c[:3])+(255,)
def outline(im):
    src=im.copy(); p=src.load(); q=im.load(); w,h=im.size
    for y in range(h):
        for x in range(w):
            if p[x,y][3]==0:
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    a,b=x+dx,y+dy
                    if 0<=a<w and 0<=b<h and p[a,b][3]: q[x,y]=OL; break
    return im
def frame(c,d,step):
    im=img(24,32); g=ImageDraw.Draw(im)
    def R(x0,y0,x1,y1,col): g.rectangle([x0,y0,x1,y1],fill=col)
    skin,hair,top,pant,shoe=[c[k] for k in ('skin','hair','top','pant','shoe')]
    b=1 if step else 0; long=c.get('long',False); side=d in('left','right')
    # piernas
    if side:
        if step==0: R(10,25,13,28,pant); R(9,29,13,30,shoe)
        else:
            R(8,25,10,27,shade(pant,.8)); R(7,28,10,29,shade(shoe,.8)); R(13,25,15,28,pant); R(13,29,16,30,shoe)
    else:
        l=2 if step==1 else 0; r=2 if step==2 else 0
        R(8,25,11,28-l,pant); R(8,29-l,11,30-l,shoe); R(12,25,15,28-r,pant); R(12,29-r,15,30-r,shoe)
    # torso y brazos
    if side:
        R(8,18+b,15,25,top); R(8,24,15,25,shade(top,.8))
        ax=11+(2 if step==1 else -2 if step==2 else 0)
        R(ax,19+b,ax+2,23+b,shade(top,.85)); R(ax,24+b,ax+2,24+b,skin)
    else:
        R(7,18+b,16,25,top); R(7,24,16,25,shade(top,.8))
        for x,s in ((5,1 if step==1 else 0),(17,1 if step==2 else 0)):
            R(x,19+b,x+1,23+b-s,shade(top,.9)); R(x,24+b-s,x+1,25+b-s,skin)
        if d=='down': R(10,18+b,13,19+b,shade(top,1.3))
    # cabeza
    g.rounded_rectangle([5,4+b,18,18+b],radius=5,fill=skin)
    hd=shade(hair,.75); hl=shade(hair,1.35)
    if d=='down':
        g.rounded_rectangle([4,2+b,19,10+b],radius=5,fill=hair); R(5,9+b,7,11+b,hair); R(16,9+b,18,11+b,hair); R(12,10+b,15,10+b,hair)
        R(4,7+b,5,(21 if long else 12)+b,hair); R(18,7+b,19,(21 if long else 12)+b,hair)
        if long: R(3,13+b,4,20+b,hd); R(19,13+b,20,20+b,hd)
        R(8,12+b,9,14+b,OL); R(14,12+b,15,14+b,OL); R(8,12+b,8,12+b,(255,255,255,255)); R(14,12+b,14,12+b,(255,255,255,255))
        R(6,15+b,7,15+b,(240,140,135,255)); R(16,15+b,17,15+b,(240,140,135,255)); R(11,16+b,12,16+b,shade(skin,.65))
        R(8,4+b,12,4+b,hl); R(7,5+b,8,5+b,hl)
    elif d=='up':
        g.rounded_rectangle([4,2+b,19,17+b],radius=6,fill=hair)
        if long: g.rounded_rectangle([4,9+b,19,23+b],radius=4,fill=hair); R(7,20+b,7,22+b,hd); R(15,19+b,15,22+b,hd)
        R(12,7+b,12,15+b,hd); R(7,5+b,11,5+b,hl)
    else: # mira a la izquierda; la derecha se obtiene reflejando
        g.rounded_rectangle([4,2+b,19,10+b],radius=5,fill=hair); R(11,8+b,19,15+b,hair); R(5,9+b,7,10+b,hair)
        if long: g.rounded_rectangle([12,10+b,19,23+b],radius=3,fill=hair); R(16,15+b,16,21+b,hd)
        R(7,12+b,8,14+b,OL); R(7,12+b,7,12+b,(255,255,255,255)); R(8,15+b,9,15+b,(240,140,135,255)); R(11,12+b,12,14+b,shade(skin,.85))
        R(7,4+b,12,4+b,hl)
    if c.get('bow') and d!='up': R(15,3+b,18,5+b,c['bow']); R(16,4+b,17,4+b,shade(c['bow'],.7))
    outline(im)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if d=='right' else im
def C(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)
chars={
 'protagonista':dict(skin=C('f6c9a4'),hair=C('6b3f2a'),top=C('c9486a'),pant=C('45507a'),shoe=C('efe6dc'),long=True,bow=C('ffd35c')),
 'vecina':dict(skin=C('eab68f'),hair=C('b9b4bd'),top=C('5f8f6b'),pant=C('6a4b5c'),shoe=C('4a3428'),long=False),
 'guia':dict(skin=C('f0bf98'),hair=C('a2542c'),top=C('e0a83c'),pant=C('3f5a50'),shoe=C('4a3428'),long=True),
 'estudiante':dict(skin=C('c98e6a'),hair=C('1f1c26'),top=C('8d6bb0'),pant=C('39455c'),shoe=C('e8e2d8'),long=False),
 'vecino':dict(skin=C('d99f77'),hair=C('2b2530'),top=C('4a7fc1'),pant=C('5a4a3c'),shoe=C('2e2a30'),long=False),
}
for n,c in chars.items():
    s=img(96,128)
    for r,d in enumerate(['down','left','right','up']):
        for i,st in enumerate([0,1,0,2]): s.paste(frame(c,d,st),(i*24,r*32))
    s.save(f'{OUT}/{n}.png')

# ---------- baldosas 16x16 (el orden coincide con TILES en src/systems/tiles.js)
random.seed(7)
def noise(base,var,n):
    im=Image.new('RGBA',(16,16),C(base)); g=ImageDraw.Draw(im)
    for _ in range(n): g.point((random.randrange(16),random.randrange(16)),fill=C(random.choice(var)))
    return im,g
tiles=[]
im,g=noise('7cc25a',['8fd16a','6aae4e'],28); tiles.append(im) #0 hierba
im,g=noise('7cc25a',['8fd16a','6aae4e'],20)
for x,y,c in ((4,4,'fff3f6'),(11,9,'ffd35c'),(5,12,'f08ab0')):
    g.point([(x-1,y),(x+1,y),(x,y-1),(x,y+1)],fill=C(c)); g.point((x,y),fill=C('e9a23b'))
tiles.append(im) #1 flores
def blocks(base,line,hi,w,h):
    im=Image.new('RGBA',(16,16),C(line)); g=ImageDraw.Draw(im)
    for r,y in enumerate(range(0,16,h)):
        off=(w//2)*(r%2)
        for x in range(-off,16,w):
            col=shade(C(base),random.choice([.96,1,1.04]))
            g.rectangle([x,y,x+w-2,y+h-2],fill=col); g.line([x,y,x+w-2,y],fill=C(hi))
    return im
tiles.append(blocks('d9bd8c','b79a6e','e8d2a6',8,8)) #2 empedrado
tiles.append(blocks('e6d3ae','c4ad86','f4e6c8',16,8)) #3 losa de plaza
tiles.append(blocks('bd8654','a8734a','c9955f',32,4)) #4 madera
w=Image.new('RGBA',(16,16),C('f2dcc2')); g=ImageDraw.Draw(w)
for x in range(2,16,5): g.line([x,0,x,11],fill=C('e8c9aa'))
g.rectangle([0,12,15,15],fill=C('9c6a49')); g.line([0,12,15,12],fill=C('c79470')); tiles.append(w) #5 pared
im=Image.new('RGBA',(16,16),C('3a2536')); tiles.append(im) #6 vacío
im=Image.new('RGBA',(16,16),C('b5485c')); g=ImageDraw.Draw(im)
g.rectangle([1,1,14,14],outline=C('f0c27a')); g.point([(8,5),(8,11),(5,8),(11,8),(8,8)],fill=C('f0c27a')); tiles.append(im) #7 alfombra
im,g=noise('5f9e4a',['6fb356','4f8a40'],40); g.line([0,15,15,15],fill=C('44753a')); tiles.append(im) #8 seto
import sys; sys.path.insert(0,os.path.dirname(__file__)); import baeza_graficos
tiles+=baeza_graficos.baldosas()
sheet=img(16*len(tiles),16)
for i,t in enumerate(tiles): sheet.paste(t,(i*16,0))
sheet.save(f'{OUT}/baldosas.png')

# ---------- objetos
def new(w,h):
    im=img(w,h); return im,ImageDraw.Draw(im)
def save(n,im,o=True): (outline(im) if o else im).save(f'{OUT}/{n}.png')
def R(g,a,b,c,d,col): g.rectangle([a,b,c,d],fill=C(col))
im,g=new(32,44); R(g,13,30,18,42,'8a5a36'); R(g,13,30,14,42,'6e4429')
for x,y,r,c in ((16,19,14,'3f8a4a'),(11,16,9,'4f9e52'),(20,13,9,'5cae58'),(14,9,7,'74c264')):
    g.ellipse([x-r,y-r,x+r,y+r],fill=C(c))
for _ in range(26): R(g,*(lambda x,y:(x,y,x+1,y))(random.randrange(7,23),random.randrange(5,26)),'8ad274')
save('arbol',im)
im,g=new(16,18); R(g,7,10,8,16,'6e4429'); R(g,2,2,13,11,'c9945c'); R(g,4,4,11,4,'6e4429'); R(g,4,7,10,7,'6e4429'); save('cartel',im)
im,g=new(30,40); R(g,2,2,27,12,'8a5a36'); R(g,2,10,27,37,'f4efe8'); R(g,5,12,24,18,'ffffff'); R(g,2,21,27,35,'d86a86'); R(g,2,21,27,23,'f09ab0'); save('cama',im)
im,g=new(32,36); R(g,1,1,30,34,'7a4a34')
for y in (4,14,24):
    R(g,3,y,28,y+8,'4a2c22'); x=4
    while x<27:
        w_=random.choice([2,3]); R(g,x,y+random.choice([0,1,2]),x+w_-1,y+8,random.choice(['c9486a','4a7fc1','e0a83c','5f8f6b','8d6bb0'])); x+=w_+1
save('estanteria',im)
im,g=new(32,24); R(g,1,3,30,15,'c58c58'); R(g,1,3,30,5,'dba670'); R(g,4,16,6,22,'7a4a34'); R(g,25,16,27,22,'7a4a34'); R(g,8,6,15,11,'f6efe4'); R(g,19,5,23,10,'6cc3dd'); save('mesa',im)
im,g=new(16,26); R(g,4,16,11,24,'c06a45'); R(g,3,15,12,17,'d98a60')
for x,y in ((8,6),(4,10),(12,10),(7,12),(10,9)): g.ellipse([x-3,y-4,x+3,y+3],fill=C('4f9e52'))
save('planta',im)
im,g=new(16,22); R(g,1,0,14,21,'6e3f2c'); R(g,3,2,12,9,'8a5238'); R(g,3,12,12,19,'8a5238'); R(g,11,11,12,12,'f3cf65'); save('puerta',im)
baeza_graficos.generar(OUT,outline)
