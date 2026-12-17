import {MantineProvider} from '@mantine/core';
import {fireEvent, render, screen} from '@testing-library/react';
import {beforeEach, describe, expect, it} from 'vitest';

import {COLOR_SCHEME_STORAGE_KEY, colorSchemeManager} from '@app/providers/colorScheme';
import {theme} from '@app/providers/theme';

import {ColorSchemeToggle} from './ColorSchemeToggle';

/** Отрисовка переключателя в провайдере Mantine (без провайдера схема не работает). */
function renderToggle() {
    return render(
        <MantineProvider
            theme={theme}
            colorSchemeManager={colorSchemeManager}
            defaultColorScheme="light"
            env="test"
        >
            <ColorSchemeToggle/>
        </MantineProvider>,
    );
}

describe('ColorSchemeToggle', () => {
    beforeEach(() => {
        window.localStorage.clear();
        document.documentElement.removeAttribute('data-mantine-color-scheme');
    });

    it('переключает светлую тему на тёмную и сохраняет выбор', () => {
        renderToggle();

        fireEvent.click(screen.getByRole('button', {name: 'Включить тёмную тему'}));

        expect(document.documentElement).toHaveAttribute('data-mantine-color-scheme', 'dark');
        expect(window.localStorage.getItem(COLOR_SCHEME_STORAGE_KEY)).toBe('dark');
        expect(screen.getByRole('button', {name: 'Включить светлую тему'})).toBeInTheDocument();
    });

    it('восстанавливает сохранённую тёмную тему после перезагрузки', () => {
        window.localStorage.setItem(COLOR_SCHEME_STORAGE_KEY, 'dark');

        renderToggle();

        expect(screen.getByRole('button', {name: 'Включить светлую тему'})).toBeInTheDocument();
    });
});
