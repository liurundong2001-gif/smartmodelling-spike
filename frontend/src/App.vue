<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'
import GeologyViewer from './components/GeologyViewer.vue'

const healthStatus = ref('Connecting to backend...')

onMounted(async () => {
  try {
    const response = await axios.get('http://localhost:8000/health')
    healthStatus.value = "Connected! Backend: " + response.data.message
  } catch (error) {
    healthStatus.value = "Failed to connect, please check FastAPI."
  }
})
</script>

<template>
  <div class="p-10 text-center flex flex-col items-center">
    <h1 class="text-3xl font-bold mb-4">SmartModelling Spike V0.1</h1>
    <p class="text-xl mb-4" :class="healthStatus.includes('Connected') ? 'text-green-600' : 'text-red-600'">
      {{ healthStatus }}
    </p>
    <div class="w-full max-w-5xl">
       <GeologyViewer />
    </div>
  </div>
</template>
