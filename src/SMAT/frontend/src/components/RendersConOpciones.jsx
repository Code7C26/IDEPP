// Varios renders en el mismo lugar: una fila de botones para elegir cuál se ve, y abajo el elegido.
// Se carga uno solo por vez (cada render 3D usa la placa de video y el procesador).
// Props:
//   opciones    [{ clave, archivo, nombre, titulo, nota }]: titulo es para los lectores de pantalla; nota va abajo
//   inicial     clave de la opción que se ve primero (opcional; si no, la primera)
//   etiqueta    nombre del grupo de botones, para los lectores de pantalla
//   soloEscena, aPedido   se pasan a RenderEmbebido
import { useState } from 'react'
import RenderEmbebido from './RenderEmbebido.jsx'

export default function RendersConOpciones({ opciones, inicial = null, etiqueta = 'Render 3D a mostrar', soloEscena = false, aPedido = false }) {
  const [elegida, setElegida] = useState(null)
  const actual = opciones.find((o) => o.clave === elegida) || opciones.find((o) => o.clave === inicial) || opciones[0]

  return (
    <div>
      {opciones.length > 1 && (
        <div role="group" aria-label={etiqueta} className="mb-3 flex flex-wrap gap-2">
          {opciones.map((o) => (
            <button key={o.clave} type="button" aria-pressed={o.clave === actual.clave} onClick={() => setElegida(o.clave)}
                    className={`rounded-lg border px-3 py-1.5 text-sm font-medium transition ${o.clave === actual.clave
                      ? 'border-marca bg-marca/15' : 'border-zinc-200 hover:bg-zinc-50 dark:border-zinc-700 dark:hover:bg-zinc-800'}`}>
              {o.nombre}
            </button>
          ))}
        </div>
      )}
      <RenderEmbebido key={actual.clave} archivo={actual.archivo} titulo={actual.titulo} soloEscena={soloEscena} aPedido={aPedido} />
      {actual.nota && <p className="mt-2 text-xs text-zinc-500 dark:text-zinc-400">{actual.nota}</p>}
    </div>
  )
}
