import { ref, onUnmounted } from 'vue'

export function useTaskProgress(url: string) {
  const progress = ref(0)
  const stage = ref('idle')
  
  const ws = new WebSocket(url)
  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      progress.value = data.progress
      stage.value = data.stage
    } catch(e) {
      console.error("Failed to parse websocket message", e)
    }
  }

  onUnmounted(() => {
    ws.close()
  })
  
  return { progress, stage }
}