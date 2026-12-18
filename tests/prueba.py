import json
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
def px(p, x, y, d):  # atajo de prueba: coloca a la protagonista en píxeles de mundo
    p.evaluate(f'Object.assign({J}.prota,{{x:{x},y:{y},mirar:"{d}"}})'); p.wait_for_timeout(120)
def frente(p, c):  # se coloca justo debajo de una caja, mirándola
    px(p, c['x'] + c['w'] / 2, c['y'] + c['h'] + 12, 'up')
with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width':1152,'height':648}); p = ctx.new_page(); errores=[]
    p.on('pageerror', lambda e: errores.append(str(e))); p.on('console', lambda m: m.type=='error' and errores.append(m.text))
    p.goto(URL); p.wait_for_function(f'{J} && {J}.prota'); p.wait_for_timeout(300)
    p.screenshot(path=str(CAP/'1_titulo.png'))
    tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Nueva partida muestra la introducción'); ok(cerrar_dialogo(p),'La introducción se cierra')
    p.screenshot(path=str(CAP/'2_casa_marta.png'))
    ok(p.evaluate(f'{J}.estado.mapa')=='casa_marta' and p.evaluate(f'{J}.ficha.nombre')=='Marta','Se empieza en Casa de Marta como Marta')
    for k,d in (('KeyD','right'),('KeyA','left'),('KeyW','up'),('KeyS','down'),('ArrowRight','right'),('ArrowLeft','left'),('ArrowUp','up'),('ArrowDown','down')):
        colocar(p,12,10,'down'); a=pos(p); p.keyboard.down(k); p.wait_for_timeout(250); m=pos(p); p.keyboard.up(k); p.wait_for_timeout(80); z=pos(p)
        movio={'right':m['x']>a['x'],'left':m['x']<a['x'],'up':m['y']<a['y'],'down':m['y']>a['y']}[d]
        fila={'down':0,'left':1,'right':2,'up':3}[d]
        ok(movio and m['d']==d and fila*4<=m['f']<fila*4+4 and z['f']==fila*4, f'{k}: mueve, anima y queda en reposo')
    colocar(p,12,10,'down'); p.keyboard.down('KeyD'); p.keyboard.down('KeyW'); a=pos(p); p.wait_for_timeout(200); m=pos(p); p.keyboard.up('KeyD'); p.keyboard.up('KeyW')
    ok(m['y']<a['y'] and m['x']==a['x'],'Dos teclas: sin diagonal, manda la última')
    colocar(p,12,10,'down'); mantener(p,'KeyD',1500); ok(pos(p)['x']<=895*0.26-4+0.01,'Colisión con el escritorio')
    colocar(p,13,10,'up'); mantener(p,'KeyW',1500); ok(pos(p)['y']>=114,'Colisión con la pared del fondo')
    px(p,278,138,'down'); tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Escaleras: pregunta "¿Bajar escaleras?"'); p.wait_for_timeout(900); tecla(p,'Enter'); p.wait_for_timeout(400); tecla(p,'Enter'); tecla(p,'Enter'); p.wait_for_function(f'{J}.estado.mapa=="baeza" && !{J}.cambiando')
    ok(True,'Bajar las escaleras con A teletransporta a la calle'); p.wait_for_timeout(500); p.screenshot(path=str(CAP/'3_baeza.png'))
    ok(p.evaluate(f'{J}.col.libre({{x:{J}.prota.x-4,y:{J}.prota.y-5,w:8,h:5}})'),'Se sale a una calle transitable')
    def salir_de(p, nombre):
        if nombre=='Casa de Marta':
            px(p,278,138,'down'); tecla(p,'Enter'); p.wait_for_timeout(900); tecla(p,'Enter'); p.wait_for_timeout(400); tecla(p,'Enter'); tecla(p,'Enter'); p.wait_for_function(f'{J}.estado.mapa=="baeza" && !{J}.cambiando'); p.wait_for_timeout(250)
            ok(p.evaluate(f'{J}.col.libre({{x:{J}.prota.x-4,y:{J}.prota.y-5,w:8,h:5}})'),'Se sale de Casa de Marta a una calle transitable'); return
        puerta=p.evaluate(f'{J}.mapa.puertas.find(q=>q.destino=="baeza")')
        if 'caja' in puerta:
            c=puerta['caja']; cx_,cy_=c['x']+c['w']/2,c['y']+c['h']/2
            lado=p.evaluate(f'(()=>{{const g={J},c={json.dumps(c)};let b=null;for(let y=c.y-30;y<c.y+c.h+30;y+=2)for(let x=c.x-30;x<c.x+c.w+30;x+=2)if(g.col.libre({{x:x-4,y:y-5,w:8,h:5}})){{const d=Math.hypot(x-{cx_},y-{cy_});if(!b||d<b.d)b={{x,y,d}}}}return b}})()')
            p.evaluate(f'(()=>{{const g={J};g.prota.x={lado["x"]};g.prota.y={lado["y"]};g.prota.mirar=Math.abs({lado["x"]}-{cx_})>Math.abs({lado["y"]}-{cy_})?({lado["x"]}<{cx_}?"right":"left"):({lado["y"]}<{cy_}?"down":"up")}})()'); p.wait_for_timeout(120); tecla(p,'Enter')
        else:
            colocar(p,puerta['x'],puerta['y']-1,'down'); mantener(p,'KeyS',500); tecla(p,'Enter')
        p.wait_for_function(f'{J}.estado.mapa=="baeza" && !{J}.cambiando'); p.wait_for_timeout(250)
        ok(p.evaluate(f'{J}.col.libre({{x:{J}.prota.x-4,y:{J}.prota.y-5,w:8,h:5}})'),f'Se sale de {nombre} a una calle transitable')
    def entrar_en(p, destino, nombre, foto):
        puerta=p.evaluate(f'{J}.mapa.puertas.find(q=>q.destino=="{destino}").caja'); frente(p,puerta); tecla(p,'Enter')
        p.wait_for_function(f'{J}.estado.mapa=="{destino}" && !{J}.cambiando'); p.wait_for_timeout(400); ok(True,f'Se entra en {nombre}'); p.screenshot(path=str(CAP/foto))
    entrar_en(p,'casa_marta','Casa de Marta','i_casa_marta.png'); salir_de(p,'Casa de Marta')
    for destino,nombre in (('casa_parque','Villa Kunterbunt (casa del parque)'),('catedral','la catedral'),('instituto','el instituto IES Santísima Trinidad')):
        entrar_en(p,destino,nombre,f'i_{destino}.png')
        # todo lo que se puede tocar dentro es alcanzable a pie
        r=p.evaluate("""()=>{const g=window.__juego,T=16,pies=(x,y)=>({x:x-4,y:y-5,w:8,h:5});
          const vis=new Set(),q=[[Math.round(g.prota.x/2)*2,Math.round(g.prota.y/2)*2]];while(q.length){const [x,y]=q.pop(),k=x+','+y;if(vis.has(k))continue;vis.add(k);
          for(const [a,b] of [[2,0],[-2,0],[0,2],[0,-2]])if(g.col.libre(pies(x+a,y+b)))q.push([x+a,y+b]);}
          const pts=[...vis].map(s=>s.split(',').map(Number)),V=[[0,-10],[0,10],[-10,0],[10,0]];
          const toca=c=>pts.some(([x,y])=>V.some(([a,b])=>{const z=pies(x,y);z.x+=a;z.y+=b;return z.x<c.x+c.w&&z.x+z.w>c.x&&z.y<c.y+c.h&&z.y+z.h>c.y}));
          return [...g.interactivos.filter(i=>!toca(i.caja)).map(i=>i.texto+JSON.stringify(i.caja)),...g.mapa.npcs.filter(n=>!toca({x:n.x*T+4,y:n.y*T+9,w:8,h:5})).map(n=>n.dialogo)]}""")
        ok(r==[],f'En {nombre} todo se puede alcanzar a pie {r[:4]}')
        salir_de(p,nombre)
    # todos los diálogos que usan los mapas existen
    falta=p.evaluate("""()=>{const g=window.__juego,d=g.datos.dialogues,f=[];for(const [k,m] of Object.entries(g.datos.maps)){for(const o of m.objetos??[])if(o.dialogo&&!d[o.dialogo])f.push(k+':'+o.dialogo);
      for(const n of m.npcs??[])if(n.dialogo&&!d[n.dialogo])f.push(k+':'+n.dialogo);for(const q of [...(m.puntos??[]),...(m.puertas??[])]){const x=q.dialogo||q.cerrada;if(x&&!d[x])f.push(k+':'+x)}
      for(const o of m.objetos??[])if(!g.textures.exists(o.tipo))f.push('sprite '+o.tipo)}return f}""")
    ok(falta==[],f'Todos los diálogos y dibujos de los mapas existen {falta}')
    p.evaluate(f'(()=>{{const n={J}.npcs[0];Object.assign({J}.prota,{{x:n.x,y:n.y+14,mirar:"up"}})}})()'); p.wait_for_timeout(150)
    tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Hablar con un NPC con Intro'); p.wait_for_timeout(900); p.screenshot(path=str(CAP/'4_dialogo.png'))
    tecla(p,'Enter'); p.wait_for_timeout(700); tecla(p,'Enter'); ok(cerrar_dialogo(p) and p.evaluate(f'!!{J}.estado.eventos.saludo_vecina'),'Opciones de respuesta y evento')
    a=p.evaluate(f'[{J}.npcs[1].x,{J}.npcs[1].y]'); p.wait_for_timeout(5000); ok(a==p.evaluate(f'[{J}.npcs[1].x,{J}.npcs[1].y]'),'Los NPC normales se quedan quietos')
    LIBRE5=p.evaluate(f'''(()=>{{const g={J};for(let y=620;y<860;y+=10)for(let x=260;x<860;x+=10){{let ok=true;for(let d=0;d<=80&&ok;d+=2)ok=g.col.libre({{x:x+d-4,y:y-5,w:8,h:5}});if(ok)return [x,y]}}return [0,0]}})()''')
    def tramo(shift):
        px(p,*LIBRE5,'right')
        if shift: p.keyboard.down('Shift')
        x=pos(p)['x']; p.keyboard.down('KeyD'); p.wait_for_timeout(500); d=pos(p)['x']-x; p.keyboard.up('KeyD'); p.keyboard.up('Shift'); p.wait_for_timeout(80); return d
    an,co=tramo(False),tramo(True); ok(co>an*1.4,f'Shift corre ({an:.0f} px andando, {co:.0f} px corriendo)')
    d=tramo(False); ok(d<an*1.25,'Al soltar Shift vuelve a andar')
    cerrada=p.evaluate(f'{J}.mapa.puertas.find(q=>q.cerrada).caja'); frente(p,cerrada); tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),'Puerta cerrada avisa'); cerrar_dialogo(p)
    for dlg in ('monumento','santamaria','toros','fuente_parque','templete'):
        frente(p,p.evaluate(f'{J}.mapa.puntos.find(q=>q.dialogo=="{dlg}")')); tecla(p,'Enter'); ok(p.evaluate(f'{J}.dialogo.abierto'),f'Punto de interés "{dlg}": se lee con Intro'); cerrar_dialogo(p)
    entrar_en(p,'catedral','la catedral','c_catedral.png'); salir_de(p,'la catedral')
    sp=pos(p)
    # recorrido: desde la catedral se llega andando a todas las puertas, puntos, personajes, escaleras y al parque
    perdidos=p.evaluate("""()=>{const g=window.__juego,T=16,pies=(x,y)=>({x:x-4,y:y-5,w:8,h:5});
      const vis=new Set(),q=[[Math.round(g.prota.x/2)*2,Math.round(g.prota.y/2)*2]];while(q.length){const [x,y]=q.pop(),k=x+','+y;if(vis.has(k))continue;vis.add(k);
      for(const [a,b] of [[2,0],[-2,0],[0,2],[0,-2]])if(g.col.libre(pies(x+a,y+b)))q.push([x+a,y+b]);}
      const pts=[...vis].map(s=>s.split(',').map(Number)),V=[[0,-10],[0,10],[-10,0],[10,0]];
      const toca=c=>pts.some(([x,y])=>V.some(([a,b])=>{const z=pies(x,y);z.x+=a;z.y+=b;return z.x<c.x+c.w&&z.x+z.w>c.x&&z.y<c.y+c.h&&z.y+z.h>c.y}));
      const esta=(x,y)=>pts.some(([a,b])=>Math.abs(a-x)<=3&&Math.abs(b-y)<=3);
      const extra=[['cat. escalones',726,250],['escalera roja izq.',423,240],['escalera roja der.',441,240],['parque camino',1300,201],['parque camino der.',1405,260],['parque cesped',1400,336],['parque pista',1285,165],['parque fuente',1293,330],['bajo el templete',1180,382],['parque casa',1293,300]].filter(([n,x,y])=>!esta(x,y)).map(a=>a[0]);
      const baranda=esta(432,240);
      return [...g.interactivos.filter(i=>!toca(i.caja)).map(i=>i.texto+JSON.stringify(i.caja)),...g.mapa.npcs.filter(n=>!toca({x:n.x*T+4,y:n.y*T+9,w:8,h:5})).map(n=>n.dialogo),...extra,baranda?'barandilla pisable':'','zona:'+vis.size].filter(Boolean)}""")
    ok(len(perdidos)==1 and int(perdidos[0][5:])>20000,f'Todo lo que parece transitable (escaleras, parque, calles) se alcanza a pie {perdidos[:8]}')
    for n,x,y in (('p_catedral',726,290),('p_populo',990,630),('p_constitucion',520,790),('p_instituto',470,520),('p_toros',1300,845),('p_parque',1293,320),('p_parque2',1180,215),('p_escaleras',432,250),('p_casa_marta',1547,830)):
        px(p,x,y,'down'); p.wait_for_timeout(300); p.screenshot(path=str(CAP/f'{n}.png'))
    # plano y límites
    px(p,sp['x'],sp['y'],'down'); tecla(p,'KeyM'); ok(p.evaluate(f'{J}.plano.abierto'),'M abre el plano'); p.wait_for_timeout(300); p.screenshot(path=str(CAP/'plano.png'))
    ok(p.locator('#plano .meta').inner_text().startswith('Objetivo:') and p.locator('#objetivo').is_visible(),'El plano y la pantalla muestran el objetivo actual'); tecla(p,'KeyM'); ok(not p.evaluate(f'{J}.plano.abierto'),'M cierra el plano')
    tecla(p,'KeyL'); ok(p.evaluate(f'{J}.capaLimites.length')>0,'L muestra los límites'); p.wait_for_timeout(200); p.screenshot(path=str(CAP/'limites.png')); px(p,1293,330,'down'); p.wait_for_timeout(200); p.screenshot(path=str(CAP/'limites_parque.png')); tecla(p,'KeyL'); ok(p.evaluate(f'{J}.capaLimites.length')==0,'L oculta los límites')
    p.evaluate(f'{J}.ejecutar("paso:s_paseo")'); p.wait_for_timeout(200); ok('Paseo' in p.locator('#objetivo').inner_text(),'El objetivo cambia con el paso de la historia')
    px(p,sp['x'],sp['y'],'down')
    tecla(p,'Escape'); ok(p.evaluate(f'{J}.menu.abierto'),'Escape abre la pausa'); [tecla(p,'ArrowDown') for _ in range(6)]; tecla(p,'Enter'); tecla(p,'Escape'); g=pos(p)
    p.reload(); p.wait_for_function(f'{J} && {J}.prota'); p.wait_for_timeout(300); tecla(p,'Enter'); n=pos(p)
    ok(n['m']=='baeza' and abs(n['x']-g['x'])<1 and abs(n['y']-g['y'])<1 and p.evaluate(f'!!{J}.estado.eventos.saludo_vecina') and p.evaluate(f'{J}.estado.paso')=='s_paseo','Guardar, recargar y continuar recupera mapa, posición, eventos y misión')
    ok(not errores, f'Sin errores de consola en ordenador {errores[:3]}'); ctx.close()
    # ---- móvil emulado con toques reales (CDP)
    ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=3,is_mobile=True,has_touch=True); p=ctx.new_page(); errores=[]
    p.on('pageerror', lambda e: errores.append(str(e)))
    p.goto(URL); p.wait_for_function(f'{J} && {J}.prota'); p.get_by_text('Nueva partida').tap(); p.wait_for_timeout(200)
    for _ in range(8):
        if p.evaluate(f'{J}.dialogo.abierto'): p.locator('#bA').tap(); p.wait_for_timeout(150)
    ok(p.evaluate(f'!{J}.dialogo.abierto'),'Móvil: botón A avanza la conversación')
    cdp=ctx.new_cdp_session(p)
    c=p.locator('#cruceta').bounding_box(); cx,cy=c['x']+c['width']/2,c['y']+c['height']/2; r=c['width']*.4
    bb=p.locator('#bB').bounding_box(); bx,by=bb['x']+bb['width']/2,bb['y']+bb['height']/2
    def t(tipo,*pts): cdp.send('Input.dispatchTouchEvent',{'type':tipo,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in pts]})
    colocar(p,12,10,'down'); a=pos(p); t('touchStart',(1,cx+r,cy)); p.wait_for_timeout(300); m=pos(p); ok(m['x']>a['x'],'Móvil: cruceta mueve mientras se mantiene')
    t('touchMove',(1,cx,cy-r)); p.wait_for_timeout(250); n=pos(p); ok(n['d']=='up' and n['y']<m['y'],'Móvil: cambia de dirección sin levantar el dedo')
    colocar(p,13,10,'up'); t('touchMove',(1,cx-r,cy)); t('touchStart',(1,cx-r,cy),(2,bx,by)); p.wait_for_timeout(200); q=pos(p)
    ok(q['d']=='left' and q['x']<13*16+8,'Móvil: multitouch (cruceta + botón)')
    p.screenshot(path=str(CAP/'5_movil.png'))
    t('touchEnd'); p.wait_for_timeout(100); a=pos(p); p.wait_for_timeout(300); ok(pos(p)['x']==a['x'],'Móvil: al levantar el dedo se detiene')
    t('touchStart',(1,cx+r,cy)); p.wait_for_timeout(100); t('touchCancel'); p.wait_for_timeout(100); a=pos(p); p.wait_for_timeout(250); ok(pos(p)['x']==a['x'],'Móvil: pointercancel libera el movimiento')
    vis=p.evaluate(f'({{vw:{J}.cameras.main.width/2,vh:{J}.cameras.main.height/2}})'); mb=p.locator('#marco').bounding_box()
    ok(mb['width']>=844*.97 and mb['height']>=390*.97 and vis['vh']<=160,f'Móvil: el juego llena la pantalla y se ve grande ({vis["vw"]:.0f}x{vis["vh"]:.0f} píxeles de mundo en {mb["width"]:.0f}x{mb["height"]:.0f})')
    t('touchStart',(1,cx,cy-r)); p.wait_for_timeout(120); ok(p.evaluate("document.getElementById('cruceta').dataset.dir")=='up','Móvil: la cruceta ilumina la dirección'); t('touchEnd'); p.wait_for_timeout(100)
    ok(p.evaluate("document.getElementById('cruceta').dataset.dir")=='','Móvil: la cruceta se apaga al soltar')
    p.evaluate(f'{J}.cargarMapa("baeza")'); p.wait_for_timeout(200)
    br=p.locator('#bR').bounding_box(); rx,ry=br['x']+br['width']/2,br['y']+br['height']/2
    def tramo(corre=False):
        px(p,*LIBRE5,'right'); x=pos(p)['x']
        if corre: t('touchStart',(1,cx+r,cy),(2,rx,ry))
        else: t('touchStart',(1,cx+r,cy))
        p.wait_for_timeout(350); d=pos(p)['x']-x; t('touchEnd'); p.wait_for_timeout(80); return d
    an=tramo(); co=tramo(True); ok(co>an*1.3,f'Móvil: mantener el botón de correr corre ({an:.0f} / {co:.0f} px)')
    p.screenshot(path=str(CAP/'6_movil_correr.png')); ok(tramo()<co*.8,'Móvil: al soltar el botón vuelve a andar')
    entrar_en(p,'casa_marta','Casa de Marta (móvil)','m_casa.png') if False else None
    frente(p,p.evaluate(f'{J}.mapa.puertas.find(q=>q.destino=="casa_marta").caja')); p.locator('#bA').tap(); p.wait_for_function(f'{J}.estado.mapa=="casa_marta" && !{J}.cambiando'); ok(True,'Móvil: botón A abre la puerta')
    p.locator('#bP').tap(); p.wait_for_timeout(250); ok(p.evaluate(f'{J}.plano.abierto'),'Móvil: botón MAPA abre el plano'); p.wait_for_timeout(300); p.screenshot(path=str(CAP/'m_plano.png')); p.locator('#plano').tap(); p.wait_for_timeout(150); ok(not p.evaluate(f'{J}.plano.abierto'),'Móvil: tocar el plano lo cierra')
    p.wait_for_timeout(300); p.locator('#bM').tap(); p.wait_for_timeout(150); ok(p.evaluate(f'{J}.menu.abierto'),'Móvil: botón menú'); p.locator('#bB').dispatch_event('pointerdown'); 
    for vw,vh in ((568,320),(932,430),(1024,768)):
        p.set_viewport_size({'width':vw,'height':vh}); p.wait_for_timeout(300); k=p.locator('#marco').bounding_box(); ok(k['width']<=vw+1 and k['height']<=vh+1,f'Móvil: el juego cabe en {vw}x{vh}')
    p.set_viewport_size({'width':390,'height':844}); p.wait_for_timeout(300); ok(p.locator('#girar').is_visible(),'Móvil: aviso de girar en vertical')
    ok(not errores, f'Sin errores en móvil {errores[:3]}')
    b.close()
print(f'\n{len(fallos)} fallos'); sys.exit(1 if fallos else 0)
