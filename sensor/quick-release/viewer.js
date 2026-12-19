import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'

const stage=document.querySelector('#stage'),scene=new T.Scene()
const renderer=new T.WebGLRenderer({antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(devicePixelRatio,2))
stage.appendChild(renderer.domElement)
const camera=new T.PerspectiveCamera(35,1,.002,12)
const controls=new OrbitControls(camera,renderer.domElement)
controls.minDistance=.023
controls.maxDistance=3
controls.addEventListener('change',draw)
const sun=new T.DirectionalLight(0xfff6e9,1.76)
sun.position.set(3,5,1)
const bounce=new T.DirectionalLight(0xcbe9ff,.86)
bounce.position.set(-2,1,-4)
scene.add(sun,bounce,new T.HemisphereLight(0xfffcf4,0xbac8c4,1.45))
const descriptions={
  case:'Eight orange clips grip the rim outside the seal. Remove the solar assembly before releasing the clips.',
  joint:'Section through a side clip. The orange toe hooks into the blind pocket below the rim. The red gasket sits further inboard.',
  inside:'Four M3 × 10 screws hold the board. The rust-coloured line shows the seal path. Internal wiring is omitted.',
  all:'Ten yellow pull pins retain the sliding solar joints. Drag to rotate and scroll to zoom.',
  solar:'Two identical rails grip the panel. Remove their side pins first to expose the two frame locks.',
  explode:'Parts are separated for inspection. Orange clips close the lid. Yellow pins lock the slides.'
}
const assembled={},loader=new GLTFLoader()
let board='B16',mode='case',model
function draw(){renderer.render(scene,camera)}
function view(){
  if (!assembled[board]) return
  if (model) scene.remove(model)
  scene.add(model=assembled[mode==='joint'?'joint':board])
  const bounds=new T.Box3()
  model.traverse(m=>{
    if(!m.isMesh)return
    const k=m.name, solar=/^(PV|Shoe|Deck|Foot|Riser|Frame|Rail|Carrier)/.test(k)
    m.visible=mode==='solar'?solar:mode==='case'||mode==='inside'?!solar:true
    if(mode==='inside'&&/^(Lid|Clasp)/.test(k))m.visible=false
    if(mode==='explode'&&k==='PVCable')m.visible=false
    m.position.set(0,0,0)
    if(mode==='explode'){
      const sign=k.endsWith('0')?1:-1
      if(k.startsWith('Clasp')){
        const side=k.at(-2)==='0'?1:-1
        if(k.endsWith('3')) m.position.z=-side*.040
        else m.position.x=side*.040
        m.position.y=.04
      }else if(k==='Lid')m.position.y=.076
      else if(k==='Seal')m.position.y=.025
      else if(k.startsWith('Shoe'))m.position.set(0,.109,-sign*(k.includes('Pin')?.080:.035))
      else if(k.startsWith('DeckPin'))m.position.set(0,.109,-sign*.080)
      else if(k==='Carrier')m.position.y=.143
      else if(k.startsWith('FootPin'))m.position.set(0,.208,-sign*.025)
      else if(k.startsWith('Riser'))m.position.y=.172
      else if(k==='Frame')m.position.y=.219
      else if(k.startsWith('FramePin'))m.position.set(.015,.247,0)
      else if(k.startsWith('Rail'))m.position.set(0,.272,-sign*(k.includes('Pin')?.090:.05))
      else if(k.startsWith('PV'))m.position.y=.318
    }
    if(m.visible)bounds.expandByObject(m,true)
  })
  const centre=bounds.getCenter(new T.Vector3())
  const direction=mode==='joint'?[.22,.15,1]:mode==='inside'?[.28,1,.2]:mode==='solar'?[.7,-.75,1]:mode==='case'?[1,.53,.76]:[1,.52,.92]
  // Fit the visible vertices in camera space with a small margin on each side.
  const back=new T.Vector3(...direction).normalize()
  const right=new T.Vector3().crossVectors(camera.up,back).normalize()
  const up=new T.Vector3().crossVectors(back,right)
  const slope=Math.tan(camera.fov*Math.PI/360)*.88
  const point=new T.Vector3()
  let dist=0
  model.traverseVisible(m=>{
    if(!m.isMesh)return
    const positions=m.geometry.attributes.position
    for(let i=0;i<positions.count;i++){
      point.fromBufferAttribute(positions,i).applyMatrix4(m.matrixWorld).sub(centre)
      dist=Math.max(dist,point.dot(back)+Math.max(Math.abs(point.dot(right))/camera.aspect,Math.abs(point.dot(up)))/slope)
    }
  })
  camera.position.copy(centre).addScaledVector(back,dist)
  controls.target.copy(centre)
  controls.update()
  document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.board===board||b.dataset.mode===mode)))
  document.querySelector('#description').textContent=descriptions[mode]
  draw()
}
function resize(){
  camera.aspect=stage.clientWidth/stage.clientHeight
  renderer.setSize(stage.clientWidth,stage.clientHeight,false)
  camera.updateProjectionMatrix()
  view()
}
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{
  board=b.dataset.board||board;mode=b.dataset.mode||mode;view()
})
new ResizeObserver(resize).observe(stage)
Promise.all(Object.entries(models).map(async ([key,buffer])=>{
  const data=Uint8Array.from(atob(buffer),c=>c.charCodeAt(0))
  assembled[key]=(await loader.parseAsync(data.buffer,'')).scene
  const materials=new Set()
  assembled[key].traverse(m=>{
    if(!m.isMesh||materials.has(m.material))return
    materials.add(m.material)
    m.material.flatShading=true
    m.material.color.convertSRGBToLinear()
  })
})).then(()=>{document.querySelector('#status').remove();resize()})
