import React from 'react';
import {Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Fondo, Lluvia, estilos} from '../comunes';
import {COLOR, Props, TRANSICION, mm} from '../tipos';

const BORDE = '#1f4f22';

export const Mapa: React.FC<{p: Props}> = ({p}) => {
	const f = useCurrentFrame() - TRANSICION;
	const {fps} = useVideoConfig();
	const {w, h, deps, puntos, grises} = p.mapa;
	const cl = (x: number) => Math.max(0, Math.min(1, x));

	// 1) Límites de los departamentos.
	const trazo = interpolate(f, [0, 26], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
	const relleno = interpolate(f, [16, 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	// 2) Localidades sin estación, en gris, y la leyenda.
	const gris = interpolate(f, [28, 38], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	// 3) Localidades con dato, de menor a mayor: la más llovida cierra la escena.
	const orden = [...puntos].sort((a, b) => a.mm - b.mm);
	const inicio = 38;
	const paso = orden.length > 1 ? Math.min(14, 80 / (orden.length - 1)) : 0;

	return (
		<Fondo foto="lluvia-05.jpg" lavado="dato">
			<Lluvia semilla="mapa" opacidad={0.7} />
			<div style={estilos.contenido}>
				<span style={estilos.chip}>Mapa</span>
				<div style={estilos.t2}>Milímetros por localidad</div>
				<svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{marginTop: 40, display: 'block', overflow: 'visible'}}>
					<defs>
						<clipPath id="recorte">
							<rect width={w} height={h} rx={24} />
						</clipPath>
					</defs>
					<g clipPath="url(#recorte)">
						{deps.map((d, i) => (
							<path
								key={i}
								d={d.d}
								pathLength={1}
								strokeDasharray={1}
								strokeDashoffset={1 - trazo}
								fill={d.foco ? `rgba(255,255,255,${0.14 * relleno})` : `rgba(255,255,255,${0.05 * relleno})`}
								stroke="rgba(255,255,255,.45)"
								strokeWidth={d.foco ? 2.2 : 1.4}
								strokeLinejoin="round"
							/>
						))}
					</g>
					<g opacity={gris}>
						{grises.map((g) => (
							<g key={g.loc}>
								{g.guia ? <line x1={g.guia[0]} y1={g.guia[1]} x2={g.guia[2]} y2={g.guia[3]} stroke="rgba(255,255,255,.5)" strokeWidth={2} /> : null}
								<circle cx={g.x} cy={g.y} r={8} fill="rgba(255,255,255,.35)" stroke="rgba(255,255,255,.6)" strokeWidth={2} />
								<text
									x={g.lx}
									y={g.ly}
									textAnchor={g.anchor}
									fontFamily="Open Sans"
									fontSize={28}
									fontWeight={600}
									fill="rgba(255,255,255,.66)"
									stroke={BORDE}
									strokeWidth={6}
									strokeLinejoin="round"
									paintOrder="stroke"
								>
									{g.loc}
								</text>
							</g>
						))}
					</g>
					{orden.map((pt, i) => {
						const t0 = inicio + i * paso;
						const lf = f - t0;
						if (lf < 0) return null;
						const esMax = i === orden.length - 1;
						// Cae la gota...
						const caida = interpolate(lf, [0, 9], [0, 1], {extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
						// ...sale la onda y crece el círculo mientras cuentan los milímetros.
						const crece = spring({frame: lf - 9, fps, config: {damping: 15, stiffness: 120}});
						const cuenta = interpolate(lf, [9, 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
						const onda = (desde: number) => {
							const o = cl((lf - desde) / 20);
							return o > 0 && o < 1 ? (
								<circle cx={pt.x} cy={pt.y} r={pt.r * (0.4 + o * 1.3)} fill="none" stroke="#fff" strokeWidth={3} strokeOpacity={0.75 * (1 - o)} />
							) : null;
						};
						return (
							<g key={pt.loc}>
								{lf < 10 ? (
									<path
										d={`M${pt.x} ${pt.y - 150 + caida * 150 - 22} C ${pt.x + 9} ${pt.y - 150 + caida * 150 - 8}, ${pt.x + 9} ${pt.y - 150 + caida * 150 + 4}, ${pt.x} ${pt.y - 150 + caida * 150 + 4} C ${pt.x - 9} ${pt.y - 150 + caida * 150 + 4}, ${pt.x - 9} ${pt.y - 150 + caida * 150 - 8}, ${pt.x} ${pt.y - 150 + caida * 150 - 22}Z`}
										fill="#fff"
										opacity={0.95}
									/>
								) : null}
								{onda(9)}
								{esMax ? onda(22) : null}
								{lf >= 9 ? (
									<>
										<circle cx={pt.x} cy={pt.y} r={Math.max(0, pt.r * crece)} fill="rgba(255,255,255,.22)" stroke="#fff" strokeWidth={2.5} />
										<circle cx={pt.x} cy={pt.y} r={5} fill="#fff" />
										{pt.guia ? (
											<line x1={pt.guia[0]} y1={pt.guia[1]} x2={pt.guia[2]} y2={pt.guia[3]} stroke="#fff" strokeOpacity={0.7 * cl((lf - 9) / 6)} strokeWidth={2} />
										) : null}
										<text
											x={pt.lx}
											y={pt.ly}
											textAnchor={pt.anchor}
											fontFamily="Open Sans"
											fill="#fff"
											stroke={BORDE}
											strokeWidth={7}
											strokeLinejoin="round"
											paintOrder="stroke"
											opacity={cl((lf - 9) / 6)}
										>
											<tspan fontSize={36} fontWeight={800} style={{fontVariantNumeric: 'tabular-nums'}}>
												{mm(pt.mm * cuenta)} mm
											</tspan>
											<tspan x={pt.lx} dy={32} fontSize={28} fontWeight={600} fillOpacity={0.92}>
												{pt.loc}
											</tspan>
										</text>
									</>
								) : null}
							</g>
						);
					})}
				</svg>
				<div style={{marginTop: 30, fontSize: 28, color: 'rgba(255,255,255,.88)', display: 'flex', alignItems: 'center', gap: 14, opacity: gris}}>
					<i style={{width: 20, height: 20, borderRadius: '50%', background: 'rgba(255,255,255,.35)', border: '2px solid rgba(255,255,255,.6)', display: 'inline-block'}} />
					En gris: sin estación
				</div>
				{p.notaMapa ? (
					<div style={{marginTop: 14, fontSize: 28, lineHeight: 1.4, color: 'rgba(255,255,255,.8)', opacity: gris}}>{p.notaMapa}</div>
				) : null}
			</div>
		</Fondo>
	);
};

export const colorMarca = COLOR.marca;
