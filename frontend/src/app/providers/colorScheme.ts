import {localStorageColorSchemeManager} from '@mantine/core';

/**
 * Ключ localStorage, под которым хранится выбранная цветовая схема
 * ('light' | 'dark' | 'auto'). Его же читает inline-скрипт в `index.html` —
 * чтобы применить тему до загрузки бандла (без вспышки светлой темы).
 */
export const COLOR_SCHEME_STORAGE_KEY = 'eiee.color-scheme';

/** Менеджер цветовой схемы: значение переживает перезагрузку страницы. */
export const colorSchemeManager = localStorageColorSchemeManager({key: COLOR_SCHEME_STORAGE_KEY});
