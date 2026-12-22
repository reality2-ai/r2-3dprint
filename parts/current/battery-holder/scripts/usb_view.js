import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'

async function run(){
 const renderer=new T.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,alpha:true})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 const scene=new T.Scene(), camera=new T.PerspectiveCamera(25,1,.1,1000)
 camera.up.set(1,0,0) // local X points to the positive cell ends
 const controls=new OrbitControls(camera,renderer.domElement)
 const top=new T.Group(),lead=new T.Group(),bottom=new T.Group()
 scene.add(top,bottom);bottom.add(lead)
 scene.add(new T.HemisphereLight(0xffffff,0xebf1ff,1.45))
 for(const [x,y,z,i] of [[60,-70,85,2.15],[-10,80,20,1.15],[-20,-20,-50,.6]]){
   const sun=new T.DirectionalLight(0xfffdf6,i)
   if(i>2){
     sun.castShadow=true
     sun.shadow.mapSize.set(2048,2048)
     Object.assign(sun.shadow.camera,{left:-80,right:80,bottom:-80,top:80,near:1,far:260})
     sun.shadow.normalBias=.045
   }
   sun.position.set(x,y,z);scene.add(sun)
 }
 function add(group,g,color,x,y,z){
   const m=new T.Mesh(g,new T.MeshStandardMaterial({color,roughness:.6}))
   m.castShadow=m.receiveShadow=true
   m.position.set(x,y,z);group.add(m);return m
 }
 const load=async i=>{
   const data=Uint8Array.from(atob(models[i]),c=>c.charCodeAt(0))
   const file=await new GLTFLoader().parseAsync(data.buffer,'')
   const g=file.scene.children[0].geometry.toNonIndexed()
   g.computeVertexNormals();return g
 }
 add(bottom,await load(0),0x16615e,0,0,0)
 add(top,await load(1),0xf1a345,0,41.5,20.7).rotation.x=Math.PI
 for(const y of [10.75,30.75]){
   for(const [r,h,x,col] of [[9.25,67,29.9,0x365165],[8.8,.6,-3.9,0xc3cbcd],[8.4,.75,63.75,0xdae0e3],[3,.45,64.35,0x758484]]){
     add(bottom,new T.CylinderGeometry(r,r,h,72),col,x,y,12.45).rotation.z=Math.PI/2
   }
 }
 // The shroud, pins and wire tails are illustrative. Keep the measured
 // envelope separate from the printed STL and omit any wiring assignments.
 const ivory=0xf3eee2
 add(lead,new T.BoxGeometry(1,4.5,10),ivory,43.5,-4.65,8.4)
 for(const side of [-1,1]){
   add(lead,new T.BoxGeometry(5,.5,10),ivory,46.5,-4.65+2*side,8.4)
   add(lead,new T.BoxGeometry(5,3.5,.5),ivory,46.5,-4.65,8.4+4.75*side)
 }
 for(let i=0;i<4;i++){
   const z=5.4+i*2
   add(lead,new T.BoxGeometry(4.2,.5,.5),0xa68546,46.1,-4.65,z)
   const path=new T.CatmullRomCurve3([[43,-4.65,z],[37,-5.4,z],[30,-8,z],[20,-9,z-1],[8,-9,z-1]].map(v=>new T.Vector3(...v)))
   add(lead,new T.TubeGeometry(path,32,.63,16,false),[0x383d40,0x27816c,0xf2ede4,0xb64731][i],0,0,0)
 }
 // Show the full-thickness root of the base extension.
 const fill=add(bottom,new T.BoxGeometry(7.22,1.19,3.22),0x94d858,45,-.575,1.6)
 fill.castShadow=false
 const draw=()=>renderer.render(scene,camera)
 controls.addEventListener('change',draw)
 const buttons=[...document.querySelectorAll('button')]
 let selected=location.hash==='#joint'?4:location.hash==='#top-off'?3:0
 function view(i){
   selected=i
   const joint=i===4,detail=i===1||i===2||joint,wide=innerWidth>680,off=i===3
   top.position.z=off?43:0;lead.visible=i!==2&&!joint
   fill.visible=joint;top.visible=!joint
   const info=[
     'With + at the top, the USB plug sits on the right side of the teal base.',
     'The 10 × 4.5 × 6 mm plug faces the positive end. Its wires run down past the catch.',
     'The outer lip flexes to release the plug. The standard orange top lifts off separately.',
     'Lift off the orange top to change the cells. The USB plug and leads stay on the base.',
     'Green marks the 3.2 mm thick joint. The gap above leaves 1.15 mm for the cell wall to flex.'
   ]
   document.querySelector('p').textContent=info[i]
   buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
   controls.target.set(...(joint?[45,wide?1:-1,6]:detail?[44,wide?5:-2,9]:[wide?(off?27:30):34,wide?(off?34:28):20,off?34:10]))
   const dir=new T.Vector3(...(joint?[.56,0,1]:detail?[i===1?1.4:.66,-1,i===2?1.55:.44]:off?[.33,-1,.64]:[.33,-.89,.93])).normalize()
   const distance=(joint?66:detail?97:off?270:239)*Math.max(1,.77/camera.aspect)
   camera.position.copy(controls.target).addScaledVector(dir,distance)
   controls.update();draw()
 }
 buttons.forEach((b,i)=>b.onclick=()=>view(i))
 function resize(){
   renderer.setSize(innerWidth,innerHeight)
   camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();view(selected)
 }
 addEventListener('resize',resize);resize();document.body.dataset.ready='yes'
}
run()
