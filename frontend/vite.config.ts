import {defineConfig} from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// import.meta.dirname (вместо __dirname) — требование нативного загрузчика конфига Vite 8
const rootDir = import.meta.dirname

export default defineConfig({
    plugins: [react()],
    resolve: {
        alias: {
            '@': path.resolve(rootDir, './src'),
            '@components': path.resolve(rootDir, './src/components'),
            '@features': path.resolve(rootDir, './src/features'),
            '@shared': path.resolve(rootDir, './src/shared'),
            '@services': path.resolve(rootDir, './src/services'),
            '@hooks': path.resolve(rootDir, './src/hooks'),
            '@types': path.resolve(rootDir, './src/types'),
        },
    },
    css: {
        preprocessorOptions: {
            scss: {
                // Глобальные переменные/миксины будут доступны во всех .scss файлах
                additionalData: `@use "@/styles/variables.scss" as *;`
            }
        }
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
})