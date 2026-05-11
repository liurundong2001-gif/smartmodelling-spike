<!-- frontend/src/components/GeologyViewer.vue -->
<script setup lang="ts">
import '@kitware/vtk.js/Rendering/Profiles/Geometry'
import { onMounted, ref } from 'vue'
import vtkFullScreenRenderWindow from '@kitware/vtk.js/Rendering/Misc/FullScreenRenderWindow'
import vtkActor from '@kitware/vtk.js/Rendering/Core/Actor'
import vtkMapper from '@kitware/vtk.js/Rendering/Core/Mapper'
import vtkXMLPolyDataReader from '@kitware/vtk.js/IO/XML/XMLPolyDataReader'
import axios from 'axios'
import { useTaskProgress } from '../composables/useTaskProgress'

const containerRef = ref<HTMLDivElement | null>(null)
const fetchStatus = ref('Waiting to fetch...')
const { progress, stage } = useTaskProgress('ws://localhost:8000/ws/progress')

onMounted(async () => {
  if (!containerRef.value) return

  fetchStatus.value = 'Fetching VTK mesh from Backend...'
  const start_time = performance.now()
  let response
  try {
    response = await axios.get(
      'http://localhost:8000/api/grid/sample',
      { responseType: 'arraybuffer' }
    )
  } catch (err) {
    fetchStatus.value = 'Error fetching data from API.'
    return
  }
  const end_time = performance.now()
  fetchStatus.value = `Mesh downloaded in ${((end_time - start_time) / 1000).toFixed(2)}s.`

  const reader = vtkXMLPolyDataReader.newInstance()
  reader.parseAsArrayBuffer(response.data)
  const polydata = reader.getOutputData(0)

  if (!polydata || polydata.getNumberOfPoints() === 0) {
    fetchStatus.value = 'Error: empty mesh from backend'
    return
  }
  fetchStatus.value = `Mesh: ${polydata.getNumberOfPoints()} pts, ${polydata.getNumberOfCells()} cells`

  const fullScreenRenderer = vtkFullScreenRenderWindow.newInstance({
    rootContainer: containerRef.value
  })
  const renderer = fullScreenRenderer.getRenderer()
  const renderWindow = fullScreenRenderer.getRenderWindow()

  const mapper = vtkMapper.newInstance()
  mapper.setInputData(polydata)
  mapper.setScalarMode(3)  // USE_POINT_FIELD_DATA
  mapper.setColorByArrayName('PORO')
  mapper.setScalarRange(0.039, 0.074)

  const actor = vtkActor.newInstance()
  actor.setMapper(mapper)

  renderer.addActor(actor)
  renderer.resetCamera()
  renderWindow.render()

  fetchStatus.value = `Render OK — PORO 0.039~0.074`
})
</script>

<template>
  <div class="relative w-full h-[600px] border border-gray-600">
    <div class="absolute top-2 left-2 z-10 p-2 bg-black/50 text-white rounded text-sm">
      {{ fetchStatus }}
    </div>
    <div ref="containerRef" class="w-full h-full"></div>
  </div>
</template>
