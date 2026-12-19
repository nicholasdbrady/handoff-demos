import { fileURLToPath } from 'node:url'
import { defineConfig, searchForWorkspaceRoot } from 'vite'
import { allowedRequest } from './src/contracts.ts'

export default defineConfig({
  preview: {
    host: '127.0.0.1',
    port: 3088,
    strictPort: true,
    allowedHosts: ['127.0.0.1', 'localhost'],
    proxy: {},
  },
  plugins: [{
    name: 'handoff-runner-boundary',
    configureServer(server) {
      server.middlewares.use((request, response, next) => {
        if (!request.url?.startsWith('/demo-api/')) return next()
        if (!allowedRequest(request.method ?? '', request.url, request.headers.origin, request.headers['x-demo-client'])) {
          response.writeHead(403, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' })
          response.end(JSON.stringify({ error: 'REQUEST_NOT_ALLOWED' }))
          return
        }
        response.setHeader('Cache-Control', 'no-store')
        next()
      })
    },
  }],
  server: {
    host: '127.0.0.1',
    strictPort: true,
    allowedHosts: ['127.0.0.1', 'localhost'],
    fs: {
      allow: [
        searchForWorkspaceRoot(process.cwd()),
        fileURLToPath(new URL('../../shared', import.meta.url)),
      ],
    },
    proxy: {
      '/demo-api/': {
        target: 'http://127.0.0.1:8767',
        changeOrigin: true,
        rewrite: path => path.replace(/^\/demo-api/, ''),
        timeout: 360_000,
        proxyTimeout: 360_000,
      },
    },
  },
})
