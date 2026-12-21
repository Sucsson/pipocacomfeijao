import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
const t0 = Date.now();
const serveUrl = await bundle({entryPoint: './src/index.ts'});
const id = process.argv[2] || 'Bilheteria';
const opts = {serveUrl, id, browserExecutable: '/usr/bin/google-chrome', chromeMode: 'chrome-for-testing'};
const composition = await selectComposition(opts);
await renderMedia({...opts, composition, codec: 'h264', crf: 20, outputLocation: `out/${id}.mp4`, concurrency: 2});
console.log('OK em', ((Date.now() - t0) / 1000).toFixed(1), 's');
