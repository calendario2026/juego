import { CLAVE_GUARDADO as K } from '../config.js';
export const SaveSystem = {
  guardar(estado) { try { localStorage.setItem(K, JSON.stringify(estado)); return true; } catch { return false; } },
  cargar() { try { const e = JSON.parse(localStorage.getItem(K)); return e?.mapa ? e : null; } catch { return null; } },
  borrar() { try { localStorage.removeItem(K); } catch {} },
};
