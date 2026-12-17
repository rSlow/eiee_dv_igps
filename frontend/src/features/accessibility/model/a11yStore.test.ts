import {beforeEach, describe, expect, it} from 'vitest';

import {A11Y_STORAGE_KEY, applyA11y, useA11yStore} from './a11yStore';

const DISABLED = {enabled: false, fontSize: 'large', contrast: 'bw'} as const;

describe('applyA11y', () => {
    beforeEach(() => {
        applyA11y(DISABLED);
    });

    it('выключенный режим убирает атрибуты с <html>', () => {
        applyA11y({enabled: true, fontSize: 'xlarge', contrast: 'wb'});
        applyA11y(DISABLED);

        const root = document.documentElement;
        expect(root).not.toHaveAttribute('data-a11y');
        expect(root).not.toHaveAttribute('data-a11y-font');
        expect(root).not.toHaveAttribute('data-a11y-contrast');
    });

    it('включённый режим выставляет размер шрифта и контраст', () => {
        applyA11y({enabled: true, fontSize: 'xlarge', contrast: 'wb'});

        const root = document.documentElement;
        expect(root).toHaveAttribute('data-a11y', 'on');
        expect(root).toHaveAttribute('data-a11y-font', 'xlarge');
        expect(root).toHaveAttribute('data-a11y-contrast', 'wb');
    });
});

describe('useA11yStore', () => {
    beforeEach(() => {
        window.localStorage.clear();
        useA11yStore.getState().reset();
    });

    it('сохраняет выбор в localStorage', () => {
        useA11yStore.getState().setEnabled(true);
        useA11yStore.getState().setFontSize('xlarge');
        useA11yStore.getState().setContrast('wb');

        const stored = JSON.parse(window.localStorage.getItem(A11Y_STORAGE_KEY) ?? '{}');
        expect(stored.state).toEqual({enabled: true, fontSize: 'xlarge', contrast: 'wb'});
    });

    it('восстанавливает настройки из localStorage', async () => {
        window.localStorage.setItem(
            A11Y_STORAGE_KEY,
            JSON.stringify({state: {enabled: true, fontSize: 'xlarge', contrast: 'wb'}, version: 0}),
        );

        await useA11yStore.persist.rehydrate();

        expect(useA11yStore.getState()).toMatchObject({
            enabled: true,
            fontSize: 'xlarge',
            contrast: 'wb',
        });
    });

    it('reset возвращает настройки по умолчанию', () => {
        useA11yStore.getState().setEnabled(true);
        useA11yStore.getState().setContrast('wb');

        useA11yStore.getState().reset();

        expect(useA11yStore.getState()).toMatchObject(DISABLED);
    });
});
