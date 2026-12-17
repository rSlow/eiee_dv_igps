import {defineConfig} from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
    plugins: [react()],
    resolve: {
        alias: {
            '@': path.resolve(__dirname, './src'),
            '@components': path.resolve(__dirname, './src/components'),
            '@features': path.resolve(__dirname, './src/features'),
            '@shared': path.resolve(__dirname, './src/shared'),
            '@services': path.resolve(__dirname, './src/services'),
            '@hooks': path.resolve(__dirname, './src/hooks'),
            '@types': path.resolve(__dirname, './src/types'),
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