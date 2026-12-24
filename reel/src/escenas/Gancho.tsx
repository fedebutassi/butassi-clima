import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, Lluvia, estilos} from '../comunes';
import {COLOR, Props, mm} from '../tipos';

// Cuadro en el que el número llega a su valor (y cae el relámpago).
export const LLEGA = 36;

export const Gancho: React.FC<{p: Props}> = ({p}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const regla = interpolate(f, [4, 22], [0, 96], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	// Cuenta de 0 al máximo en 1 s y frena con un rebote mínimo.
	const avance = spring({frame: f - 6, fps, durationInFrames: 30, config: {damping: 14, mass: 0.6, stiffness: 120}});
	// El número nunca pasa el dato real: el rebote es solo de tamaño, no de valor.
	const mostrado = p.maxMm * Math.min(1, avance);
	const rebote = 1 + Math.max(0, avance - 1) * 1.5;
	// Un único relámpago suave sobre las nubes.
	const rayo = interpolate(f, [LLEGA - 1, LLEGA + 1, LLEGA + 4, LLEGA + 6, LLEGA + 16], [0, 0.42, 0.12, 0.26, 0], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const entraDestacado = spring({frame: f - 6, fps, config: {damping: 200}});

	return (
		<Fondo foto="lluvia-01.jpg" lavado="hero" zoom={0.08}>
			<AbsoluteFill
				style={{
					background: 'radial-gradient(ellipse 90% 45% at 55% 18%, rgba(255,255,255,1) 0%, rgba(230,240,255,.5) 40%, rgba(255,255,255,0) 75%)',
					opacity: rayo,
				}}
			/>
			<Lluvia semilla="gancho" />
			<div style={{...estilos.contenido, top: 410}}>
				<div style={{fontSize: 30, fontWeight: 600, letterSpacing: '.08em', textTransform: 'uppercase', color: 'rgba(255,255,255,.88)', lineHeight: 1.35}}>
					Lluvia en la zona · {p.dia}
				</div>
				<div style={{width: regla, height: 6, borderRadius: 9999, background: COLOR.dorado, marginTop: 24}} />
				<h1 style={{margin: '36px 0 0', fontSize: 104, lineHeight: 1.04, fontWeight: 700, letterSpacing: '-.01em'}}>
					{p.titulo.map((l, i) => (
						<div key={i}>{l}</div>
					))}
				</h1>
				{p.bajada ? <div style={{marginTop: 30, fontSize: 40, lineHeight: 1.35, color: 'rgba(255,255,255,.92)'}}>{p.bajada}</div> : null}
			</div>
			<div style={{position: 'absolute', left: 80, right: 130, bottom: 1920 - 1470}}>
				{p.destacado ? (
					<div
						style={{
							// Tamaño según el largo, para que entre en una línea y nunca quede una palabra sola abajo.
							fontSize: Math.min(140, Math.floor(870 / (p.destacado.length * 0.56))),
							whiteSpace: 'nowrap',
							lineHeight: 1,
							fontWeight: 700,
							letterSpacing: '-.02em',
							opacity: entraDestacado,
							transform: `translateY(${(1 - entraDestacado) * 40}px)`,
						}}
					>
						{p.destacado}
					</div>
				) : (
					<>
						<div style={{fontSize: 56, fontWeight: 600, lineHeight: 1.1}}>Hasta</div>
						<div style={{fontSize: 190, lineHeight: 1, fontWeight: 700, letterSpacing: '-.02em', fontVariantNumeric: 'tabular-nums', marginTop: 6, transform: `scale(${rebote})`, transformOrigin: 'left bottom'}}>
							{mm(mostrado)} mm
						</div>
						<div style={{marginTop: 18, fontSize: 46, fontWeight: 600, color: 'rgba(255,255,255,.95)'}}>en {p.maxLoc}</div>
					</>
				)}
			</div>
		</Fondo>
	);
};
