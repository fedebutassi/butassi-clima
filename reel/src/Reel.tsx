import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Sequence, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import inter400 from '@fontsource/inter/files/inter-latin-400-normal.woff2';
import inter500 from '@fontsource/inter/files/inter-latin-500-normal.woff2';
import inter600 from '@fontsource/inter/files/inter-latin-600-normal.woff2';
import inter700 from '@fontsource/inter/files/inter-latin-700-normal.woff2';
import inter800 from '@fontsource/inter/files/inter-latin-800-normal.woff2';
import {Cortina, Logo} from './comunes';
import {Cierre} from './escenas/Cierre';
import {Gancho} from './escenas/Gancho';
import {Mapa} from './escenas/Mapa';
import {QuePaso} from './escenas/QuePaso';
import {Ranking} from './escenas/Ranking';
import {ESCENAS, Props, TRANSICION} from './tipos';

// Carga explícita de Inter y Open Sans: no se renderiza nada hasta que están listas.
const useFuentes = () => {
	const [handle] = useState(() => delayRender('Cargando fuentes'));
	useEffect(() => {
		const caras = [
			...[
				[inter400, '400'],
				[inter500, '500'],
				[inter600, '600'],
				[inter700, '700'],
				[inter800, '800'],
			].map(([url, peso]) => new FontFace('Inter', `url(${url}) format('woff2')`, {weight: peso})),
			new FontFace('Open Sans', `url(${staticFile('fonts/OpenSans.ttf')}) format('truetype')`, {weight: '300 800'}),
		];
		Promise.all(caras.map((c) => c.load()))
			.then((cargadas) => {
				cargadas.forEach((c) => (document.fonts as unknown as {add: (f: FontFace) => void}).add(c));
				return document.fonts.ready;
			})
			.then(() => continueRender(handle))
			.catch((e) => cancelRender(e));
	}, [handle]);
};

const escena = (nombre: keyof typeof ESCENAS, contenido: React.ReactNode) => {
	const {desde, hasta} = ESCENAS[nombre];
	const entra = desde > 0;
	const inicio = entra ? desde - TRANSICION : 0;
	return (
		<Sequence key={nombre} from={inicio} durationInFrames={hasta - inicio} name={nombre}>
			<Cortina entra={entra}>{contenido}</Cortina>
		</Sequence>
	);
};

export const Reel: React.FC<Props> = (p) => {
	useFuentes();
	return (
		<AbsoluteFill style={{fontFamily: 'Inter, sans-serif', color: '#fff', backgroundColor: '#1A4A1E', WebkitFontSmoothing: 'antialiased'}}>
			{escena('gancho', <Gancho p={p} />)}
			{escena('mapa', <Mapa p={p} />)}
			{escena('ranking', <Ranking p={p} />)}
			{escena('quePaso', <QuePaso p={p} />)}
			{escena('cierre', <Cierre p={p} />)}
			<Logo />
		</AbsoluteFill>
	);
};
