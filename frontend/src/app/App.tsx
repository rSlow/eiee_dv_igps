import {AppProviders} from './providers/AppProviders';
import {AppRouter} from './router/AppRouter';

/** Корневой компонент приложения: провайдеры + маршрутизация. */
export function App() {
    return (
        <AppProviders>
            <AppRouter/>
        </AppProviders>
    );
}
