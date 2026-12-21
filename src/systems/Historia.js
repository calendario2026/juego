/** Lógica de la historia: paso actual, marcas (flags), inventario y condiciones. No sabe nada de gráficos. */
export class Historia {
  constructor(datos) { this.d = datos; this.version = 0; this.ids = datos.pasos.map(p => p.id); }
  /** Garantiza que el estado tiene los campos de la historia (partidas antiguas incluidas). */
  preparar(estado, antiguo = false) {
    estado.paso ??= antiguo ? 's_alcalde' : this.d.inicio; estado.flags ??= {}; estado.inv ??= []; this.estado = estado; this.version++;
  }
  get paso() { return this.d.pasos[this.ids.indexOf(this.estado.paso)]; }
  idx(id) { return this.ids.indexOf(id); }
  tiene(o) { return this.estado.inv.includes(o); }
  /** Una condición es un texto, una lista (todas) o nada (siempre cierta). */
  get esquinas() { return ['esq1','esq2','esq3','esq4'].filter(k => this.estado.flags[k]).length; }
  cumple(c) {
    if (c === 'tresEsquinas') return this.esquinas >= 3;
    if (!c) return true; if (Array.isArray(c)) return c.every(x => this.cumple(x));
    const i = this.idx(this.estado.paso);
    if (c.startsWith('!')) return !this.cumple(c.slice(1));
    if (c.startsWith('en:')) return this.estado.paso === c.slice(3);
    if (c.startsWith('ya:')) return i >= this.idx(c.slice(3));
    if (c.startsWith('antes:')) return i < this.idx(c.slice(6));
    if (c.startsWith('tiene:')) return this.tiene(c.slice(6));
    if (c.startsWith('flag:')) return !!this.estado.flags[c.slice(5)];
    return !!this.estado.flags[c];
  }
  /** Elige el diálogo de una entidad según su lista de reglas (la primera que se cumpla). */
  dialogo(def, porDefecto) { return def.reglas?.find(r => this.cumple(r.si))?.dialogo ?? porDefecto; }
  /** Cambia de paso y devuelve los avisos que hay que mostrar. */
  irA(id) {
    if (this.idx(id) < 0) return [];
    const a = this.paso, n = this.d.pasos[this.idx(id)], av = [];
    if (a.ok && a.id !== n.id) av.push({ tipo: a.okTipo ?? 'completada', texto: a.ok });
    this.estado.paso = id; this.version++;
    if (n.nueva) av.push({ tipo: 'nueva', texto: n.nueva });
    return av;
  }
  poner(flag, v = true) { this.estado.flags[flag] = v; this.version++; }
  dar(o) { if (!this.tiene(o)) { this.estado.inv.push(o); this.version++; } }
  quitar(o) { this.estado.inv = this.estado.inv.filter(x => x !== o); this.version++; }
  /** Estado de cada misión para el registro: 'hecha', 'activa' o 'pendiente'. */
  misiones() {
    const i = this.idx(this.estado.paso);
    return Object.entries(this.d.misiones).map(([id, m]) => {
      const pasos = this.d.pasos.filter(p => p.mision === id), idxs = pasos.map(p => this.idx(p.id));
      const estado = this.estado.paso === 's_fin' || i > Math.max(...idxs) ? 'hecha' : i >= Math.min(...idxs) ? 'activa' : 'pendiente';
      return { id, ...m, estado, pasos: pasos.map(p => ({ ...p, hecho: estado === 'hecha' || this.idx(p.id) < i, actual: estado === 'activa' && p.id === this.estado.paso })) };
    });
  }
}
