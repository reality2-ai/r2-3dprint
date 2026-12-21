import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
const el=s=>document.querySelector(s), canvas=el('canvas'), range=el('input'), play=el('#play')
const stepButtons=[...document.querySelectorAll('.row button')]
const views=[...document.querySelectorAll('[data-view]')]
const v=(...p)=>new T.Vector3(...p)
const rad=T.MathUtils.degToRad,clamp=n=>Math.min(1,Math.max(0,n))
async function init(){
  const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true})
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.8))
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(30,1,1,4000)
  const controls=new OrbitControls(camera,canvas)
  controls.minDistance=42;controls.maxDistance=1700
  let pending=0
  function draw(){
    if(!pending)pending=requestAnimationFrame(()=>{pending=0;renderer.render(scene,camera)})
  }
  controls.addEventListener('change',draw)
  const sun=new T.DirectionalLight(0xfff9ed,2.1)
  sun.position.set(315,450,198)
  sun.target.position.set(0,65,0)
  Object.assign(sun.shadow.camera,{left:-195,right:195,top:205,bottom:-205,near:80,far:950})
  sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.14;sun.shadow.bias=-.000085
  sun.castShadow=true
  const fill=new T.DirectionalLight(0xe6f5ff,1.4);fill.position.set(-2,1,-3)
  scene.add(sun,sun.target,fill,new T.HemisphereLight(0xfffff8,0xe1ecf2,1.7))
  const parse=async data=>(await new GLTFLoader().parseAsync(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer,'')).scene
  const [body,parts]=await Promise.all([parse(cad),parse(latch)])
  const solar=[],p={}
  const colors={Shell:0x19635e,Cap:0xf1ecda,Handle:0xe46d29,Link:0x263e46,Axle:0xa6b6b8,Crown:0xb3c2c3,Stud:0xbbc9cc,FrontTree:0xfff7df}
  for(const obj of [...body.children,...parts.children]){
    const n=obj.name
    if(!obj.isMesh||n==='Case'||n==='Lid')continue
    if(/^(Shoe|Riser|Carrier|Frame|Rail|PV)/.test(n))solar.push(obj)
    obj.geometry.scale(1000,1000,1000)
    const metal=/^(Stud|Axle|Crown)$/.test(n)
    let col=new T.Color(colors[n]||0xffffff)
    if(!colors[n])col=obj.material.color.clone().convertSRGBToLinear()
    obj.material=new T.MeshStandardMaterial({color:col,flatShading:true,metalness:metal?.4:.025,roughness:metal?.32:.65})
    obj.castShadow=obj.receiveShadow=true
    p[n]=obj;scene.add(obj)
  }
  const a=v(69,43,0), b=v(69,68,0), axis=v(0,0,1),hinge=v(-71,62,0)
  const c=v(69-7.5*Math.sin(rad(14)),43-7.5*Math.cos(rad(14)),0)
  const len=c.distanceTo(b), angle=q=>Math.atan2(q.y,q.x),bearing=angle(b.clone().sub(c))
  function turn(mesh,point,to,theta){
    mesh.rotation.z=theta
    mesh.position.copy(to).sub(point.clone().applyAxisAngle(axis,theta))
  }
  let view='front',t=0,anim=0
  const notes=[
    ['Two front levers secure the lid','The dark links hold the crossbars in the lid saddles. Each orange lever closes just past centre. Seal compression still needs testing.'],
    ['Flip the levers out','The lower pins move through centre and rise, taking tension off the crossbars.'],
    ['Swing the links clear','The crossbars lift over the lips of the two saddles. The rear hooks still hold the lid.'],
    ['Lift from the front','Two fixed hooks turn on the rear crossbars. The gasket stays in its groove on the case.']
  ]
  function pose(value){
    t=value;range.value=Math.round(t*100)
    const flip=clamp(t),release=clamp(t-1),lift=clamp(t-2)
    const theta=rad(82*flip)
    const pin=c.clone().sub(a).applyAxisAngle(axis,theta).add(a)
    const top=v(b.x,pin.y+Math.sqrt(len*len-(b.x-pin.x)**2),0)
    const swing=angle(top.clone().sub(pin))-bearing-rad(68*release)
    // The short take-up at dead centre represents elastic deflection.
    for(const name of ['Handle','Stud'])turn(p[name],a,a,theta)
    for(const name of ['Link','Crown'])turn(p[name],c,pin,swing)
    turn(p.Cap,hinge,hinge,rad(76*lift))
    for(const obj of solar)obj.visible=view==='solar'
    const step=Math.round(t)
    const [title,desc]=view==='solar'?['With the solar mount fitted','Remove the solar carrier and both end shoes before opening. The opening sequence hides them to show the latch motion.']:
      view==='hooks'&&t<2?['Two fixed rear hooks','Each hook wraps around a crossbar outside the seal. Both stay engaged as the lid swings up.']:notes[step]
    el('h2').textContent=title;el('p').textContent=desc
    stepButtons.forEach((btn,i)=>btn.classList.toggle('active',step===i))
    play.textContent=anim?'Pause':t>=2.99?'Close lid':'Open lid'
    canvas.dataset.position=range.value
    draw()
  }
  function frame(){
    const w=canvas.clientWidth,h=canvas.clientHeight
    if(!w||!h)return
    renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()
    const [center,dir,height,width]={
      front:[[0,85,0],[1,.42,.65],288,312],
      lever:[[74,45,51],[.66,.22,1],96,108],
      hooks:[[-69,62,61],[-.71,.38,1],76,97],
      solar:[[0,82,18],[1,.44,.86],365,395]
    }[view]
    controls.target.fromArray(center)
    camera.position.fromArray(dir).setLength(Math.max(height,width/camera.aspect)/(2*Math.tan(rad(15)))).add(controls.target)
    controls.update();draw()
  }
  function stop(){cancelAnimationFrame(anim);anim=0}
  function choose(key){
    stop();view=key
    views.forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.view===view)))
    pose(view==='solar'?0:t);frame()
  }
  function animate(end){
    if(view==='solar')choose('front')
    stop()
    if(matchMedia('(prefers-reduced-motion:reduce)').matches){pose(end);return}
    const from=t, start=performance.now()
    const tick=now=>{
      const fraction=clamp((now-start)/Math.max(220,Math.abs(end-from)*1450))
      anim=fraction<1?requestAnimationFrame(tick):0
      pose(from+(end-from)*fraction)
    }
    anim=requestAnimationFrame(tick)
  }
  views.forEach(btn=>btn.onclick=()=>choose(btn.dataset.view))
  el('#reset').onclick=frame
  stepButtons.forEach((btn,i)=>btn.onclick=()=>animate(i))
  range.oninput=()=>{const value=Number(range.value)/100;stop();if(view==='solar')choose('front');pose(value)}
  play.onclick=()=>{if(anim){stop();pose(t)}else animate(t>=2.99?0:3)}
  const key=location.hash.slice(1)
  choose(views.some(b=>b.dataset.view===key)?key:'front')
  new ResizeObserver(frame).observe(canvas)
  el('#state').hidden=true
}
init().catch(e=>{console.error(e);el('#state').textContent='Unable to display the model. Please enable WebGL 2.'})
