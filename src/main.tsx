import { createRoot } from 'react-dom/client';
import { loadAssets } from './render/sprites.js';
import { App } from './ui/App';
import './styles.css';

loadAssets().then(() => createRoot(document.getElementById('root')!).render(<App />));
