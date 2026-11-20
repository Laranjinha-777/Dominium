import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { readdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

// Gera public/assets/manifest.json com todos os PNGs da pasta: é só soltar a arte lá.
function assetManifest() {
  const dir = join(process.cwd(), 'public', 'assets');
  const write = () => {
    if (!existsSync(dir)) return;
    const list = readdirSync(dir).filter(f => f.toLowerCase().endsWith('.png')).map(f => f.slice(0, -4)).sort();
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
