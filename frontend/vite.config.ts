
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  esbuild: {
    drop: process.env.NODE_ENV === 'production' ? ['console', 'debugger'] : [],
  },
  plugins: [
    react(),

    VitePWA({
      registerType: 'autoUpdate',

      includeAssets: ['favicon.ico'],

      manifest: {
        name: 'Nhật Ký Của Tôi – New Beginning',
        short_name: 'Nhật Ký',
        lang: 'vi',
        description: 'Không gian lưu giữ những câu chuyện và ký ức của bạn.',
        theme_color: '#f5efe6',
        background_color: '#f5efe6',
        display: 'standalone',
        orientation: 'portrait',
        // start_url và scope là '/' để hoạt động với cả localhost, staging và tên miền .com chính thức
        start_url: '/',
        scope: '/',
        icons: [
          {
            src: '/pwa-192x192.png',
            sizes: '192x192',
            type: 'image/png',
            purpose: 'any'
          },
          {
            src: '/pwa-512x512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'any'
          },
          {
            src: '/pwa-512x512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'maskable'
          }
        ]
      },

      workbox: {
        navigateFallback: 'index.html',
        globPatterns: ['**/*.{js,css,html,ico,png,svg,woff2}']
      }
    })
  ],

  server: {
    host: '0.0.0.0',
    port: 5173
  }
})
