import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Fondo, Lluvia, estilos} from '../comunes';
import {COLOR, Props, TRANSICION, mm} from '../tipos';

export const Ranking: React.FC<{p: Props}> = ({p}) => {
	const f = useCurrentFrame() - TRANSICION;
	const regs = p.registros;
	const max = regs[0].mm || 1;
	const denso = regs.length > 8;
	// Cascada: todo completo antes de los 2,5 s de escena (75 cuadros), después quieto.
	const paso = regs.length > 1 ? Math.min(6, 36 / (regs.length - 1)) : 0;
	const cierre = interpolate(f, [66, 76], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

	return (
		<Fondo foto="lluvia-02.jpg" lavado="dato">
			<Lluvia semilla="ranking" opacidad={0.7} />
			<div style={estilos.contenido}>
				<span style={estilos.chip}>Ranking</span>
				<div style={estilos.t2}>Dónde llovió más</div>
				<div
					style={{
						marginTop: 40,
						background: '#fff',
						color: COLOR.oscuro,
						border: `2px solid ${COLOR.borde}`,
						borderRadius: 28,
						padding: denso ? '12px 34px' : '20px 34px',
						boxShadow: '0 20px 25px -5px rgba(52,99,29,.16),0 8px 10px -6px rgba(52,99,29,.10)',
					}}
				>
					{regs.map((r, i) => {
						const lf = f - (6 + i * paso);
						const llena = interpolate(lf, [0, 24], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
						const lider = i === 0;
						const ancho = (r.mm / max) * 100 * llena;
						// Brillo de agua en el borde mientras se llena.
						const brillo = llena > 0 && llena < 1 ? 1 - llena : 0;
						return (
							<div
								key={r.loc}
								style={{
									display: 'grid',
									gridTemplateColumns: '370px 1fr 150px',
									alignItems: 'center',
									gap: 18,
									padding: denso ? '18px 0' : '24px 0',
									borderTop: i === 0 ? 0 : `2px solid ${COLOR.borde}`,
								}}
							>
								<div style={{fontSize: 33, fontWeight: 700, whiteSpace: 'nowrap', color: lider ? COLOR.marca : COLOR.oscuro}}>
									{i + 1}. {r.loc}
								</div>
								<div style={{height: 30, borderRadius: 9999, background: COLOR.riel, overflow: 'hidden', position: 'relative'}}>
									<i
										style={{
											display: 'block',
											height: '100%',
											width: `${ancho}%`,
											borderRadius: 9999,
											background: `linear-gradient(135deg,${COLOR.claro},${COLOR.marca})`,
											position: 'relative',
										}}
									>
										<b
											style={{
												position: 'absolute',
												right: 0,
												top: 0,
												bottom: 0,
												width: 26,
												borderRadius: 9999,
												background: 'linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.75))',
												opacity: brillo,
											}}
										/>
									</i>
								</div>
								<div style={{fontSize: 33, fontWeight: 700, textAlign: 'right', fontVariantNumeric: 'tabular-nums', color: lider ? COLOR.marca : COLOR.oscuro, opacity: Math.max(0, Math.min(1, lf / 4))}}>
									{mm(r.mm * llena)} mm
								</div>
							</div>
						);
					})}
				</div>
				{p.cierreRanking ? <div style={{marginTop: 34, fontSize: 36, lineHeight: 1.35, fontWeight: 600, opacity: cierre}}>{p.cierreRanking}</div> : null}
			</div>
		</Fondo>
	);
};
