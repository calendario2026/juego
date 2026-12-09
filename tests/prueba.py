"""Prueba automática en Chromium (requiere 'npm run build' antes). Uso: python3 tests/prueba.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
URL = (R/'JUGAR.html').as_uri(); CAP = R/'tests'/'capturas'; CAP.mkdir(exist_ok=True)
fallos = []
def ok(c, t):
    print(('OK    ' if c else 'FALLO ') + t)
    if not c: fallos.append(t)
J = 'window.__juego'
def pos(p): return p.evaluate(f'({{x:{J}.prota.x,y:{J}.prota.y,m:{J}.estado.mapa,d:{J}.prota.mirar,f:{J}.prota.sprite.frame.name}})')
def mantener(p, k, ms): p.keyboard.down(k); p.wait_for_timeout(ms); p.keyboard.up(k); p.wait_for_timeout(60)
def tecla(p, k): p.keyboard.press(k); p.wait_for_timeout(120)
def hasta(p, k, cond):
    p.keyboard.down(k)
    try: p.wait_for_function(cond, timeout=8000, polling='raf')
    finally: p.keyboard.up(k)
    p.wait_for_timeout(60)
def cerrar_dialogo(p):
    for _ in range(20):
        if p.evaluate(f'!{J}.dialogo.abierto'): return True
        tecla(p, 'Space')
    return False
def colocar(p, x, y, d):  # atajo de prueba
    p.evaluate(f'Object.assign({J}.prota,{{x:{x*16+8},y:{y*16+14},mirar:"{d}"}})'); p.wait_for_timeout(120)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width':1152,'height':648}); p = ctx.new_page(); errores=[]
    p.on('pageerror', lambda e: errores.append(str(e))); p.on('console', lambda m: m.type=='error' and errores.append(m.text))
    p.goto(URL); p.wait_for_function(f'{J} && {J}.prota'); p.wait_for_timeout(300)
    p.screenshot(path=str(CAP/'1_titulo.png'))
    tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Nueva partida muestra la introducción'); ok(cerrar_dialogo(p),'La introducción se cierra')
    p.screenshot(path=str(CAP/'2_casa.png'))
    for k,d in (('KeyD','right'),('KeyA','left'),('KeyW','up'),('KeyS','down'),('ArrowRight','right'),('ArrowLeft','left'),('ArrowUp','up'),('ArrowDown','down')):
        colocar(p,6,6,'down'); a=pos(p); p.keyboard.down(k); p.wait_for_timeout(250); m=pos(p); p.keyboard.up(k); p.wait_for_timeout(80); z=pos(p)
        movio={'right':m['x']>a['x'],'left':m['x']<a['x'],'up':m['y']<a['y'],'down':m['y']>a['y']}[d]
        fila={'down':0,'left':1,'right':2,'up':3}[d]
        ok(movio and m['d']==d and fila*4<=m['f']<fila*4+4 and z['f']==fila*4, f'{k}: mueve, anima y queda en reposo')
    colocar(p,6,6,'down'); p.keyboard.down('KeyD'); p.keyboard.down('KeyW'); a=pos(p); p.wait_for_timeout(200); m=pos(p); p.keyboard.up('KeyD'); p.keyboard.up('KeyW')
    ok(m['y']<a['y'] and m['x']==a['x'],'Dos teclas: sin diagonal, manda la última')
    colocar(p,4,6,'down'); mantener(p,'KeyA',1500); ok(pos(p)['x']>=5,'Colisión con el borde / muebles')
    colocar(p,7,6,'up'); mantener(p,'KeyW',1500); ok(pos(p)['y']>=32+7-0.01,'Colisión con la pared')
    colocar(p,4,6,'down'); hasta(p,'KeyD',f'{J}.prota.x>=119'); mantener(p,'KeyS',1200); tecla(p,'Enter'); p.wait_for_function(f'{J}.estado.mapa=="baeza" && !{J}.cambiando')
    ok(True,'Andando hasta la puerta y pulsando Intro se sale a Baeza'); p.wait_for_timeout(500); p.screenshot(path=str(CAP/'3_baeza.png'))
    mantener(p,'KeyW',300); tecla(p,'Enter'); p.wait_for_function(f'{J}.estado.mapa=="casa" && !{J}.cambiando'); ok(True,'La puerta de la casa permite volver a entrar')
    p.wait_for_timeout(300)
    colocar(p,7,8,'down'); tecla(p,'Enter'); p.wait_for_function(f'{J}.estado.mapa=="baeza" && !{J}.cambiando'); p.wait_for_timeout(300)
    colocar(p,7,12,'up'); tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Hablar con un NPC con Intro'); p.wait_for_timeout(900); p.screenshot(path=str(CAP/'4_dialogo.png'))
    tecla(p,'Enter'); p.wait_for_timeout(700); tecla(p,'Enter'); ok(cerrar_dialogo(p) and p.evaluate(f'!!{J}.estado.eventos.saludo_vecina'),'Opciones de respuesta y evento')
    a=p.evaluate(f'[{J}.npcs[1].x,{J}.npcs[1].y]'); p.wait_for_timeout(5000); ok(a!=p.evaluate(f'[{J}.npcs[1].x,{J}.npcs[1].y]'),'El NPC dinámico pasea')
    def tramo(shift):
        colocar(p,3,10,'right'); 
        if shift: p.keyboard.down('Shift')
        x=pos(p)['x']; p.keyboard.down('KeyD'); p.wait_for_timeout(500); d=pos(p)['x']-x; p.keyboard.up('KeyD'); p.keyboard.up('Shift'); p.wait_for_timeout(80); return d
    an,co=tramo(False),tramo(True); ok(co>an*1.4,f'Shift corre ({an:.0f} px andando, {co:.0f} px corriendo)')
    d=tramo(False); ok(d<an*1.25,'Al soltar Shift vuelve a andar')
    colocar(p,19,9,'up'); tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Puerta cerrada avisa'); cerrar_dialogo(p)
    colocar(p,12,23,'up'); tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Monumento: se lee con Intro'); cerrar_dialogo(p)
    colocar(p,51,26,'up'); tecla(p,'Enter'); p.wait_for_function(f'{J}.estado.mapa=="catedral" && !{J}.cambiando'); p.wait_for_timeout(400); p.screenshot(path=str(CAP/'c_catedral.png'))
    colocar(p,9,12,'down'); tecla(p,'Enter'); p.wait_for_function(f'{J}.estado.mapa=="baeza" && !{J}.cambiando'); ok(True,'Entrar y salir de la catedral')
    # recorrido: desde la puerta de casa se puede llegar andando a todas las puertas, carteles y personajes
    perdidos=p.evaluate("""()=>{const g=window.__juego,T=16,pies=(x,y)=>({x:x-5,y:y-7,w:10,h:7});
      const vis=new Set(),q=[[7*T+8,9*T+14]];while(q.length){const [x,y]=q.pop(),k=x+','+y;if(vis.has(k))continue;vis.add(k);
      for(const [a,b] of [[4,0],[-4,0],[0,4],[0,-4]])if(g.col.libre(pies(x+a,y+b)))q.push([x+a,y+b]);}
      const pts=[...vis].map(s=>s.split(',').map(Number)),V={up:[0,-10],down:[0,10],left:[-10,0],right:[10,0]};
      const toca=c=>pts.some(([x,y])=>Object.values(V).some(([a,b])=>{const z=pies(x,y);z.x+=a;z.y+=b;return z.x<c.x+c.w&&z.x+z.w>c.x&&z.y<c.y+c.h&&z.y+z.h>c.y}));
      return [...g.interactivos.filter(i=>!toca(i.caja)).map(i=>i.texto+JSON.stringify(i.caja)),...g.mapa.npcs.filter(n=>!toca({x:n.x*T+3,y:n.y*T+7,w:10,h:7})).map(n=>n.dialogo)]}""")
    ok(not perdidos,f'Todas las puertas, monumentos y personajes de Baeza son alcanzables {perdidos[:4]}')
    for n,x,y in (('p_calle',19,10),('p_populo',9,24),('p_constitucion',30,23),('p_santamaria',50,29),('p_jabalquinto',50,11),('p_murallas',52,39)):
        colocar(p,x,y,'down'); p.wait_for_timeout(250); p.screenshot(path=str(CAP/f'{n}.png'))
    colocar(p,30,30,'down'); tecla(p,'Escape'); ok(p.evaluate(f'{J}.menu.abierto'),'Escape abre la pausa'); tecla(p,'ArrowDown'); tecla(p,'Enter'); tecla(p,'Escape'); g=pos(p)
    p.reload(); p.wait_for_function(f'{J} && {J}.prota'); p.wait_for_timeout(300); tecla(p,'Enter'); n=pos(p)
    ok(n['m']=='baeza' and abs(n['x']-g['x'])<1 and abs(n['y']-g['y'])<1 and p.evaluate(f'!!{J}.estado.eventos.saludo_vecina'),'Guardar, recargar y continuar recupera mapa, posición y eventos')
    ok(not errores, f'Sin errores de consola en ordenador {errores[:3]}'); ctx.close()
    # ---- móvil emulado con toques reales (CDP)
    ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=3,is_mobile=True,has_touch=True); p=ctx.new_page(); errores=[]
    p.on('pageerror', lambda e: errores.append(str(e)))
    p.goto(URL); p.wait_for_function(f'{J} && {J}.prota'); p.get_by_text('Nueva partida').tap(); p.wait_for_timeout(200)
    for _ in range(8):
        if p.evaluate(f'{J}.dialogo.abierto'): p.locator('#bA').tap(); p.wait_for_timeout(150)
    ok(p.evaluate(f'!{J}.dialogo.abierto'),'Móvil: botón A avanza la conversación')
    cdp=ctx.new_cdp_session(p)
    c=p.locator('#joystick').bounding_box(); cx,cy=c['x']+c['width']/2,c['y']+c['height']/2; r=c['width']*.4
    bb=p.locator('#bB').bounding_box(); bx,by=bb['x']+bb['width']/2,bb['y']+bb['height']/2
    def t(tipo,*pts): cdp.send('Input.dispatchTouchEvent',{'type':tipo,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in pts]})
    colocar(p,6,6,'down'); a=pos(p); t('touchStart',(1,cx+r,cy)); p.wait_for_timeout(300); m=pos(p); ok(m['x']>a['x'],'Móvil: joystick mueve mientras se mantiene')
    t('touchMove',(1,cx,cy-r)); p.wait_for_timeout(250); n=pos(p); ok(n['d']=='up' and n['y']<m['y'],'Móvil: cambia de dirección sin levantar el dedo')
    colocar(p,6,6,'up'); t('touchMove',(1,cx-r,cy)); t('touchStart',(1,cx-r,cy),(2,bx,by)); p.wait_for_timeout(200); q=pos(p)
    ok(q['d']=='left' and q['x']<6*16+8,'Móvil: multitouch (joystick + botón)')
    p.screenshot(path=str(CAP/'5_movil.png'))
    t('touchEnd'); p.wait_for_timeout(100); a=pos(p); p.wait_for_timeout(300); ok(pos(p)['x']==a['x'],'Móvil: al levantar el dedo se detiene')
    t('touchStart',(1,cx+r,cy)); p.wait_for_timeout(100); t('touchCancel'); p.wait_for_timeout(100); a=pos(p); p.wait_for_timeout(250); ok(pos(p)['x']==a['x'],'Móvil: pointercancel libera el movimiento')
    def tramo():
        colocar(p,5,6,'right'); x=pos(p)['x']; t('touchStart',(1,cx+r,cy)); p.wait_for_timeout(350); d=pos(p)['x']-x; t('touchEnd'); p.wait_for_timeout(80); return d
    an=tramo(); p.locator('#bR').tap(); co=tramo(); ok(co>an*1.3,f'Móvil: botón de correr ({an:.0f} / {co:.0f} px)')
    p.screenshot(path=str(CAP/'6_movil_correr.png')); p.locator('#bR').tap(); ok(tramo()<co*.8,'Móvil: segundo toque vuelve a andar')
    colocar(p,7,8,'down'); p.locator('#bA').tap(); p.wait_for_function(f'{J}.estado.mapa=="baeza" && !{J}.cambiando'); ok(True,'Móvil: botón A abre la puerta')
    p.wait_for_timeout(300); p.locator('#bM').tap(); p.wait_for_timeout(150); ok(p.evaluate(f'{J}.menu.abierto'),'Móvil: botón menú'); p.locator('#bB').dispatch_event('pointerdown'); 
    for vw,vh in ((568,320),(932,430),(1024,768)):
        p.set_viewport_size({'width':vw,'height':vh}); p.wait_for_timeout(300); k=p.locator('#marco').bounding_box(); ok(k['width']<=vw+1 and k['height']<=vh+1,f'Móvil: el juego cabe en {vw}x{vh}')
    p.set_viewport_size({'width':390,'height':844}); p.wait_for_timeout(300); ok(p.locator('#girar').is_visible(),'Móvil: aviso de girar en vertical')
    ok(not errores, f'Sin errores en móvil {errores[:3]}')
    b.close()
print(f'\n{len(fallos)} fallos'); sys.exit(1 if fallos else 0)
