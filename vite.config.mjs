import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { readdirSync, writeFileSync, readFileSync, existsSync, statSync } from 'node:fs';
import { join } from 'node:path';

// Gera public/assets/manifest.json com todos os PNGs da pasta (e subpastas): é só soltar a arte lá.
function assetManifest() {
  const dir = join(process.cwd(), 'public', 'assets');
  const write = () => {
    if (!existsSync(dir)) return;
    const list = [];
    const walk = (d, pre) => {
      for (const f of readdirSync(d)) {
        if (statSync(join(d, f)).isDirectory()) walk(join(d, f), pre + f + '/');
        else if (f.toLowerCase().endsWith('.png')) list.push(pre + f.slice(0, -4));
      }
    };
    walk(dir, '');
    list.sort();
    const file = join(dir, 'manifest.json');
    const json = JSON.stringify(list, null, 1) + '\n';
    if (!existsSync(file) || readFileSync(file, 'utf8') !== json) writeFileSync(file, json);
  };
  return {
    name: 'asset-manifest',
    buildStart: write,
    configureServer(server) {
      write();
      const onChange = (f) => { if (f.toLowerCase().endsWith('.png')) write(); };
      server.watcher.on('add', onChange);
      server.watcher.on('unlink', onChange);
    },
  };
}

export default defineConfig({
  plugins: [react(), assetManifest()],
  server: { port: 5173 },
});
