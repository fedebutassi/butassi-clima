export type Punto = {loc: string; mm: number; x: number; y: number; r: number; lx: number; ly: number; anchor: 'start' | 'middle' | 'end'; guia?: number[]};
export type Gris = {loc: string; x: number; y: number; r: number; lx: number; ly: number; anchor: 'start' | 'middle' | 'end'; guia?: number[]};

export type Props = {
	fecha: string;
	dia: string;
	titulo: string[];
	bajada?: string | null;
	destacado?: string | null;
	maxLoc: string;
	maxMm: number;
	registros: {loc: string; mm: number}[];
	mapa: {w: number; h: number; deps: {d: string; foco: boolean}[]; puntos: Punto[]; grises: Gris[]};
	notaMapa?: string | null;
	cierreRanking?: string | null;
	quePaso: [string, string][];
	cta: string[];
	fuente: string;
	alertaSmn: boolean;
};

// Línea de tiempo (cuadros a 30 fps). Cada escena entra con la cortina de agua durante TRANSICION cuadros.
export const FPS = 30;
export const TRANSICION = 12;
export const ESCENAS = {
	gancho: {desde: 0, hasta: 90},
	mapa: {desde: 90, hasta: 300},
	ranking: {desde: 300, hasta: 450},
	quePaso: {desde: 450, hasta: 600},
	cierre: {desde: 600, hasta: 690},
};
export const DURACION = 690;

export const COLOR = {
	oscuro: '#1A4A1E',
	marca: '#2E7D32',
	claro: '#4CAF50',
	riel: '#EEF3EE',
	dorado: '#D4A017',
	borde: '#DCE5DC',
	gris: '#687068',
};

// Coma decimal y un decimal: 33,6 mm.
export const mm = (v: number) => v.toFixed(1).replace('.', ',');
