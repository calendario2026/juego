"""Dibuja en rojo lo que NO se puede pisar: python3 tools/ver_mascara.py x0 y0 x1 y1 zoom salida.png"""
import sys, numpy as np, os
from PIL import Image
A=os.path.dirname(os.path.abspath(__file__))
b=Image.open(os.path.join(A,'imagenes_originales','baeza_mapa.png')).convert('RGB'); m=np.array(Image.open(os.path.join(A,'libre_debug.png')))>0
a=np.array(b).astype(float); a[~m]=a[~m]*0.45+np.array([255,0,0])*0.55
im=Image.fromarray(a.astype(np.uint8)); x0,y0,x1,y1,z=map(int,sys.argv[1:6])
im.crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST).save(sys.argv[6])
