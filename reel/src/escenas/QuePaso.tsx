import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, Lluvia, estilos} from '../comunes';
import {COLOR, Props, TRANSICION} from '../tipos';

export const QuePaso: React.FC<{p: Props}> = ({p}) => {
	const f = useCurrentFrame() - TRANSICION;
	const {fps} = useVideoConfig();
	return (
		<Fondo foto="lluvia-03.jpg" lavado="dato">
			<Lluvia semilla="quepaso" opacidad={0.7} />
			<div style={estilos.contenido}>
				<span style={estilos.chip}>Qué pasó</span>
				<div style={{display: 'flex', flexDirection: 'column', gap: 30, marginTop: 44}}>
					{p.quePaso.map(([t, x], i) => {
						const t0 = 4 + i * 16;
						const entra = spring({frame: f - t0, fps, config: {damping: 16, stiffness: 110, mass: 0.8}});
						const franja = interpolate(f - t0, [6, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
						return (
							<div
								key={i}
								style={{
									position: 'relative',
									overflow: 'hidden',
									background: '#fff',
									color: COLOR.oscuro,
									border: `2px solid ${COLOR.borde}`,
									borderRadius: 28,
									padding: '50px 42px 40px',
									boxShadow: '0 20px 25px -5px rgba(52,99,29,.16),0 8px 10px -6px rgba(52,99,29,.10)',
									opacity: entra,
									transform: `translateY(${(1 - entra) * 140}px)`,
								}}
							>
								<div
									style={{
										position: 'absolute',
										left: 0,
										top: 0,
										height: 10,
										width: `${franja * 100}%`,
										background: `linear-gradient(135deg,${COLOR.claro},${COLOR.marca})`,
									}}
								/>
								<div style={{fontSize: 28, fontWeight: 700, letterSpacing: '.08em', textTransform: 'uppercase', color: COLOR.marca}}>{t}</div>
								<div style={{marginTop: 14, fontSize: 40, lineHeight: 1.36, fontWeight: 500}}>{x}</div>
							</div>
						);
					})}
				</div>
			</div>
		</Fondo>
	);
};
