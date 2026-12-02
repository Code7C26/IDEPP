// Dónde está el robot, para el empleado y el encargado: el estado real, la simulación "DROID-E3D en la fábrica"
// (o el render 3D de una zona, si tiene uno asignado) y el mapa con la zona real. La simulación se aclara como tal: sus operarios y sus faltas son de ejemplo.
// Props:
//   robot            lo que devuelve la API (GET /robot/posicion o /robot/estado)
//   zonas, ruta      para el mapa (ruta: lista de zona_id en orden)
//   alertasPorZona   { zona_id: cantidad }; null si no se conocen (el empleado solo ve las suyas)
//   zonaResaltada    id de la zona que se remarca en el mapa: la del empleado (opcional)
//   simulacionAPedido  la simulación se carga recién al tocar un botón (ver RenderEmbebido)
import { useState } from 'react'
import { textoPosicion } from '../utils/robot3d.js'
import { nombreRender } from '../utils/renders.js'
import MapaFabrica from './MapaFabrica.jsx'
import RenderEmbebido from './RenderEmbebido.jsx'

export default function VistaRobot3D({ robot, zonas = [], ruta = [], alertasPorZona = null, zonaResaltada = null, simulacionAPedido = false }) {
  // Además de la simulación general, cada zona que tenga un render 3D asignado (página Zonas) se puede ver acá
  const opciones = [
    { clave: 'fabrica', archivo: 'fabrica', nombre: 'Simulación de la fábrica' },
    ...(zonas || []).filter((z) => nombreRender(z.render))
      .map((z) => ({ clave: `zona-${z.id}`, archivo: z.render, nombre: `${z.nombre}: ${nombreRender(z.render)}`, zonaId: z.id })),
  ]
  const deMiZona = opciones.find((o) => o.zonaId && o.zonaId === zonaResaltada)
  const [elegida, setElegida] = useState(null)
  const actual = opciones.find((o) => o.clave === elegida) || deMiZona || opciones[0]

  return (
    <figure>
      <p role="status" className="font-medium">{textoPosicion(robot)}</p>
      <div className="mt-3">
        <MapaFabrica zonas={zonas} robot={robot} ruta={ruta} alertasPorZona={alertasPorZona} seleccionada={zonaResaltada} />
      </div>
      <figcaption className="mt-2 text-xs text-zinc-500 dark:text-zinc-400">
        Datos reales: la posición se conoce por zona, no al centímetro.
        {zonaResaltada && ' Tu zona es la que tiene el borde más grueso.'}
      </figcaption>
      <div className="mt-5">
        <p className="mb-2 flex flex-wrap items-center gap-2 text-sm font-semibold">
          Así trabaja el robot en la fábrica
          <span className="rounded-full bg-tinta px-2.5 py-0.5 text-xs font-semibold text-white dark:bg-zinc-100 dark:text-zinc-900">Simulación</span>
        </p>
        {opciones.length > 1 && (
          <div role="group" aria-label="Render 3D a mostrar" className="mb-3 flex flex-wrap gap-2">
            {opciones.map((o) => (
              <button key={o.clave} type="button" aria-pressed={o.clave === actual.clave} onClick={() => setElegida(o.clave)}
                      className={`rounded-lg border px-3 py-1.5 text-sm font-medium transition ${o.clave === actual.clave
                        ? 'border-marca bg-marca/15' : 'border-zinc-200 hover:bg-zinc-50 dark:border-zinc-700 dark:hover:bg-zinc-800'}`}>
                {o.nombre}
              </button>
            ))}
          </div>
        )}
        <RenderEmbebido key={actual.clave} archivo={actual.archivo} soloEscena aPedido={simulacionAPedido}
                        titulo={actual.archivo === 'fabrica' ? 'Simulación del robot DROID-E3D en la fábrica' : 'Render 3D de la zona'} />
        <p className="mt-2 text-xs text-zinc-500 dark:text-zinc-400">
          {actual.archivo === 'fabrica'
            ? 'Con operarios de ejemplo: no muestra tu fábrica ni al robot real.'
            : 'El lugar tiene las medidas reales, tomadas con un escaneo 3D. Los operarios y el robot son de ejemplo.'}
        </p>
      </div>
    </figure>
  )
}
