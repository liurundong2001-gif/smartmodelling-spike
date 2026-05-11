// client.ts - Placeholder for V0.5 alpha
// Axios + WebSocket API client wrapper.
// Will encapsulate all backend communication in V0.5 alpha.

import axios from 'axios'

const API_BASE = 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
})

export function createWebSocket(path: string): WebSocket {
  return new WebSocket(`ws://localhost:8000${path}`)
}
