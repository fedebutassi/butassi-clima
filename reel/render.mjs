// Render del reel de lluvia con Remotion.
// Uso: node reel/render.mjs <props.json> <carpeta_salida> [video|cuadros|escenas]
//   video   -> reel.mp4 + reel-portada.png (por defecto)
//   escenas -> una imagen fija por escena (escena-1-gancho.png ...)
//   cuadros -> una captura por segundo (control-XXs.png) para revisar
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const [propsPath, salida, modo = 'video'] = process.argv.slice(2);
if (!propsPath || !salida) {
	console.error('Uso: node reel/render.mjs <props.json> <carpeta_salida> [video|cuadros|escenas]');
	process.exit(1);
}
const inputProps = JSON.parse(fs.readFileSync(propsPath, 'utf8'));
fs.mkdirSync(salida, {recursive: true});

// Si Remotion no puede bajar su navegador, usa el Chromium/Chrome instalado (o el de REMOTION_BROWSER).
const candidatos = [
	process.env.REMOTION_BROWSER,
	'/usr/bin/chromium',
	'/usr/bin/chromium-browser',
	'/usr/bin/google-chrome',
	'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
	'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
].filter(Boolean);
const browserExecutable = process.env.REMOTION_USAR_DESCARGA ? null : candidatos.find((c) => fs.existsSync(c)) ?? null;

const serveUrl = await bundle({
	entryPoint: path.join(AQUI, 'src', 'index.ts'),
	publicDir: path.join(AQUI, '..', 'assets'),
});
const comun = {serveUrl, inputProps, browserExecutable, chromiumOptions: {gl: 'swangle'}, logLevel: 'error'};
const composition = await selectComposition({...comun, id: 'ReelLluvia'});

const still = async (frame, archivo) => {
	await renderStill({...comun, composition, frame, output: path.join(salida, archivo), imageFormat: 'png'});
	console.log(path.join(salida, archivo));
};

if (modo === 'escenas') {
	// Cada escena con todo ya en pantalla.
	const momentos = [
		[70, 'escena-1-gancho.png'],
		[285, 'escena-2-mapa.png'],
		[435, 'escena-3-ranking.png'],
		[585, 'escena-4-que-paso.png'],
		[680, 'escena-5-cierre.png'],
	];
	for (const [f, n] of momentos) await still(f, n);
} else if (modo === 'cuadros') {
	for (let s = 0; s * 30 < composition.durationInFrames; s++) await still(s * 30, `control-${String(s).padStart(2, '0')}s.png`);
} else {
	const tmp = path.join(salida, 'reel.tmp.mp4');
	await renderMedia({
		...comun,
		composition,
		codec: 'h264',
		imageFormat: 'png',
		pixelFormat: 'yuv420p',
		crf: 18,
		x264Preset: 'veryfast',
		outputLocation: tmp,
		concurrency: Math.max(1, Math.min(4, (await import('node:os')).cpus().length)),
	});
	fs.renameSync(tmp, path.join(salida, 'reel.mp4'));
	console.log(path.join(salida, 'reel.mp4'));
	await still(70, 'reel-portada.png');
}
