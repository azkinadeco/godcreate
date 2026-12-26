import {defineConfig} from 'vite'
export default defineConfig({base:'./',server:{port:5179,watch:{ignored:['**/work/**','**/tools/**']}},build:{chunkSizeWarningLimit:900}})
