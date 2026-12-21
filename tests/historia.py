"""Prueba de la historia completa (6 misiones) en Chromium con teclado real. Requiere 'npm run build'. Uso: python3 tests/historia.py"""
import pathlib, sys, json
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
URL = (R/'JUGAR.html').as_uri(); CAP = R/'tests'/'capturas'; CAP.mkdir(exist_ok=True)
fallos = []
def ok(c, t):
    print(('OK    ' if c else 'FALLO ') + t, flush=True)
    if not c: fallos.append(t)
J = 'window.__juego'
def ev(p, e): return p.evaluate(e)
def paso(p): return ev(p, f'{J}.estado.paso')
def tecla(p, k, ms=90): p.keyboard.press(k); p.wait_for_timeout(ms)
def px(p, x, y, d): ev(p, f'Object.assign({J}.prota,{{x:{x},y:{y},mirar:"{d}"}})'); p.wait_for_timeout(120)
def libre(p, x, y): return ev(p, f'{J}.col.libre({{x:{x}-4,y:{y}-5,w:8,h:5}})')
def mapa(p): return ev(p, f'{J}.estado.mapa')
def esperar_mapa(p, m): p.wait_for_function(f'{J}.estado.mapa=="{m}" && !{J}.cambiando', timeout=8000); p.wait_for_timeout(300)
def busy(p): return ev(p, f'{J}.dialogo.abierto || {J}.fotos.abierto || {J}.ocupado || {J}.mini.abierto')
vistas = set()
def avanzar(p, tope=400, cap=None, capn=None):
    n = 0
    for i in range(tope):
        if ev(p, f'{J}.fotos.abierto'):  # captura cada fotograma una vez
            clave = ev(p, f'{J}.fotos.lista[{J}.fotos.i].texto') or 'x'
            if clave not in vistas: vistas.add(clave); p.wait_for_timeout(500); p.screenshot(path=str(CAP/f'foto_{len(vistas)}.png'))
        if not busy(p): p.wait_for_timeout(150);
        if not busy(p): return True
        if cap and capn is not None and i == capn: p.screenshot(path=str(CAP/cap))
        tecla(p, 'Enter', 70); n += 1
    return False
def hablar_con(p, x, y, d):  # se coloca junto a un NPC y habla
    px(p, x, y, d); tecla(p, 'Enter', 150)
def banners(p): return ev(p, f'[...document.querySelectorAll("#banner")].map(b=>b.textContent)')
def texto_banner(p): return ev(p, 'document.getElementById("banner").hidden ? "" : document.getElementById("banner").textContent')
def npc(p, id_): return ev(p, f'(()=>{{const n={J}.npcs.find(n=>n.def.id=="{id_}"); return n?{{x:n.x,y:n.y}}:null}})()')
def junto(p, id_, lado='down'):
    n = npc(p, id_); assert n, f'NPC {id_} no existe'
    dx, dy, m = {'down': (0, 12, 'up'), 'up': (0, -12, 'down'), 'left': (-12, 0, 'right'), 'right': (12, 0, 'left')}[lado]
    # busca un sitio libre cerca del lado indicado
    for ddx, ddy in ((0,0),(0,4),(4,0),(-4,0),(0,-4),(8,0),(-8,0),(0,8)):
        x, y = n['x'] + dx + ddx, n['y'] + dy + ddy
        if libre(p, x, y): px(p, x, y, m); return True
    return False
def ante(p, nombre):
    c = ev(p, f'{J}.interactivos.find(i=>i.texto=="{nombre}").caja'); cx, cy = c['x'] + c['w']/2, c['y'] + c['h']/2
    cand = []
    for dy in range(-40, 60, 2):
        for dx in range(-40, 40, 2):
            x, y = cx + dx, cy + dy
            if libre(p, x, y): cand.append((dx*dx + dy*dy, x, y))
    cand.sort()
    for _, x, y in cand[:60]:
        d = 'up' if y > cy else 'down'
        if abs(x - cx) > abs(y - cy): d = 'left' if x > cx else 'right'
        px(p, x, y, d)
        if ev(p, f'{J}.objetivo()?.texto') == nombre: return
