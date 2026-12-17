import {BrowserRouter} from 'react-router-dom';

import {AppRoutes} from './AppRoutes';

/** Роутер приложения (history API браузера). */
export function AppRouter() {
    return (
        <BrowserRouter>
            <AppRoutes/>
        </BrowserRouter>
    );
}
