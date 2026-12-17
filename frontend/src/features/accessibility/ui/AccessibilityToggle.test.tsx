import {MantineProvider} from '@mantine/core';
import {fireEvent, render, screen} from '@testing-library/react';
import {beforeEach, describe, expect, it} from 'vitest';

import {A11Y_STORAGE_KEY, applyA11y, useA11yStore} from '../model/a11yStore';
import {A11ySync} from './A11ySync';
import {AccessibilityToggle} from './AccessibilityToggle';

/** Панель настроек вместе с синхронизацией атрибутов <html>. */
function renderToggle() {
    return render(
        <MantineProvider env="test">
            <A11ySync/>
            <AccessibilityToggle/>
        </MantineProvider>,
    );
}

/** Открывает панель и включает режим для слабовидящих. */
function enableA11y() {
    fireEvent.click(screen.getByRole('button', {name: 'Версия для слабовидящих'}));
    fireEvent.click(screen.getByRole('switch', {name: 'Версия для слабовидящих'}));
}

describe('AccessibilityToggle', () => {
    beforeEach(() => {
        window.localStorage.clear();
        useA11yStore.getState().reset();
        applyA11y({enabled: false, fontSize: 'large', contrast: 'bw'});
    });

    it('включает режим: крупный шрифт и контраст применяются к <html> и сохраняются', () => {
        renderToggle();

        enableA11y();

        const root = document.documentElement;
        expect(root).toHaveAttribute('data-a11y', 'on');
        expect(root).toHaveAttribute('data-a11y-font', 'large');
        expect(root).toHaveAttribute('data-a11y-contrast', 'bw');
        expect(window.localStorage.getItem(A11Y_STORAGE_KEY)).toContain('"enabled":true');
    });

    it('выключение режима убирает атрибуты с <html>', () => {
        renderToggle();
        enableA11y();

        fireEvent.click(screen.getByRole('switch', {name: 'Версия для слабовидящих'}));

        expect(document.documentElement).not.toHaveAttribute('data-a11y');
    });

    it('позволяет выбрать очень крупный шрифт и белый текст на чёрном', () => {
        renderToggle();
        enableA11y();

        fireEvent.click(screen.getByRole('radio', {name: 'Очень крупный'}));
        fireEvent.click(screen.getByRole('radio', {name: 'Белым по чёрному'}));

        const root = document.documentElement;
        expect(root).toHaveAttribute('data-a11y-font', 'xlarge');
        expect(root).toHaveAttribute('data-a11y-contrast', 'wb');
    });
});