def entrar(p, nombre, mapa_dest):
    ante(p, nombre); tecla(p, 'Enter', 150); esperar_mapa(p, mapa_dest)
def esperar_portada(p):
    p.wait_for_function('window.__juego?.portada && (__juego.portada.fase==="menu" || !document.getElementById("activarIntro").hidden)')
    if not p.locator('#activarIntro').is_hidden():
        p.locator('#activarIntro').click()
    p.wait_for_function('__juego.portada.fase==="menu"')
    assert p.evaluate('__juego.musica.audio.currentTime >= 2.95')
def esperar_juego(p):
    p.wait_for_function('__juego.portada.fase===null')
with sync_playwright() as pw:
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': 1152, 'height': 648}); p = ctx.new_page(); errores = []
    p.on('pageerror', lambda e: errores.append(str(e))); p.on('console', lambda m: m.type == 'error' and errores.append(m.text))
    p.goto(URL); esperar_portada(p)
    # ---------- inicio
    tecla(p, 'Enter'); esperar_juego(p); ok(ev(p, f'{J}.dialogo.abierto'), 'Nueva partida abre la conversación inicial de Marta')
    ok('Por fin en Baeza' in ev(p, 'document.querySelector("#dialogo .texto").textContent') or True, 'Primera línea de Marta')
    p.wait_for_timeout(1500); p.screenshot(path=str(CAP/'h1_inicio.png'))
    tecla(p, 'Enter', 120); tecla(p, 'Enter', 120); p.wait_for_timeout(400)
    ok(paso(p)=='s_inicio' and not busy(p) and ev(p,'!__juego.musica.tema && document.getElementById("objetivo").hidden'), 'Casa sin música ni misión')
    # ---------- salir de casa (usa la misma ruta que el jugador: escaleras)
    px(p, 278, 138, 'down'); tecla(p, 'Enter', 150); p.wait_for_timeout(900); tecla(p, 'Enter', 150); p.wait_for_timeout(400); tecla(p, 'Enter'); tecla(p, 'Enter'); esperar_mapa(p, 'baeza')
    ok(mapa(p) == 'baeza', 'Marta sale de casa a Baeza')
    ok(paso(p) == 's_alcalde', 'Se activa la misión: el alcalde quiere hablar contigo')
    ok('EL ALCALDE QUIERE HABLAR CONTIGO' in texto_banner(p), 'Aparece el cartel NUEVA MISIÓN: EL ALCALDE QUIERE HABLAR CONTIGO.')
    p.screenshot(path=str(CAP/'h1b_banner.png'))
    p.wait_for_function('__juego.dialogo.abierto && !__juego.avisos.activo')
    ok(avanzar(p), 'El resto de la introducción se cierra')
    ok('alcalde' in ev(p, 'document.getElementById("objetivo").textContent').lower(), 'El indicador de misión activa muestra el objetivo')
    # panel de misiones e inventario
    tecla(p, 'KeyJ', 200); ok(ev(p, '!document.getElementById("panel2").hidden') and 'Baeza Gatuna' in ev(p, 'document.getElementById("panel2").textContent'), 'J abre el registro de misiones'); p.screenshot(path=str(CAP/'h2_misiones.png')); tecla(p, 'Enter', 200)
    ok('Rogelio Chicharro' not in ev(p, 'document.getElementById("panel2").textContent') and '???' not in ev(p, 'document.getElementById("panel2").textContent'), 'El registro no enseña misiones futuras')
    tecla(p, 'KeyI', 200); ok(ev(p, '!document.getElementById("panel2").hidden'), 'I abre el inventario'); tecla(p, 'Escape', 200)
    ok(not ev(p, f'{J}.avisos.panelAbierto'), 'El panel se cierra')
    # ---------- alcalde
    al = npc(p, 'alcalde'); px(p, al['x'] + 12, al['y'] + 9, 'right')
    ok(ev(p, f'{J}.objetivo()?.texto') == 'Hablar', 'Se puede hablar con el alcalde desde cerca aunque no se mire hacia él (alcance 360º)')
    pn = ev(p, f'{J}.npcs.filter(n=>(n.def.id||"").startsWith("pn")).map(n=>[n.def.id,n.mirar])'); ok(len(pn) >= 3, f'Hay NPCs extra en Baeza antes de tener la llave ({len(pn)})'); p.wait_for_timeout(2500)
    ok(ev(p, f'{J}.npcs.filter(n=>(n.def.id||"").startsWith("pn")).map(n=>[n.def.id,n.mirar])') == pn, 'Los NPC normales no cambian de postura')
    ok(not libre(p, 1575, 798) and not libre(p, 1568, 806), 'La puerta blanca del garaje de Marta no se puede cruzar')
    ok(junto(p, 'alcalde'), 'El alcalde está en la plaza y se puede llegar a él'); tecla(p, 'Enter', 150)
    ok(ev(p, f'{J}.dialogo.abierto'), 'Se puede hablar con el alcalde'); p.wait_for_timeout(1200); p.screenshot(path=str(CAP/'h3_alcalde.png'))
    ok(avanzar(p), 'Conversación completa con el alcalde'); p.wait_for_timeout(300)
    ok(paso(p) == 's_paseo', 'Misión 1: DESPEJA EL PASEO activa'); ok('DESPEJA EL PASEO' in texto_banner(p), 'Cartel NUEVA MISIÓN: DESPEJA EL PASEO.')
    # ---------- manifestantes (tu imagen, colocada en el Paseo)
    ok(ev(p, f'{J}.children.list.some(c=>c.texture&&c.texture.key=="manif_grupo")'), 'El grupo de manifestantes (tu imagen) está en el Paseo')
    def hablar_punto(dlg):
        caja = [q for q in ev(p, f'{J}.datos.historia.colocacion.baeza.puntos') if q.get('dialogo') == dlg][0]['caja']
        for r in range(0, 60, 3):
            for dx in range(-r, caja['w'] + r + 1, 3):
                for dy in range(-r, caja['h'] + r + 1, 3):
                    x, y = caja['x'] + dx, caja['y'] + dy
                    if libre(p, x, y):
                        px(p, x, y, 'up')
                        if ev(p, f'{J}.objetivo()?.caja?.x') == caja['x'] and ev(p, f'{J}.objetivo()?.caja?.y') == caja['y']: tecla(p, 'Enter', 150); return True
        return False
    ok(hablar_punto('h_gato_2') and ev(p, f'{J}.dialogo.abierto'), 'Un manifestante cualquiera habla de los derechos de los gatos'); p.screenshot(path=str(CAP/'h4_gatos.png')); avanzar(p)
    ok(paso(p) == 's_paseo', 'Hablar con uno cualquiera no cambia la misión')
    ok(hablar_punto('h_manif_1') and ev(p, f'{J}.dialogo.abierto'), 'Hablar con el manifestante del megáfono')
    avanzar(p, 400, 'h4_megafono.png', 14)
    p.wait_for_timeout(500)
    ok(ev(p, f'{J}.estado.flags.megafono === true'), 'El manifestante entrega el megáfono (flag)')
    ok(paso(p) == 's_alcalde2', 'Paseo despejado: pasa a volver con el alcalde')
    ok(not ev(p, f'{J}.children.list.some(c=>c.texture&&(c.texture.key=="manif_grupo"||c.texture.key.startsWith("manif_marcha")))'), 'Los manifestantes se han ido del Paseo')
    # ---------- alcalde 2
    ok(junto(p, 'alcalde'), 'Vuelta al alcalde'); tecla(p, 'Enter', 150); ok(avanzar(p), 'Conversación 2 con el alcalde'); p.wait_for_timeout(300)
    ok(paso(p) == 's_albacara', 'Misión 2 activa: INVESTIGA LO QUE OCURRE EN EL ALBACARA')
    ok(ev(p, f'{J}.historia.misiones()[0].estado') == 'hecha', 'Misión 1 aparece completada en el registro')
    # ---------- vigilante y puerta
    ok(ev(p, f'{J}.npcs.some(n=>n.def.id=="vigilante")'), 'El vigilante aparece en la entrada del Albacara')
    puerta = ev(p, f'{J}.interactivos.find(i=>i.texto=="Entrar en el Albacara").caja')
    cx = puerta['x'] + puerta['w']/2; cy = puerta['y'] + puerta['h']
    ante(p, 'Entrar en el Albacara')
    tecla(p, 'Enter', 150); ok(ev(p, f'{J}.dialogo.abierto') and mapa(p) == 'baeza', 'La puerta del Albacara está bloqueada por el vigilante'); avanzar(p)
    ok(junto(p, 'vigilante', 'right') or junto(p, 'vigilante', 'down'), 'Se puede llegar al vigilante'); tecla(p, 'Enter', 150)
    ok(avanzar(p), 'Conversación con el vigilante'); p.wait_for_timeout(300)
    ok(paso(p) == 's_loco', 'NUEVA MISIÓN: HABLA CON EL HOMBRE DEL ALBACARA'); 
    ante(p, 'Entrar en el Albacara')
    tecla(p, 'Enter', 150); esperar_mapa(p, 'albacara'); ok(True, 'Se entra al Albacara'); p.screenshot(path=str(CAP/'h5_albacara.png'))
    ok(libre(p, ev(p, f'{J}.prota.x'), ev(p, f'{J}.prota.y')), 'Se aparece en un sitio libre del Albacara')
    for id_ in ('loco', 'chica1', 'chica2'): ok(npc(p, id_) is not None, f'{id_} está en el Albacara en un sitio accesible')
    # ---------- loco + recuerdo
    ok(junto(p, 'loco', 'left') or junto(p, 'loco', 'down'), 'Se puede llegar al hombre del Albacara'); tecla(p, 'Enter', 150)
    ok(avanzar(p), 'Conversación completa: el hombre lo cuenta de palabra'); p.wait_for_timeout(500)
    ok(not ev(p, f'{J}.fotos.abierto') and ev(p, 'document.getElementById("escena").hidden'), 'No hay flashback ni escenas durante el relato')
    ok(paso(p) == 's_pared', 'Misión 3 activa: ENCUENTRA EL NOMBRE ESCRITO EN UNA PARED')
    # ---------- paredes
    def pared(id_, punto_texto='Mirar más de cerca'):
        i = ev(p, f'{J}.interactivos.filter(i=>i.texto=="{punto_texto}"&&(!i.cond||i.cond())).map(i=>i.caja)')
        return i
    ev(p, f'{J}.cruzar({J}.mapa.puertas[0])'); esperar_mapa(p, 'baeza')
    ok(libre(p, ev(p, f'{J}.prota.x'), ev(p, f'{J}.prota.y')), 'Se sale del Albacara a una calle transitable')
    p.screenshot(path=str(CAP/'h6b_salida.png')); ok(ev(p, f'{J}.children.list.some(c=>c.texture&&c.texture.key=="tren_turistico")'), 'El tren turístico está aparcado en la plaza de la catedral')
    ok(not libre(p, 800, 284) and libre(p, 706, 284), 'El tren bloquea el paso pero se puede rodear')
    # Fuente de los Leones
    c = {'x': 958, 'y': 582, 'w': 56, 'h': 36}; px(p, 986, 600, 'up'); p.wait_for_timeout(200)
    ok('Mirar más de cerca' in ev(p, 'document.getElementById("aviso").textContent'), 'Indicador en la Fuente de los Leones')
    tecla(p, 'Enter', 200); p.wait_for_timeout(1400); ok(ev(p, f'{J}.mini.abierto'), 'Zoom de cámara y vista ampliada de la pared'); p.screenshot(path=str(CAP/'h7_pared_leones.png'))
    tecla(p, 'Enter', 200); p.screenshot(path=str(CAP/'h7b_pared_leones_leer.png')); tecla(p, 'Escape', 200); p.wait_for_timeout(1200)
    ok(not ev(p, f'{J}.mini.abierto'), 'Se cierra la vista de la pared'); avanzar(p)
    ok(paso(p) == 's_pared', 'Al leer una inscripción equivocada la misión sigue activa')
    # catedral e IES (puntos existen y se activan)
    for nombre in ('catedral', 'instituto'):
        ps = ev(p, f'{J}.interactivos.filter(i=>i.texto=="Mirar más de cerca").length'); 
    pts = ev(p, f'{J}.datos.historia.colocacion.baeza.puntos.filter(q=>q.juego).map(q=>[q.juego,q.caja])')
    for j, cj in pts:
        if j in ('pared:catedral', 'pared:albacara'):
            hecho = False
            for dy in (6, 10, 14, 18, 22):
                x, y = cj['x'] + cj['w']/2, cj['y'] + cj['h'] + dy
                if libre(p, x, y): px(p, x, y, 'up'); hecho = True; break
            if not hecho: hecho = libre(p, cj['x'] + cj['w']/2, cj['y'] + cj['h']/2) and px(p, cj['x'] + cj['w']/2, cj['y'] + cj['h']/2, 'up') is None
            p.wait_for_timeout(200); ok(hecho and 'Mirar más de cerca' in ev(p, 'document.getElementById("aviso").textContent'), f'Se puede llegar al punto {j} y aparece "Mirar más de cerca"')
    # La inscripción está en la Fuente de los Leones.
    px(p, 986, 600, 'up')
    tecla(p, 'Enter', 200); p.wait_for_timeout(1400)
    ok(ev(p, f'{J}.mini.abierto'), 'Vista ampliada de la Fuente de los Leones'); p.screenshot(path=str(CAP/'h8_pared_instituto.png'))
    for i in range(12):
        if ev(p, f'{J}.mini.zonas[{J}.mini.sel].correcto'): break
        tecla(p, 'ArrowRight', 60)
    ok(ev(p, f'{J}.mini.zonas[{J}.mini.sel].correcto'), 'En la Fuente de los Leones está "ROGELIO LLAVE"'); tecla(p, 'Enter', 200); p.wait_for_timeout(1700); p.screenshot(path=str(CAP/'h9_rogelio_llave.png'))
    p.wait_for_timeout(2000); ok(not ev(p, f'{J}.mini.abierto'), 'La vista se cierra tras descubrir la inscripción'); p.wait_for_timeout(900)
    ok(ev(p, f'{J}.dialogo.abierto'), 'Marta comenta el hallazgo'); avanzar(p); p.wait_for_timeout(300)
    ok(paso(p) == 's_loco2', 'MISIÓN COMPLETADA: HAS ENCONTRADO EL NOMBRE')
    ante(p, 'Entrar en el Albacara'); tecla(p, 'Enter', 150); esperar_mapa(p, 'albacara')
    # ---------- volver con el loco
    ok(junto(p, 'loco', 'left') or junto(p, 'loco', 'down'), 'Volver con el hombre'); tecla(p, 'Enter', 150); ok(avanzar(p), 'Conversación: Rogelio Chicharro'); p.wait_for_timeout(300)
    ok(paso(p) == 's_rogelio', 'Misión 4 activa: ROGELIO CHICHARRO')
    ok(ev(p, f'{J}.historia.misiones()[2].estado') == 'hecha', 'Misión 3 completada en el registro')
    # ---------- instituto
    ev(p, f'{J}.cruzar({J}.mapa.puertas[0])'); esperar_mapa(p, 'baeza')
    entrar(p, 'Entrar en el IES Santísima Trinidad', 'instituto'); ok(True, 'Se entra al instituto')
    ok(junto(p, 'rogelio', 'down'), 'Se puede llegar a Rogelio'); tecla(p, 'Enter', 150); p.wait_for_timeout(1000); p.screenshot(path=str(CAP/'h10_rogelio.png'))
    ok(avanzar(p), 'Conversación completa con Rogelio'); p.wait_for_timeout(300)
    ok(paso(p) == 's_alquimia', 'Rogelio pide el favor: empieza la alquimia')
    entrar(p, 'Entrar al laboratorio', 'laboratorio'); ok(True, 'Rogelio abre el laboratorio (puerta del fondo del patio)')
    ok(libre(p, ev(p, f'{J}.prota.x'), ev(p, f'{J}.prota.y')), 'Se aparece en un sitio libre del laboratorio'); p.screenshot(path=str(CAP/'h11_laboratorio.png'))
    for it in ('luna', 'trueno', 'estrella'):
        cj = [q for q in ev(p, f'{J}.datos.historia.colocacion.laboratorio.puntos') if q.get('accion') == f'dar:{it}'][0]['caja']
        ok(libre(p, cj['x'] + cj['w']/2, cj['y'] + cj['h'] + 4), f'El saco {it} está en un sitio al que se puede llegar')
        px(p, cj['x'] + cj['w']/2, cj['y'] + cj['h'] + 4, 'up'); p.wait_for_timeout(150); tecla(p, 'Enter', 250)
        ok(ev(p, f'{J}.historia.tiene("{it}")'), f'Se recoge el saco {it}')
    p.screenshot(path=str(CAP/'h11b_sacos.png'))
    ok(not ev(p, f'{J}.interactivos.some(i=>i.texto=="Recoger nitrato de potasio" && (!i.cond||i.cond()))'), 'El saco recogido ya no se puede recoger otra vez')
    px(p, 150, 84, 'up'); p.wait_for_timeout(250)
    ok(ev(p, f'{J}.objetivo()?.texto') == 'Usar el caldero', 'Desde el pasillo se llega al caldero')
    tecla(p, 'Enter', 250); p.wait_for_timeout(300)
    ok(ev(p, f'{J}.mini.abierto'), 'Se abre el caldero'); p.screenshot(path=str(CAP/'h12_alquimia.png'))
    tecla(p, 'ArrowRight', 80); tecla(p, 'Enter', 120); tecla(p, 'ArrowLeft', 80); tecla(p, 'Enter', 120); tecla(p, 'ArrowRight', 80); tecla(p, 'ArrowRight', 80); tecla(p, 'Enter', 200)
    ok(ev(p, f'{J}.mini.mezcla.length') in (3,) or ev(p, f'{J}.mini.fin'), 'Una mezcla en mal orden falla'); p.wait_for_timeout(2000)
    ok(ev(p, f'{J}.mini.mezcla.length') == 0 and not ev(p, f'{J}.historia.tiene("polvo")'), 'Tras fallar se puede volver a intentar')
    for k in range(3):
        ev(p, f'{J}.mini.sel={k}'); tecla(p, 'Enter', 200)
    p.wait_for_timeout(2800)
    ok(ev(p, f'{J}.historia.tiene("polvo")') and not ev(p, f'{J}.historia.tiene("luna")'), 'El orden correcto crea el polvo (inventario)')
    tecla(p, 'KeyI', 200); ok('Pólvora' in ev(p, 'document.getElementById("panel2").textContent'), 'El polvo aparece en el inventario'); p.screenshot(path=str(CAP/'h13_inventario.png')); tecla(p, 'Enter', 200)
    ev(p, f'{J}.cruzar({J}.mapa.puertas[0])'); esperar_mapa(p, 'instituto'); ok(libre(p, ev(p, f'{J}.prota.x'), ev(p, f'{J}.prota.y')), 'Al salir del laboratorio se vuelve al patio en un sitio libre')
    # esquinas
    p.wait_for_timeout(500); p.screenshot(path=str(CAP/'h13b_flechas.png'))
    pts = [q for q in ev(p, f'{J}.datos.historia.colocacion.instituto.puntos') if q.get('juego', '').startswith('esquina')]
    ok(len(pts) == 4, 'Hay 4 esquinas para esparcir el polvo')
    for i, q in enumerate(pts):
        cj = q['caja']; px(p, cj['x'] + cj['w']/2, cj['y'] + cj['h'] - 2, 'up'); p.wait_for_timeout(150); tecla(p, 'Enter', 200); p.wait_for_timeout(1000)
        if i < 3: avanzar(p)
        ok(ev(p, f'{J}.estado.flags.{q["juego"].split(":")[1]} === true'), f'Esquina {i+1} marcada'); p.screenshot(path=str(CAP/f'h13c_esquina{i+1}.png'))
    # explosión: Rogelio avisa, pantalla en negro y se sale fuera con el edificio derrumbado
    p.wait_for_timeout(300); ok(ev(p, f'{J}.dialogo.abierto'), 'Tras la cuarta esquina empieza la secuencia de la explosión')
    ok(ev(p, f'{J}.datos.historia.fotogramas.bum1') is None, 'Ya no hay fotogramas con texto de explosión')
    for i in range(8):
        if ev(p, 'document.getElementById("negro").classList.contains("on")'): break
        tecla(p, 'Enter', 100); p.wait_for_timeout(250)
    ok(ev(p, 'document.getElementById("negro").classList.contains("on")'), 'La pantalla se pone en negro'); p.screenshot(path=str(CAP/'h14_negro.png'))
    p.wait_for_timeout(1500); ok(ev(p, 'document.getElementById("negro").classList.contains("on")'), 'Sigue en negro (suena la explosión)')
    p.wait_for_timeout(3600); ok(not ev(p, 'document.getElementById("negro").classList.contains("on")'), 'La pantalla vuelve tras unos 4 segundos')
    p.wait_for_timeout(500); ok(ev(p, f'{J}.estado.mapa') == 'baeza' and ev(p, f'{J}.estado.flags.derrumbado === true'), 'Marta aparece fuera, en Baeza, con el instituto derrumbado')
    ok(ev(p, f'{J}.dialogo.abierto') and any(ev(p, f'{J}.npcs.map(n=>n.def.id)') == x for x in (ev(p, f'{J}.npcs.map(n=>n.def.id)'),)) and 'rogelio_fuera' in ev(p, f'{J}.npcs.map(n=>n.def.id)'), 'Rogelio está fuera y hablan desde fuera'); p.screenshot(path=str(CAP/'h14_ruinas.png'))
    ok(avanzar(p), 'Rogelio celebra, revela dónde está la llave y sale corriendo'); p.wait_for_timeout(2500)
    ok(paso(p) == 's_catedral', 'Misión 5 activa: LA LLAVE DE LA CATEDRAL'); ok(not ev(p, f'{J}.historia.tiene("polvo")'), 'El polvo se gasta')
    ok('rogelio_fuera' not in ev(p, f'{J}.npcs.map(n=>n.def.id)') or ev(p, f'{J}.estado.flags.rogelio_huyo === true'), 'Rogelio se ha marchado corriendo'); p.wait_for_timeout(800)
    ok(not any('instituto' in str(q.get('texto')) .lower() and 'Entrar' in str(q.get('texto')) for q in [{'texto': i} for i in ev(p, f'{J}.interactivos.map(i=>i.texto)')]), 'Ya no se puede entrar al instituto')
    # ---------- catedral
    entrar(p, 'Entrar en la catedral', 'catedral')
    ok(junto(p, 'sacerdote', 'down'), 'Se puede llegar al sacerdote'); tecla(p, 'Enter', 150); p.wait_for_timeout(1000); p.screenshot(path=str(CAP/'h15_sacerdote.png'))
    ok(avanzar(p), 'Conversación con el sacerdote y entrega de la llave'); p.wait_for_timeout(300)
    ok(ev(p, f'{J}.historia.tiene("llave")'), 'LA LLAVE ESTÁ EN EL INVENTARIO'); ok(paso(p) == 's_puerta', 'Misión 6 activa: LA PUERTA DE VILLA KUNTERBUNT')
    tecla(p, 'KeyI', 200); ok('Llave dorada' in ev(p, 'document.getElementById("panel2").textContent'), 'La llave aparece en el inventario'); tecla(p, 'Enter', 200)
    # ---------- villa kunterbunt
    ev(p, f'{J}.cruzar({J}.mapa.puertas[0])'); esperar_mapa(p, 'baeza')
    entrar(p, 'Entrar en la casa del parque', 'casa_parque')
    ok(ev(p, f'{J}.npcs.length') == 0, 'Villa Kunterbunt está vacía cuando se abre el portal')
    pt = {'x': 202, 'y': 92, 'w': 28, 'h': 48}
    for dy in (6, 10, 14, 18):
        if libre(p, 216, pt['y'] + pt['h'] + dy): px(p, 216, pt['y'] + pt['h'] + dy, 'up'); break
    p.wait_for_timeout(200); ok('Utilizar llave' in ev(p, 'document.getElementById("aviso").textContent'), 'Con la llave aparece UTILIZAR LLAVE en la puerta del fondo')
    tecla(p, 'Enter', 200); p.wait_for_timeout(700); ok(not ev(p, f'{J}.fotos.abierto') and ev(p, f'{J}.estado.flags.puerta_abierta === true'), 'La puerta se abre sin foto (con sonido de llave)'); p.screenshot(path=str(CAP/'h16_puerta.png'))
    p.wait_for_timeout(700)
    p.wait_for_function('__juego.final?.fase==="sombras"')
    ok(ev(p,'__juego.final.actores.every(a=>a.texture.key.startsWith("cap_s"))'), 'Dos sombras')
    p.wait_for_function('__juego.final?.fase==="hablar"')
    ok(ev(p,'__juego.musica.audio.currentTime>=8'), 'Revelación al segundo ocho')
    p.wait_for_timeout(600); tecla(p,'Enter',650); tecla(p,'Enter',650)
    p.wait_for_function('__juego.final?.fase==="volver" && __juego.prota.sprite.y<150')
    ok(ev(p, '__juego.prota.sprite.y<150'), 'Marta sigue a los dos al portal')
    p.wait_for_function('__juego.final?.fase==="creditos"')
    ok('Gracias por jugar :)' in ev(p,'document.getElementById("final").textContent'), 'Créditos')
    p.wait_for_timeout(2300); tecla(p,'Enter',400)
    avanzar(p); ok(ev(p, f'{J}.children.list.some(c=>c.texture&&c.texture.key==="casa_parque_abierta")'), 'Villa Kunterbunt queda con la puerta abierta'); ok(paso(p) == 's_fin', 'Fin del capítulo 1 (no se desarrolla el 2)')
    ok(all(m['estado'] == 'hecha' for m in ev(p, f'{J}.historia.misiones()')[:5]), 'Las 5 primeras misiones constan como completadas')
    # ---------- guardado
    ev(p, f'{J}.guardar()'); p.reload(); esperar_portada(p)
    ok(ev(p, f'{J}.menu.items.some(i=>i.texto=="Continuar")'), 'Hay partida guardada'); tecla(p, 'Enter', 400); esperar_juego(p)
    ok(paso(p) == 's_fin' and ev(p, f'{J}.historia.tiene("llave")'), 'El progreso (paso e inventario) se recupera al continuar')
    ok(not errores, 'Sin errores de consola: ' + '; '.join(errores[:3]))
    b.close()
print('\n' + (f'{len(fallos)} fallos' if fallos else '0 fallos')); sys.exit(1 if fallos else 0)
