import {create} from 'zustand';
import {persist} from 'zustand/middleware';

/** Размер шрифта в версии для слабовидящих. */
export type A11yFontSize = 'normal' | 'large' | 'xlarge';

/** Контрастная схема: чёрным по белому / белым по чёрному. */
export type A11yContrast = 'bw' | 'wb';

/** Настройки версии для слабовидящих (применяются к <html> как `data-a11y*`). */
export interface A11ySettings {
    enabled: boolean;
    fontSize: A11yFontSize;
    contrast: A11yContrast;
}

interface A11yState extends A11ySettings {
    setEnabled: (enabled: boolean) => void;
    setFontSize: (fontSize: A11yFontSize) => void;
    setContrast: (contrast: A11yContrast) => void;
    reset: () => void;
}

/** Ключ localStorage, под которым хранятся настройки версии для слабовидящих. */
export const A11Y_STORAGE_KEY = 'eiee.a11y';

const DEFAULTS: A11ySettings = {enabled: false, fontSize: 'large', contrast: 'bw'};

/**
 * Настройки версии для слабовидящих (zustand + persist в localStorage).
 * По умолчанию режим выключен; включение сразу даёт крупный шрифт и высокий контраст.
 */
export const useA11yStore = create<A11yState>()(
    persist(
        (set) => ({
            ...DEFAULTS,
            setEnabled: (enabled) => set({enabled}),
            setFontSize: (fontSize) => set({fontSize}),
            setContrast: (contrast) => set({contrast}),
            reset: () => set(DEFAULTS),
        }),
        {
            name: A11Y_STORAGE_KEY,
            partialize: ({enabled, fontSize, contrast}) => ({enabled, fontSize, contrast}),
        },
    ),
);

/**
 * Переносит настройки на `<html>` атрибутами `data-a11y*`: по ним работают
 * стили масштабирования шрифта и контрастных схем (`src/styles/a11y.css`).
 */
export function applyA11y(settings: A11ySettings): void {
    const root = document.documentElement;
    if (!settings.enabled) {
        root.removeAttribute('data-a11y');
        root.removeAttribute('data-a11y-font');
        root.removeAttribute('data-a11y-contrast');
        return;
    }
    root.setAttribute('data-a11y', 'on');
    root.setAttribute('data-a11y-font', settings.fontSize);
    root.setAttribute('data-a11y-contrast', settings.contrast);
}
