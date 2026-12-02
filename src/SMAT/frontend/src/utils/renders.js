// Renders 3D que se le pueden asignar a una zona (archivos de public/robot3d, sin el .html).
// Tiene que coincidir con RENDERS_ZONA de backend/models.py.
export const RENDERS_ZONA = {
  'taller-carpinteria': 'Taller de carpintería',
}

export const nombreRender = (archivo) => RENDERS_ZONA[archivo] || null
