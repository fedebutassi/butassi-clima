import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Fondo, Lluvia, estilos} from '../comunes';
import {COLOR, Props, TRANSICION} from '../tipos';

// Pluviómetro simple: embudo, tubo graduado y agua que sube. Es ilustrativo: no representa ningún dato.
const Pluviometro: React.FC<{f: number}> = ({f}) => {
	const nivel = interpolate(f, [4, 64], [0, 0.72], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad)});
	const W = 260;
	const tuboX = 70;
	const tuboW = 120;
	const tuboY = 130;
	const tuboH = 300;
	const aguaY = tuboY + tuboH * (1 - nivel);
	const ola = (i: number) => 6 * Math.sin(f * 0.35 + i * 0.9);
	let olaPath = `M${tuboX} ${aguaY + ola(0)}`;
	for (let i = 1; i <= 6; i++) olaPath += ` L${tuboX + (tuboW * i) / 6} ${aguaY + ola(i)}`;
	olaPath += ` L${tuboX + tuboW} ${tuboY + tuboH} L${tuboX} ${tuboY + tuboH} Z`;
	const gotas = [0, 1, 2].map((k) => {
		const ciclo = (f + k * 9) % 27;
		const y = interpolate(ciclo, [0, 27], [0, 120]);
		return f < 64 ? <circle key={k} cx={W / 2 + (k - 1) * 14} cy={y} r={6} fill={COLOR.claro} opacity={0.9} /> : null;
	});
	return (
		<svg width={W} height={460} viewBox={`0 0 ${W} 460`}>
			<defs>
				<clipPath id="tubo">
					<rect x={tuboX} y={tuboY} width={tuboW} height={tuboH} rx={14} />
				</clipPath>
				<linearGradient id="agua" x1="0" y1="0" x2="1" y2="1">
					<stop offset="0" stopColor={COLOR.claro} />
					<stop offset="1" stopColor={COLOR.marca} />
				</linearGradient>
			</defs>
			{gotas}
			<path d={`M20 70 L${W - 20} 70 L${tuboX + tuboW} ${tuboY} L${tuboX} ${tuboY} Z`} fill="rgba(255,255,255,.95)" stroke={COLOR.borde} strokeWidth={3} />
			<rect x={tuboX} y={tuboY} width={tuboW} height={tuboH} rx={14} fill="rgba(255,255,255,.92)" />
			<g clipPath="url(#tubo)">
				<path d={olaPath} fill="url(#agua)" />
			</g>
			{[0, 1, 2, 3, 4, 5].map((i) => (
				<line key={i} x1={tuboX + 10} x2={tuboX + (i % 2 ? 34 : 48)} y1={tuboY + 30 + i * 46} y2={tuboY + 30 + i * 46} stroke={COLOR.oscuro} strokeOpacity={0.45} strokeWidth={3} strokeLinecap="round" />
			))}
			<rect x={tuboX} y={tuboY} width={tuboW} height={tuboH} rx={14} fill="none" stroke={COLOR.borde} strokeWidth={3} />
			<rect x={tuboX - 20} y={tuboY + tuboH} width={tuboW + 40} height={18} rx={9} fill="rgba(255,255,255,.95)" />
		</svg>
	);
};

export const Cierre: React.FC<{p: Props}> = ({p}) => {
	const f = useCurrentFrame() - TRANSICION;
	const texto = interpolate(f, [0, 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	const fuente = `Fuente: ${p.fuente}. Datos preliminares.${p.alertaSmn ? ' Alerta: Servicio Meteorológico Nacional.' : ''}`;
	const [principal, ...resto] = p.cta;
	return (
		<Fondo foto="lluvia-04.jpg" lavado="cierre">
			<Lluvia semilla="cierre" opacidad={0.7} />
			<div style={{...estilos.contenido, top: 400, display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center'}}>
				<Pluviometro f={f} />
				<div style={{opacity: texto, marginTop: 44}}>
					<div style={{fontSize: 66, lineHeight: 1.1, fontWeight: 700}}>{principal}</div>
					{resto.map((l, i) => (
						<div key={i} style={{marginTop: 20, fontSize: 42, lineHeight: 1.3, fontWeight: 600, color: 'rgba(255,255,255,.94)'}}>
							{l}
						</div>
					))}
					<div style={{marginTop: 56, fontSize: 44, fontWeight: 700}}>@butassihnos</div>
					<div style={{marginTop: 8, fontSize: 36, color: 'rgba(255,255,255,.88)'}}>butassihnos.com.ar</div>
					<div style={{marginTop: 48, fontSize: 28, lineHeight: 1.45, color: 'rgba(255,255,255,.82)'}}>{fuente}</div>
				</div>
			</div>
		</Fondo>
	);
};
