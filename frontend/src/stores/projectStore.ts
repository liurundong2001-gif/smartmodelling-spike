// projectStore.ts - Placeholder for V0.5 alpha
// Pinia store for project state management.
// Will manage model data, selections, and UI state in V0.5 alpha.

import { defineStore } from 'pinia'

export const useProjectStore = defineStore('project', {
  state: () => ({
    projectName: '',
    gridLoaded: false,
  }),
  actions: {
    // V0.5: load project, select cells, manage undo/redo
  },
})
