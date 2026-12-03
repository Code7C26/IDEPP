// Dónde está el robot, para el empleado y el encargado: el estado real, la simulación "DROID-E3D en la fábrica"
// (o el render 3D de una zona, si tiene uno asignado) y el mapa con la zona real. La simulación se aclara como tal: sus operarios y sus faltas son de ejemplo.
// Props:
//   robot            lo que devuelve la API (GET /robot/posicion o /robot/estado)
//   zonas, ruta      para el mapa (ruta: lista de zona_id en orden)
//   alertasPorZona   { zona_id: cantidad }; null si no se conocen (el empleado solo ve las suyas)
//   zonaResaltada    id de la zona que se remarca en el mapa: la del empleado (opcional)
//   simulacionAPedido  la simulación se carga recién al tocar un botón (ver RenderEmbebido)
import { textoPosicion } from '../utils/robot3d.js'
import { nombreRender } from '../utils/renders.js'
import MapaFabrica from './MapaFabrica.jsx'
import RendersConOpciones from './RendersConOpciones.jsx'

export default function VistaRobot3D({ robot, zonas = [], ruta = [], alertasPorZona = null, zonaResaltada = null, simulacionAPedido = false }) {
  // Además de la simulación general, cada zona que tenga un render 3D asignado (página Zonas) se puede ver acá
  const opciones = [
    { clave: 'fabrica', archivo: 'fabrica', nombre: 'Simulación de la fábrica', titulo: 'Simulación del robot DROID-E3D en la fábrica',
      nota: 'Con operarios de ejemplo: no muestra tu fábrica ni al robot real.' },
    ...(zonas || []).filter((z) => nombreRender(z.render)).map((z) => ({
      clave: `zona-${z.id}`, archivo: z.render, nombre: `${z.nombre}: ${nombreRender(z.render)}`, titulo: 'Render 3D de la zona',
      nota: 'El lugar tiene las medidas reales, tomadas con un escaneo 3D. Los operarios y el robot son de ejemplo.',
    })),
  ]
  const deMiZona = (zonas || []).find((z) => z.id === zonaResaltada && nombreRender(z.render))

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
        <RendersConOpciones opciones={opciones} inicial={deMiZona ? `zona-${deMiZona.id}` : null} soloEscena aPedido={simulacionAPedido} />
      </div>
    </figure>
  )
}
