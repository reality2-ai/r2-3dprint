import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'

const $=s=>document.querySelector(s)
const canvas=$('canvas'),scene=new T.Scene(),camera=new T.PerspectiveCamera(30,1,.1,3000)
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.8))
const controls=new OrbitControls(camera,canvas)
controls.minDistance=18;controls.maxDistance=1300
const light=new T.DirectionalLight(0xfff7e5,2.15)
light.position.set(3,4,-2)
const side=new T.DirectionalLight(0xf2f7ff,1.4)
side.position.set(-1,2,3)
scene.add(light,side,new T.HemisphereLight(0xffffff,0xcbd6d0,1.8))
const paint=()=>renderer.render(scene,camera)
controls.addEventListener('change',paint)
const views=[...document.querySelectorAll('header button')],steps=[...document.querySelectorAll('footer button')]
let mode=location.hash==='#antenna'?6:0,step=location.hash==='#lid'?4:2,model
const copy=[
  ['Slide each side piece home','Hold both release tabs clear. Slide both feet sideways into the case until they stop, then let the tabs engage. Rotate the second piece 180°.'],
  ['Slide the carrier towards the bridge','The two end guides engage together. Each return lip wraps around the raised ridge to prevent spreading.'],
  ['Fit four identical keys','Seat the carrier against its stops. Press two keys into each end from above before fitting the risers.'],
  ['The locked assembly','The carrier joins the two ends. Each side piece would have to slide in the opposite direction to its partner to come off.'],
  ['Remove the lid with the solar kit attached','Ease the slack lead to the USB side and take off all eight lid clips. Lift the lid 8 mm, then slide it 150 mm towards the tree. Keep the gasket seated.'],
  ['Upper and lower shoulders','The blue foot is wider inside the green socket. The top shoulder resists tipping outwards, even before the carrier goes on.'],
  ['Two opposing 45° faces','The green carrier rests on the blue shelf. The return lip reaches over the ridge to hold the side piece against the carrier.'],
  ['A removable cross key','The orange key passes through the upper guide, carrier and lower shelf. The split tips expand in the recess below.'],
  ['Lock the frame to each riser','Start each orange keeper slightly low, then slide the longer jaw under the blue release tab. Lift the keeper to seat its top catch. Fit both clips before adding the panel.'],
  ['Seat both rail catches','Fit the rails to the panel, pull both blue springs outwards and slide the pair onto the green frame. Let each square catch drop into its pocket.'],
  ['Antenna clip · cutaway','The gold brace snaps behind both uprights. Swing the shafts into the open jaws. The Wi-Fi cradle stays empty on B14.']
]
const colours={Brace:0xe59724,Posts:0x337773,LoRa:0x253642,WiFi:0x253642,Radio:0x253642,Lead:0xd67538,Seal:0xc56433,Board:0xf5eee4,Skin:0x2d3548,Cells:0x172139,Junction:0x253749,Frame:0x54ad91,Keeper:0xff922d,Riser:0x335072,Rail:0x447bb0,Case:0x276561,Shoe:0x335072,Carrier:0x54ad91,Key:0xff922d,Lid:0xf6efda,Clip:0xd67538,Tree:0xf6efda}
const travel=$('#travel input')
function moveLid(){
  const t=Number(travel.value)
  model.getObjectByName('Lid').position.set(Math.max(0,t-30),8*Math.min(t/30,1),0)
  paint()
}
travel.oninput=moveLid
function show(){
  if(!model)return
  const service=!mode && step===4
  $('#travel').hidden=!service
  const prefix=['','Foot','Ridge','Lock','Catch','Tongue','Antenna'][mode]
  for(const o of model.children){
    const name=o.name,part=name.replace(/^(Service|Foot|Ridge|Lock|Catch|Tongue|Antenna)/,'').replace(/[0-9]+$/,'')
    o.visible=mode?name.startsWith(prefix):!/^(Foot|Ridge|Lock|Catch|Tongue|Antenna)/.test(name)
    if(name==='Brace'&&mode===6)o.visible=true
    if(name.startsWith('Service'))o.visible=service
    if(service && part==='Clip')o.visible=false
    if(!o.visible)continue
    if(!o.userData.painted){
      o.material=new T.MeshStandardMaterial({color:colours[part],roughness:.69,flatShading:true})
      o.userData.painted=true
    }
    o.position.set(0,0,0)
    if(!mode){
      if(part==='Brace')o.visible=step>=3
      if(part==='Carrier'){o.visible=step>0;o.position.x=step===1?64:0}
      if(part==='Key'){o.visible=step>1;o.position.y=step===2?29:0}
    }
  }
  if(service)moveLid()
  const [title,desc]=copy[mode?mode+4:step]
  $('h2').textContent=title;$('p').textContent=desc
  views.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===mode)))
  steps.forEach((b,i)=>b.setAttribute('aria-pressed',String(!mode&&i===step)))
  const w=canvas.clientWidth,h=canvas.clientHeight
  renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()
  const [centre,direction,height,width]=service?[[52,116,0],[.47,.33,-1],376,462]:[
    [[step===1?28:0,54,0],[1,.83,-.95],272,step===1?388:320],
    [[36,42,-87],[1,.06,-.08],53,42],
    [[1,96,-88],[1,.1,-.22],33,40],
    [[22,97,-80],[.12,.06,-1],36,43],
    [[-72,9,-73.5],[-.12,.08,1],55,74],
    [[42,10,-83],[0,1,.12],38,108],
    [[0,83,-105],[-.08,1,-.33],65,123]][mode]
  controls.target.fromArray(centre)
  camera.position.fromArray(direction).setLength(Math.max(height,width/camera.aspect)/(2*Math.tan(Math.PI/12))).add(controls.target)
  controls.update();paint()
}
views.forEach((b,i)=>b.onclick=()=>{mode=i;show()})
steps.forEach((b,i)=>b.onclick=()=>{mode=0;step=i;show()})
$('#reset').onclick=show
new ResizeObserver(show).observe(canvas)
new GLTFLoader().parseAsync(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer,'').then(g=>{
  model=g.scene;model.children.forEach(m=>m.geometry.scale(1000,1000,1000))
  scene.add(model);show()
}).catch(()=>{$('#view').textContent='Cannot load this model. Check WebGL 2 support.'})
