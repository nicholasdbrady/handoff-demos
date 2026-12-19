import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { isRecord } from './contracts'

export function useRuntime() {
  const route = useRoute()
  const liveAvailable = computed(() => import.meta.env.DEV && route.name !== 'export' && !Object.hasOwn(route.query, 'print'))

  async function requestRuntime(path: string, body?: Record<string, unknown> | null, signal?: AbortSignal): Promise<unknown> {
    if (!liveAvailable.value) throw new Error('Replay and export have no live runtime. Open the local presentation to run a demo.')
    const response = await fetch(`/demo-api${path}`, {
      method: body === undefined ? 'GET' : 'POST',
      headers: { 'X-Demo-Client': 'slidev', ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) },
      body: body === undefined || body === null ? undefined : JSON.stringify(body),
      signal,
      cache: 'no-store',
    })
    if (!response.ok) throw new Error(`Runtime request failed (HTTP ${response.status}). Inspect the private operator console; no capture was substituted.`)
    const data: unknown = await response.json()
    if (!isRecord(data) && !Array.isArray(data)) throw new Error('The runtime returned an invalid response.')
    return data
  }

  return { liveAvailable, requestRuntime }
}

export function publicError(error: unknown): string {
  if (error instanceof Error && error.name === 'AbortError') return 'Request stopped locally. Work may still be draining in the runtime.'
  return 'The runtime is unavailable or returned an error. Check its private console. No captured result was substituted.'
}
