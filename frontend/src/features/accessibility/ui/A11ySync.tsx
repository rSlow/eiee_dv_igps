import {useLayoutEffect} from 'react';

import {applyA11y, useA11yStore} from '../model/a11yStore';

/**
 * Переносит настройки версии для слабовидящих на `<html>`.
 * Ничего не отрисовывает; вставлен один раз в `AppProviders`.
 * `useLayoutEffect` — чтобы атрибуты появились до отрисовки кадра (без мигания).
 */
export function A11ySync() {
    const enabled = useA11yStore((state) => state.enabled);
    const fontSize = useA11yStore((state) => state.fontSize);
    const contrast = useA11yStore((state) => state.contrast);

    useLayoutEffect(() => {
        applyA11y({enabled, fontSize, contrast});
    }, [enabled, fontSize, contrast]);

    return null;
}
