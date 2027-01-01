import { FEATURES, featureBits, open } from './app.js'
import { executor } from './exec.js'
import { input } from './input.js'
import { adapterRecord } from './adapter.js'
import { assets } from './assets/index.js'

const params = new URLSearchParams(location.search)
const close = params.get('view') === 'close' ? 1 : 0
const canvas = document.querySelector('.coast canvas'), line = document.createElement('p')
let device, described, stopped = false, resized = false

function fail(error) {
  stopped = true
  console.error(error);canvas.dispatchEvent(new Event("coastlost"))
}
// The app also gets the errors of the executor, with its next frame input.
function show(text) {
  line.textContent ||= text
  console.warn(text)
}
async function openDevice() {
  const adapter = await navigator.gpu?.requestAdapter()
  // r188 also asks for all features that the adapter has.
  const requiredFeatures = FEATURES.filter(name => adapter?.features.has(name))
  device = await adapter?.requestDevice({ requiredFeatures }).catch(() => null)
  if (!device) throw Error('WebGPU unavailable. Enable hardware acceleration in a WebGPU browser.')
  described = adapterRecord(adapter, device)
  addEventListener('resize', () => { resized = true })
}

export async function connect(advance) {
  await openDevice()
  const app = await open(canvas.parentElement.clientWidth, canvas.parentElement.clientHeight, close, performance.now(), featureBits(device))
  if (app.stress) window.stress = app.stress
  app.push(30, described)
  const loader = assets(app.push, app.memory, device)
  const exec = executor(device, canvas, app.memory, app.push, show, undefined, loader.request)
  device.onuncapturederror = event => exec.fault(event.error)
  new ResizeObserver(()=>resized=true).observe(canvas.parentElement)
  let ready=false
  device.lost.then(()=>canvas.dispatchEvent(new Event('coastlost')))
  addEventListener('pagehide', event => {
    if (event.persisted) return
    stopped = true
    app.dispose()
    exec.dispose()
    device.destroy()
  })
  async function tick(time) {
    if (stopped) return
    if (!exec.due(time)) return requestAnimationFrame(tick)
    try {
      if (resized) app.resize(canvas.parentElement.clientWidth, canvas.parentElement.clientHeight)
      resized = false
      const lost = exec.lost()
      if(!advance(app,time))return requestAnimationFrame(tick)
      const header = app.frame(time)
      // The app saw the device loss in this frame. It cannot draw again.
      if (lost) { stopped = true; return }
      const waiting = exec.execute(header)
      if (waiting) await waiting
      if(!ready){
        const cmds=new Uint32Array(app.memory.buffer,header[10],header[12])
        const draws=new Set()
        for(let i=0;i<cmds.length;){const n=cmds[i]>>>8;if(!n)throw Error("Invalid command");if([29,30].includes(cmds[i]&255))draws.add(cmds[i+1]);i+=n}
        if([2620761,94986,36,740640].every(n=>draws.has(n))){await device.queue.onSubmittedWorkDone();ready=true;canvas.closest('.coast').classList.add('live')}
      }
    } catch (error) {
      return stopped || fail(error)
    }
    if (!stopped) requestAnimationFrame(tick)
  }
  return ()=>requestAnimationFrame(tick)
}
