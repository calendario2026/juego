"""Genera una imagen completa de un mapa. Uso: python3 tools/vista_mapa.py baeza salida.png"""
import json, sys, pathlib, math, re
from PIL import Image
R=pathlib.Path(__file__).resolve().parent.parent; A=R/'src'/'assets'
m=json.load(open(R/'public/data/maps'/f'{sys.argv[1]}.json'))
T=re.findall(r"'(\w+)'",(R/'src/systems/tiles.js').read_text().split('\n')[0])
hoja=Image.open(A/'baldosas.png').convert('RGBA')
im=Image.new('RGBA',(len(m['suelo'][0])*16,len(m['suelo'])*16))
for y,f in enumerate(m['suelo']):
    for x,c in enumerate(f):
        i=T.index(m['leyenda'][c]); im.paste(hoja.crop((i*16,0,i*16+16,16)),(x*16,y*16))
for o in sorted(m['objetos'],key=lambda o:o['y']):
    s=Image.open(A/f"{o['tipo']}.png").convert('RGBA')
    im.alpha_composite(s,(o['x']*16+math.ceil(s.width/16)*8-s.width//2,(o['y']+1)*16-s.height))
im.resize((im.width*2,im.height*2),Image.NEAREST).save(sys.argv[2])
