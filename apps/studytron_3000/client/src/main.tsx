import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';

import App from './App';
import { initApi } from '@app/api/client';

import '@fontsource/orbitron/latin-700.css';
import '@ui/styles/index.css';
import '@app/i18n';

// The API URL must be known before any component fetches, so render only after it resolves.
void initApi().then(() => {
  createRoot(document.getElementById('root')!).render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
});
