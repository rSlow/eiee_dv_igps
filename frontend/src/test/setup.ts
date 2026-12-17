import '@testing-library/jest-dom/vitest';

import {cleanup} from '@testing-library/react';
import {afterEach, vi} from 'vitest';

// Размонтирование React-деревьев между тестами (RTL сам не чистит без globals).
afterEach(() => {
    cleanup();
});

// Mantine обращается к window.matchMedia — в jsdom его нет.
if (typeof window.matchMedia !== 'function') {
    Object.defineProperty(window, 'matchMedia', {
        writable: true,
        value: (query: string) => ({
            matches: false,
            media: query,
            onchange: null,
            addListener: vi.fn(),
            removeListener: vi.fn(),
            addEventListener: vi.fn(),
            removeEventListener: vi.fn(),
            dispatchEvent: vi.fn(),
        }),
    });
}

// ResizeObserver используется Mantine (ScrollArea, Select и др.) — в jsdom его тоже нет.
if (typeof globalThis.ResizeObserver === 'undefined') {
    class ResizeObserverMock {
        observe() {}

        unobserve() {}

        disconnect() {}
    }

    globalThis.ResizeObserver = ResizeObserverMock as unknown as typeof ResizeObserver;
}
