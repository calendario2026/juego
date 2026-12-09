"""Monumentos de Baeza en pixel art original (interpretación, no calco). Lo ejecuta generar_graficos.py."""
from PIL import Image, ImageDraw
import random
random.seed(1539)
def C(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))+(255,)
ORO,ORO_L,ORO_S,ORO_D='dcb676','efd29a','bd9459','8f6c42'
CAL,TEJA,TEJA_D,HIERRO,HUECO,VIDRIO='f6efdf','bb6244','8e432f','35303c','5a382c','8fc4d6'

class L:
    def __init__(s,w,h): s.w,s.h=w,h; s.im=Image.new('RGBA',(w,h),(0,0,0,0)); s.g=ImageDraw.Draw(s.im)
    def r(s,a,b,c,d,col): s.g.rectangle([a,b,c,d],fill=C(col))
    def poli(s,p,col): s.g.polygon(p,fill=C(col))
    def el(s,a,b,c,d,col): s.g.ellipse([a,b,c,d],fill=C(col))
    def sillar(s,a,b,c,d):
        s.r(a,b,c,d,ORO)
        for k,y in enumerate(range(b,d,6)):
            s.r(a,y,c,y,ORO_S)
            for x in range(a+(k%2)*6,c,13): s.r(x,y,x,min(y+5,d),ORO_S)
        for _ in range((c-a)*(d-b)//45): x,y=random.randint(a,c),random.randint(b,d); s.r(x,y,x,y,random.choice([ORO_L,ORO_S]))
    def cornisa(s,a,y,c): s.r(a,y,c,y+1,ORO_L); s.r(a,y+2,c,y+3,ORO_S); s.r(a,y+4,c,y+4,ORO_D)
    def arco(s,cx,y,ancho,fondo,col=HUECO,marco=ORO_L,g=2):
        m=ancho//2
        for e,k in ((g,marco),(0,col)):
            s.g.pieslice([cx-m-e,y-e,cx+m+e,y+ancho+e],180,360,fill=C(k)); s.r(cx-m-e,y+m,cx+m+e,fondo,k)
    def puerta(s,cx,y,ancho):
        s.arco(cx,y,ancho,s.h-2,'6a3f2a',g=3); s.r(cx,y+3,cx,s.h-2,'432418')
        for yy in range(y+ancho//2+2,s.h-4,5):
            for xx in range(cx-ancho//2+3,cx+ancho//2-1,5): s.r(xx,yy,xx,yy,'c79a55')
    def reja(s,x,y,w=10,h=14):
        s.r(x-2,y-2,x+w+1,y+h+1,ORO_L); s.r(x,y,x+w-1,y+h-1,VIDRIO); s.r(x,y,x+2,y+3,'e0f2f6')
        for xx in range(x+1,x+w,3): s.r(xx,y,xx,y+h-1,HIERRO)
        s.r(x,y+h//2,x+w-1,y+h//2,HIERRO)
    def balcon(s,x,y,flores=True):
        s.r(x-2,y-3,x+11,y+16,ORO_L); s.poli([(x-3,y-3),(x+4,y-8),(x+12,y-3)],ORO_S)
        s.r(x,y,x+9,y+15,'6a3f2a'); s.r(x+1,y+1,x+3,y+9,VIDRIO); s.r(x+6,y+1,x+8,y+9,VIDRIO)
        s.r(x-4,y+10,x+13,y+10,HIERRO); s.r(x-4,y+16,x+13,y+17,HIERRO)
        for xx in range(x-4,x+14,3): s.r(xx,y+10,xx,y+16,HIERRO)
        if flores:
            for xx in (x-3,x+10): s.r(xx,y+13,xx+2,y+15,'4f8f46'); s.r(xx,y+12,xx+1,y+13,'d94a55')
    def escudo(s,x,y): s.r(x,y,x+8,y+7,ORO_D); s.poli([(x,y+8),(x+8,y+8),(x+4,y+12)],ORO_D); s.r(x+2,y+2,x+6,y+7,ORO_L); s.r(x+4,y+2,x+4,y+9,'a8493e'); s.r(x+2,y-3,x+6,y-1,ORO_S)
    def pinaculo(s,x,y,h=10): s.r(x-1,y-h+4,x+1,y,ORO_S); s.poli([(x-3,y-h+4),(x,y-h-2),(x+3,y-h+4)],ORO_L); s.r(x,y-h-4,x,y-h-2,ORO_D)
    def tejado(s,a,y,c,alto):
        s.poli([(a,y+alto),(a+7,y),(c-7,y),(c,y+alto)],TEJA)
        for x in range(a+5,c-3,4): s.r(x,y+2,x,y+alto-1,TEJA_D)
        s.r(a+7,y,c-7,y+1,'d98a63'); s.r(a,y+alto,c,y+alto+1,TEJA_D)
    def guardar(s,n,out,outline): outline(s.im).save(f'{out}/{n}.png')

def generar(out,outline):
    def fin(l,n): l.guardar(n,out,outline)
    # casas andaluzas: zócalo de piedra, portada dorada, rejas y balcones
    def casa(n,w,cx,muro,balcones,rejas):
        l=L(w,80); l.r(2,20,w-3,78,muro); l.tejado(1,5,w-2,16); l.r(2,70,w-3,78,ORO_S); l.r(2,70,w-3,70,ORO_L)
        for x in balcones: l.balcon(x,30)
        for x in rejas: l.reja(x,51,9,13)
        l.sillar(cx-12,46,cx+11,78); l.cornisa(cx-14,43,cx+13); l.puerta(cx,52,14); fin(l,n)
    casa('casa_ella',80,40,CAL,[12,35,58],[10,61]); casa('casa_a',64,24,'efe0bd',[12,42],[45]); casa('casa_b',80,56,CAL,[12,52],[12,28]); casa('casa_c',64,40,'e9d3a8',[12,40],[12])
    # soportales
    l=L(96,80); l.r(2,18,93,78,CAL); l.tejado(1,4,94,15)
    for x in (12,34,56,78): l.balcon(x-2,29,x%3==0)
    l.cornisa(2,49,93); l.sillar(2,53,93,78)
    for cx in (17,48,79): l.arco(cx,56,23,78,'6e5041'); l.r(cx-5,66,cx+5,78,'4a3029')
    fin(l,'soportales')
    # Ayuntamiento: fachada plateresca, cuatro balcones y alero profundo
    l=L(144,96); l.sillar(2,18,141,94); l.r(0,10,143,16,'7a4a30'); l.r(0,17,143,19,'4e2f22')
    for x in range(2,142,6): l.r(x,15,x+2,19,'9c6a45')
    l.tejado(1,1,142,8)
    for x in (13,41,93,121): l.balcon(x,34,False); l.pinaculo(x-5,45,12); l.pinaculo(x+15,45,12)
    l.escudo(27,24); l.escudo(68,26); l.escudo(107,24); l.cornisa(2,56,141)
    for x in (16,118): l.reja(x,68,11,16)
    l.r(55,60,88,94,ORO_L); l.puerta(72,66,20); l.r(66,45,78,50,'a8493e'); fin(l,'ayuntamiento')
    # Antigua Universidad
    l=L(112,88); l.sillar(2,16,109,86); l.tejado(1,2,110,13); l.cornisa(2,17,109)
    for x in (13,35,69,91): l.reja(x,28,9,13)
    for x in (13,27,76,91): l.reja(x,56,9,16)
    l.escudo(52,27); l.r(40,48,71,86,ORO_L); l.cornisa(38,46,73); l.puerta(56,56,18); fin(l,'universidad')
    # Seminario de San Felipe Neri, con vítores rojos
    l=L(160,88); l.sillar(2,14,157,86); l.cornisa(0,10,159); 
    for x in range(8,160,18): l.pinaculo(x,9,5)
    for x in (14,40,66,106,134): l.balcon(x,25,False)
    for x in (16,134): l.reja(x,59,10,15)
    for x0,y0 in ((34,52),(52,66),(112,53),(115,70),(34,72),(144,50),(5,50)):
        l.r(x0,y0,x0,y0+9,'a3402f'); l.r(x0,y0,x0+5,y0,'a3402f')
        for k in range(14): x=x0+2+random.randrange(11); y=y0+2+random.randrange(8); l.r(x,y,x+random.choice([0,1,2]),y+random.choice([0,1]),'a3402f')
    l.r(72,46,104,86,ORO_L); l.cornisa(70,44,106); l.escudo(84,30); l.puerta(88,53,20); fin(l,'seminario')
    # Palacio de Jabalquinto: puntas de diamante, contrafuertes cilíndricos y galería
    l=L(144,104); l.sillar(2,12,141,102); l.tejado(1,0,142,10)
    for x in range(16,130,13): l.arco(x+4,16,8,31)
    l.cornisa(2,32,141)
    for y in range(40,98,9):
        for x in range(18+((y//9)%2)*5,128,11):
            l.poli([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],ORO_L); l.poli([(x,y+3),(x+3,y),(x,y)],ORO_D)
    for x in (26,104): l.balcon(x,48,False)
    for x in (3,128):
        l.r(x,34,x+12,102,ORO); l.r(x,34,x+3,102,ORO_L); l.r(x+10,34,x+12,102,ORO_S)
        for k,y in enumerate((36,40,44)): l.r(x-1+k,y,x+13-k,y+2,ORO_D if k%2 else ORO_L)
        l.pinaculo(x+6,33,14)
    l.r(55,52,88,102,ORO_L); l.poli([(52,62),(72,38),(92,62)],ORO_S); l.poli([(57,62),(72,44),(87,62)],ORO_L); l.escudo(68,48)
    l.pinaculo(54,62,16); l.pinaculo(90,62,16); l.puerta(72,70,22); fin(l,'jabalquinto')
    # Catedral de la Natividad: portada renacentista, contrafuertes y torre
    l=L(208,148)
    l.sillar(4,58,171,146); l.poli([(4,58),(40,44),(136,44),(171,58)],ORO_S); l.cornisa(2,56,173)
    for x in range(10,172,20): l.pinaculo(x,55,9)
    l.sillar(60,26,148,60); l.poli([(60,27),(104,7),(148,27)],ORO); l.cornisa(60,27,148); l.g.line([(60,26),(104,6),(148,26)],fill=C(ORO_L),width=3); l.r(103,0,105,9,HIERRO); l.r(100,2,108,3,HIERRO)
    l.el(90,32,118,60,ORO_L); l.el(93,35,115,57,'55446e')
    for a,b in ((104,35),(104,57),(93,46),(115,46),(96,38),(112,54),(96,54),(112,38)): l.g.line([(104,46),(a,b)],fill=C(ORO_L))
    l.el(100,42,108,50,'f0b84c')
    for x in (4,34,64,138,166): l.r(x,60,x+7,146,ORO_L); l.r(x+5,60,x+7,146,ORO_S); l.pinaculo(x+3,59,13)
    for x in (22,52,156): l.arco(x,80,10,108,'55446e'); l.r(x,82,x,108,'f0b84c')
    l.r(74,70,134,146,ORO_L); l.cornisa(72,66,136); l.cornisa(74,98,134)
    for x in (77,86,119,128): l.r(x,72,x+3,97,ORO_S); l.r(x,103,x+3,146,ORO_S); l.r(x,103,x,146,'fff0c8')
    l.arco(104,74,16,97,ORO_D); l.r(101,82,107,96,ORO_L); l.el(101,76,107,82,ORO_L); l.puerta(104,106,28)
    l.sillar(172,24,204,146); l.cornisa(170,52,206); l.cornisa(170,90,206); l.cornisa(170,22,206)
    for x in (182,195): l.arco(x,31,8,50)
    l.el(182,60,196,74,ORO_L); l.el(184,62,194,72,'f6efdf'); l.r(189,64,189,67,HIERRO); l.r(189,67,192,67,HIERRO)
    l.reja(183,104,10,16); l.sillar(178,10,198,22); l.el(178,2,198,20,TEJA); l.r(178,12,198,22,ORO_L); l.arco(188,13,6,21); l.r(187,0,189,3,HIERRO)
    fin(l,'catedral')
    l=L(48,128); l.sillar(6,28,41,126); l.cornisa(3,26,44); l.cornisa(4,92,43); l.sillar(10,10,37,26); l.cornisa(8,8,39)
    for x in (17,30): l.arco(x,13,6,25)
    l.poli([(12,8),(24,0),(35,8)],TEJA); l.el(14,36,33,55,ORO_D); l.el(16,38,31,53,'fbf6e8'); l.r(23,40,24,46,HIERRO); l.r(23,45,28,46,HIERRO)
    l.reja(19,66,9,12); l.arco(24,104,14,126,'6a3f2a'); fin(l,'torre')
    # Casa del Pópulo
    l=L(112,80); l.sillar(2,14,109,78); l.tejado(1,2,110,11); l.cornisa(2,40,109)
    for x in (13,38,64,90): l.balcon(x,22,False)
    for cx in (16,38,76,96): l.arco(cx,52,12,78,'5a382c')
    l.escudo(52,43); l.puerta(56,56,14); fin(l,'casa_populo')
    # Puerta de Jaén y Arco de Villalar
    l=L(112,88); l.sillar(2,22,109,86)
    for x in range(2,108,14): l.sillar(x,12,x+8,22)
    l.cornisa(2,24,109); l.arco(31,38,34,86,'3b2a36',g=4); l.arco(82,48,28,86,'3b2a36',g=4); l.escudo(52,30); l.escudo(78,30)
    l.r(55,28,57,86,ORO_S); fin(l,'puerta_jaen')
    # Fuente de los Leones, con la figura sobre la columna
    l=L(48,56); l.el(1,36,46,55,ORO_S); l.el(4,38,43,50,'74bfd2'); l.r(21,22,26,45,ORO_L); l.r(19,20,28,22,ORO)
    l.el(21,3,26,8,ORO_L); l.poli([(19,20),(21,9),(26,9),(28,20)],ORO); l.r(27,8,28,14,ORO_L)
    for x in (3,35,11,27):
        y=34 if x in (3,35) else 43
        l.r(x,y,x+9,y+6,'b9ab95'); l.el(x+1,y-4,x+8,y+3,'cfc2aa'); l.r(x+3,y-1,x+3,y-1,HIERRO); l.r(x+6,y-1,x+6,y-1,HIERRO); l.r(x+4,y+2,x+5,y+5,'d8f6fb')
    fin(l,'fuente_leones')
    # Fuente de Santa María: arco de triunfo
    l=L(48,64); l.el(1,46,46,63,ORO_S); l.el(4,48,43,59,'74bfd2')
    l.sillar(10,20,37,52); l.arco(24,28,12,52,'6a4f58'); 
    for x in (10,35): l.r(x,20,x+2,52,ORO_L)
    l.cornisa(7,15,40); l.poli([(12,15),(24,5),(35,15)],ORO); l.escudo(20,9); l.pinaculo(9,14,8); l.pinaculo(38,14,8); l.r(23,34,24,50,'d8f6fb'); fin(l,'fuente_santamaria')
    l=L(32,32); l.r(13,20,18,30,'7b6248'); l.r(10,24,13,26,'7b6248'); l.r(18,22,21,24,'7b6248')
    for x,y,r,c in ((9,14,8,'6f8a5a'),(22,13,8,'6f8a5a'),(16,9,8,'859f6b'),(15,18,6,'7a9461')): l.el(x-r,y-r,x+r,y+r,c)
    for _ in range(34): x,y=random.randrange(4,27),random.randrange(4,22); l.r(x,y,x+1,y,random.choice(['a9bf8e','c4d4ae','52683f']))
    fin(l,'olivo')
    l=L(32,40); l.r(14,26,17,38,'7b563a'); l.el(3,3,28,29,'35744a'); l.el(7,4,22,18,'468a55')
    for x,y in ((9,12),(20,9),(15,21),(23,19),(8,21),(16,7)): l.el(x-1,y-1,x+2,y+2,'f29a2e')
    fin(l,'naranjo')
    l=L(16,48); l.r(7,40,8,46,'6e4429'); l.el(3,2,12,43,'2f5e45'); l.el(5,6,9,34,'417556'); fin(l,'cipres')
    l=L(16,40); l.r(7,12,8,37,HIERRO); l.r(5,35,10,38,HIERRO); l.poli([(3,5),(12,5),(10,13),(5,13)],HIERRO); l.r(5,6,10,11,'ffe39a'); l.r(6,2,9,4,HIERRO); fin(l,'farola')
    l=L(32,18); l.r(2,2,29,6,'8a5a36'); l.r(2,9,29,12,'a8744a'); l.r(4,12,6,16,HIERRO); l.r(25,12,27,16,HIERRO); l.r(4,6,5,9,HIERRO); l.r(26,6,27,9,HIERRO); fin(l,'banco')
    # Estatua de Antonio Machado leyendo en un banco
    l=L(32,32); l.r(2,17,29,20,'6d5a4a'); l.r(4,22,6,30,HIERRO); l.r(25,22,27,30,HIERRO); l.r(2,23,29,25,'8a715c')
    l.r(9,12,18,23,'6f7d72'); l.el(9,2,18,12,'86968a'); l.r(10,23,13,29,'55625a'); l.r(16,22,22,25,'55625a'); l.r(19,25,22,29,'55625a'); l.r(16,15,23,20,'aebbae'); l.r(19,15,19,20,'55625a'); fin(l,'machado')
    l=L(80,48); l.g.rounded_rectangle([2,6,77,39],radius=7,fill=C('2f6fc4')); l.r(4,27,75,30,'f4f1e8'); l.r(5,8,74,9,'78acec')
    for x in range(8,56,12): l.r(x,12,x+9,23,'bfe6f2'); l.r(x,12,x+3,15,'ffffff')
    l.r(64,12,73,36,'bfe6f2'); l.r(68,12,68,36,'2f6fc4')
    for x in (11,52): l.el(x,31,x+14,45,'2a2630'); l.el(x+4,35,x+10,41,'b9b4bd')
    fin(l,'autobus')
    l=L(16,30); l.r(7,10,8,28,HIERRO); l.r(2,2,13,13,'2f6fc4'); l.r(4,4,11,9,'ffffff'); l.r(5,10,6,11,'ffffff'); l.r(9,10,10,11,'ffffff'); fin(l,'parada')
    # interior de la catedral
    l=L(16,56); l.sillar(4,8,11,48); l.r(4,8,5,48,'fff0c8'); l.r(2,3,13,8,ORO_L); l.r(2,48,13,54,ORO_S); fin(l,'columna')
    l=L(48,18); l.r(1,2,46,8,'7a4a30'); l.r(1,10,46,13,'9c6a45'); l.r(3,13,5,16,'4e2f22'); l.r(42,13,44,16,'4e2f22'); fin(l,'bancada')
    l=L(64,64); l.sillar(4,8,59,48); l.cornisa(2,4,61)
    for x in (8,26,44): l.arco(x+5,14,10,44,'8a3f4a',marco='e8c25a'); l.r(x+4,22,x+6,40,'f3d57c')
    l.r(8,48,55,62,'f4efe8'); l.r(8,48,55,51,'c9485c')
    for x in (14,48): l.r(x,40,x+1,48,'f4efe8'); l.r(x,36,x+1,39,'ffc23c')
    fin(l,'altar')

def baldosas():
    def base(col,var,n):
        im=Image.new('RGBA',(16,16),C(col)); g=ImageDraw.Draw(im)
        for _ in range(n): g.point((random.randrange(16),random.randrange(16)),fill=C(random.choice(var)))
        return im,g
    t=[]
    im,g=base('a99a88',['b4a694','9d8e7d'],20)  # 9 adoquín
    for r in range(4):
        for x in range(-2+(r%2)*3,16,6): g.rounded_rectangle([x,r*4,x+4,r*4+2],radius=1,fill=C(random.choice(['bcae9a','b3a591','c4b7a2'])))
    t.append(im)
    im,g=base('e2c994',['e9d3a3','d8bd86'],26); g.line([0,15,15,15],fill=C('c3a46e')); g.line([15,0,15,15],fill=C('c3a46e')); g.line([0,0,14,0],fill=C('f0dcae')); t.append(im) #10 losa dorada
    im,g=base('c9a468',['d6b478','b89256'],20) #11 muro
    for y in (0,8): g.line([0,y+7,15,y+7],fill=C('8f6c42'))
    g.line([7,0,7,7],fill=C('8f6c42')); g.line([15,8,15,15],fill=C('8f6c42')); t.append(im)
    im,g=base('c08a52',['ad7843','cf9d66'],45); g.ellipse([5,6,9,9],fill=C('a8713f')); t.append(im) #12 tierra
    im,g=base('e2c994',['d8bd86'],12); g.rectangle([0,0,15,3],fill=C('f2dfb2')); g.rectangle([0,4,15,5],fill=C('a8844f'))
    for x in (2,10): g.rectangle([x,6,x+3,13],fill=C('c9a468')); g.line([x,6,x,13],fill=C('f2dfb2'))
    g.rectangle([0,14,15,15],fill=C('8f6c42')); t.append(im) #13 mirador
    im,g=base('e9e1d3',['dfd5c4','f4eee2'],18); g.rectangle([0,0,7,7],fill=C('cbb9a6')); g.rectangle([8,8,15,15],fill=C('cbb9a6')); t.append(im) #14 mármol
    im=Image.new('RGBA',(16,16),C('a9543c')); g=ImageDraw.Draw(im) #15 tejados
    for x in range(1,16,4): g.line([x,0,x,15],fill=C('8a3f2d')); g.line([x+1,0,x+1,15],fill=C('bd6a4c'))
    g.line([0,7,15,7],fill=C('7c3828')); t.append(im)
    return t
