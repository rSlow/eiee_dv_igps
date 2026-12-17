// Стили Mantine подключаются до глобальных стилей приложения.
import '@mantine/core/styles.css';
import '@mantine/dates/styles.css';
import '@mantine/notifications/styles.css';
import './index.css';
import './styles/a11y.css';

import {StrictMode} from 'react';
import {createRoot} from 'react-dom/client';

import {App} from '@app/App';

createRoot(document.getElementById('root')!).render(
    <StrictMode>
        <App/>
    </StrictMode>,
);

