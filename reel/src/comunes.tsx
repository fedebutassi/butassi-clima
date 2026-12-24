import React from 'react';
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLOR, TRANSICION} from './tipos';

// Lavados verdes de resumen.py, sobre la foto.
const LAVADO = {
	hero: 'linear-gradient(180deg,rgba(26,74,30,.82) 0%,rgba(46,125,50,.40) 50%,rgba(26,74,30,.30) 68%,rgba(26,74,30,.88) 100%)',
	cierre: 'linear-gradient(180deg,rgba(26,74,30,.85) 0%,rgba(26,74,30,.55) 45%,rgba(26,74,30,.80) 70%,rgba(26,74,30,.92) 100%)',
	dato: 'linear-gradient(180deg,rgba(26,74,30,.90) 0%,rgba(26,74,30,.78) 30%,rgba(26,74,30,.74) 60%,rgba(26,74,30,.90) 100%)',
};

export const Fondo: React.FC<{foto: string; lavado: keyof typeof LAVADO; zoom?: number; children?: React.ReactNode}> = ({
	foto,
	lavado,
	zoom = 0.04,
	children,
}) => {
	const f = useCurrentFrame();
	const {durationInFrames} = useVideoConfig();
	const s = 1 + interpolate(f, [0, durationInFrames], [0, zoom], {extrapolateRight: 'clamp'});
	return (
		<AbsoluteFill style={{backgroundColor: COLOR.oscuro, overflow: 'hidden'}}>
			<Img
				src={staticFile(`fondos/lluvia/${foto}`)}
				style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s})`}}
			/>
			<AbsoluteFill style={{background: LAVADO[lavado]}} />
			{children}
		</AbsoluteFill>
	);
};

// Lluvia fina de fondo: siempre detrás de los textos.
export const Lluvia: React.FC<{semilla: string; cantidad?: number; opacidad?: number}> = ({semilla, cantidad = 70, opacidad = 1}) => {
	const f = useCurrentFrame();
	const {width, height} = useVideoConfig();
	const gotas = new Array(cantidad).fill(0).map((_, i) => {
		const largo = 40 + random(`${semilla}-l-${i}`) * 70;
		const vel = 26 + random(`${semilla}-v-${i}`) * 22;
		const x0 = random(`${semilla}-x-${i}`) * (width + 200);
		const y = ((random(`${semilla}-y-${i}`) * (height + 300) + f * vel) % (height + 300)) - 300;
		const x = x0 - (y + 300) * 0.12;
		const op = (0.1 + random(`${semilla}-o-${i}`) * 0.16) * opacidad;
		return <line key={i} x1={x} y1={y} x2={x - largo * 0.12} y2={y + largo} stroke="#fff" strokeOpacity={op} strokeWidth={2} strokeLinecap="round" />;
	});
	return (
		<svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
			{gotas}
		</svg>
	);
};

// Logo en su contenedor blanco, fijo arriba a la izquierda (dentro de la zona segura).
export const Logo: React.FC = () => (
	<div
		style={{
			position: 'absolute',
			left: 80,
			top: 250,
			background: 'rgba(255,255,255,.95)',
			borderRadius: 22,
			padding: '14px 26px',
			display: 'flex',
			boxShadow: '0 25px 50px -12px rgba(52,99,29,.30)',
		}}
	>
		<Img src={staticFile('logo.png')} style={{height: 62, display: 'block'}} />
	</div>
);

// Cortina de agua: la escena nueva sube desde abajo con el borde ondulado. Siempre la misma transición.
export const Cortina: React.FC<{children: React.ReactNode; entra?: boolean}> = ({children, entra = true}) => {
	const f = useCurrentFrame();
	const {width, height} = useVideoConfig();
	if (!entra || f >= TRANSICION) return <AbsoluteFill>{children}</AbsoluteFill>;
	const p = interpolate(f, [0, TRANSICION], [0, 1], {easing: (t) => 1 - Math.pow(1 - t, 3)});
	const borde = height * (1 - p) - 60 * (1 - p);
	const amp = 34 * Math.sin(Math.PI * p);
	const pts: string[] = [];
	for (let i = 0; i <= 24; i++) {
		const x = (width * i) / 24;
		const y = borde + amp * Math.sin((i / 24) * Math.PI * 3 + f * 0.6);
		pts.push(`${x.toFixed(0)}px ${y.toFixed(0)}px`);
	}
	pts.push(`${width}px ${height}px`, `0px ${height}px`);
	return <AbsoluteFill style={{clipPath: `polygon(${pts.join(',')})`}}>{children}</AbsoluteFill>;
};

export const estilos = {
	chip: {
		display: 'inline-block',
		padding: '14px 30px',
		borderRadius: 9999,
		background: '#fff',
		color: COLOR.marca,
		fontSize: 28,
		fontWeight: 700,
		letterSpacing: '.08em',
		textTransform: 'uppercase' as const,
	},
	t2: {marginTop: 30, fontSize: 62, lineHeight: 1.1, fontWeight: 700, letterSpacing: '-.01em'},
	contenido: {position: 'absolute' as const, left: 80, right: 130, top: 390},
};
