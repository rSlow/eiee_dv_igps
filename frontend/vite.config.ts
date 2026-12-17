import {defineConfig} from 'vitest/config'
import react from '@vitejs/plugin-react'
import path from 'path'

// import.meta.dirname (вместо __dirname) — требование нативного загрузчика конфига Vite 8
const rootDir = import.meta.dirname

/** Алиасы слоёв FSD (должны совпадать с paths в tsconfig.app.json). */
const srcAliases: Record<string, string> = {
    '@': './src',
    '@app': './src/app',
    '@pages': './src/pages',
    '@widgets': './src/widgets',
    '@features': './src/features',
    '@entities': './src/entities',
    '@shared': './src/shared',
}

export default defineConfig({
    plugins: [react()],
    resolve: {
        alias: Object.fromEntries(
            Object.entries(srcAliases).map(([alias, rel]) => [alias, path.resolve(rootDir, rel)]),
        ),
    },
    css: {
        preprocessorOptions: {
            scss: {
                // Глобальные переменные/миксины доступны во всех .scss файлах (src/styles/variables.scss)
                additionalData: `@use "@/styles/variables.scss" as *;`,
            },
        },
    },
    server: {
        // В dev браузер ходит на тот же origin (Vite), поэтому CORS не нужен.
        // Те же префиксы, что проксирует nginx в deploy/nginx/dev.conf:
        // API, админка, CKEditor, статика и медиа Django.
        proxy: {
            '^/(api|admin|ckeditor5|static|media)(/|$)': {
                target: 'http://127.0.0.1:8000',
                changeOrigin: true,
            },
        },
    },
    test: {
        environment: 'jsdom',
        setupFiles: ['./src/test/setup.ts'],
        include: ['src/**/*.test.{ts,tsx}'],
        css: false,
    },
})
