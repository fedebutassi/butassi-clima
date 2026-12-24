import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {DURACION, FPS, Props} from './tipos';
import ejemplo from './ejemplo.json';

// Las props reales salen de reel/preparar.py (mismo JSON del carrusel). ejemplo.json es solo para el Studio.
export const Raiz: React.FC = () => (
	<Composition
		id="ReelLluvia"
		component={Reel}
		durationInFrames={DURACION}
		fps={FPS}
		width={1080}
		height={1920}
		defaultProps={ejemplo as unknown as Props}
	/>
);
