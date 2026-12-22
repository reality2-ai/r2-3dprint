import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'

export function mount(root,models,board='B16',mode='case'){
const stage=root.querySelector('#stage'),scene=new T.Scene()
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
const keyed=!!models.keeper
const descriptions={
  holder:'The top is raised to show the two catches and the copper exits at both sides of each end bar. The 2 mm bars grow outwards to keep the cell spacing.',
  empty:'The four short posts carry the PCB. The rounded corners are open and the inner wall slopes up to the gasket groove.',
  front:'Print the tree flat in a second colour. Press the outer leaves into the recess to engage both catches.',
  case:'Two hooks on each long side and one on each short end engage the rim. Press down near a hook and pull the ridged tab out to release.',
  joint:'The outer leaf bends away from the rim. Its toe sits below the skirt, outside the red tube seal.',
  inside:'Four M3 × 10 screws secure the board. The brown line marks the gasket. Internal wiring is omitted.',
  all:'The lid and solar mount have no loose fasteners. Drag to rotate and scroll to zoom.',
  solar:'The tracks carry the panel. Twelve flexible catches retain the slides. Choose a detail below to see each joint.',
  explode:'The front tree clips in separately. The hooks stay attached to the lid, end shoes, risers and panel rails.',
  shoe:'Pull the centre grip on each shoe out to release the carrier. Pull both lower tabs out together to slide a shoe off its two sockets.',
  riser:'Cut through the riser and its tracks. Lift the right tab to free the foot. Press the left tab down to free the upper frame.',
  rail:'Cut through one edge rail. Pull the middle of the spring outwards to clear the frame socket.'
}
const cartridge = /^A3(Sensor|ADXL|LIS|Hood|CapFix|Gasket|PodPort)/
let travel,cutaway,podTravel
if(keyed){
  const label=document.createElement('label')
  label.hidden=true
  label.textContent='Lift and slide '
  label.style.cssText='position:absolute;bottom:6px;left:8px;background:#fff;padding:6px 10px;border-radius:8px'
  travel=document.createElement('input')
  travel.type='range'
  travel.max='180'
  travel.value='180'
  travel.style.verticalAlign='middle'
  travel.oninput=()=>{placeLid();draw()}
  label.append(travel)
  stage.append(label)
  const slide=document.createElement('label')
  slide.style.cssText=label.style.cssText
  slide.hidden=true
  podTravel=document.createElement('input')
  podTravel.type='range'
  podTravel.max='96'
  podTravel.value='0'
  podTravel.style.verticalAlign='middle'
  podTravel.oninput=()=>{
    const moving=Number(podTravel.value)>0
    if(moving!==slide.classList.contains('moving')){
      slide.classList.toggle('moving',moving)
      view()
    }else{placeCartridge();draw()}
  }
  slide.append('Withdraw PCB ',podTravel)
  stage.append(slide)
  const detail=document.createElement('label')
  detail.hidden=true
  detail.style.cssText='position:absolute;top:6px;left:8px;background:#fff;padding:6px 10px;border-radius:8px;cursor:pointer'
  cutaway=document.createElement('input')
  cutaway.type='checkbox'
  cutaway.onchange=()=>view()
  detail.append(cutaway,' Show cutaway')
  stage.append(detail)
  root.querySelector('header small').textContent='MARIKONODE 73  /  KEYED PROTOTYPE'
  root.querySelector('h1').textContent='Clip-on lid and keyed solar mount'
  root.querySelector('[data-mode=case]').textContent='Lid clips'
  root.querySelector('[data-mode=shoe]').textContent='Side piece'
  root.querySelector('#tint').parentElement.lastChild.textContent=' Highlight catches'
  for(const [mode,text,after] of [['access','Lid access','case'],['foot','Foot','shoe'],['key','Key','foot'],['keeper','Keeper','riser'],['antenna','Antenna clip','key'],['pod','A3 pod','antenna']]){
    const button=document.createElement('button')
    button.dataset.mode=mode
    button.textContent=text
    root.querySelector('[data-mode='+after+']').after(button)
  }
  const nav=root.querySelector('[data-angle="45"]').parentElement
  for(const [heading,text] of [['L','Left · Service'],['A','Away'],['R','Right · RF']]){
    const button=document.createElement('button')
    button.dataset.heading=heading
    button.textContent=text
    nav.append(button)
  }
  root.querySelector('#frontColour').parentElement.lastChild.textContent=' Glue-in tree'
  Object.assign(descriptions,{
    front:'Dry fit the tree against the six stops. Apply small dots of glue in the deeper recess, clear of the stops. The face should sit flush.',
    pod:'A3 bench fit · Closed roof and back. Slide the PCB, RJ45 and sealed floor out from below. Show cutaway reveals both sensors. No Ethernet or PoE.',
    antenna:'The gold brace clips behind both solar uprights. Swing the antennas into the open jaws. Select Show cutaway to see the hooks.',
    access:'Move the slack lead towards USB and remove all eight lid clips. Lift the lid 8 mm, then slide it 150 mm towards the tree logo. Leave all four solar keys in place.',
    case:'Eight removable ribbed clips hold the lid over the gasket. Fit three along each long side and one on each end.',
    joint:'The short toe seats in the outer wall. Squeeze the lid down and press the upper jaw over the bevel. The red tube stays inside the clip.',
    all:'Eight clips secure the lid. Four keys lock the solar carrier and two keepers secure the upper frame. Select a joint for a closer look.',
    solar:'Slide both side pieces into the case, fit the carrier and press in four keys. Fit the risers and secure the empty frame with two keepers before adding the panel.',
    explode:'The eight lid clips release separately. Four keys lift out of the carrier and two keepers release the high end of the frame.',
    shoe:'The two flared feet slide sideways under the case shoulders. Pull both lower tabs clear to release the side piece once the carrier is off.',
    foot:'The case captures the foot above and below to prevent tipping. Turn the opposite side piece 180°.',
    key:'Each split key passes through the guide, carrier and shelf. Its shoulders open underneath. Fit two at each end before installing the risers.',
    riser:'Remove the panel and keeper first. Press the upper tab down to release the upper frame. Lift the lower tab to release the riser foot.',
    keeper:'Slide the keeper onto the bridge edge of the empty frame. Start slightly low so the long jaw clears the tab, then lift it to seat. Remove the panel and lift the top arm to release.',
    rail:'Pull both 3.4 mm springs outwards to clear the square catches. Slide the rails and panel together towards the logo.'
  })
}
// Mask the flexures on their parent meshes in un-exploded CAD coordinates.
// A highlight never creates another part or a separate printable body.
const tint={value:true}
root.querySelector('#tint').onchange=e=>{tint.value=e.target.checked;draw()}
function highlight(m,group){
  const k=m.name.replace(/^[ALR](15|25|45)/,'')
  const pose=m.name.match(/^([ALR])(15|25|45)/)||group.match(/^riser([LR]?)(15|25|45)/)
  const degrees=Number(pose?.[2]||25)
  const roll=pose?.[1]==='L'?1:pose?.[1]==='R'?-1:0
  const angle=degrees*Math.PI/180
  const mask=
    keyed && /^(Clip|Key|Keeper)/.test(k)?'true':
    keyed && /^(Lid|Cap)/.test(k)?null:
    keyed && /^(End|Shoe)/.test(k)?'abs(p.y)>85.0 && p.z<76.1 && (p.x*sign(p.y)<-43.3 || (p.x*sign(p.y)>24.0 && p.x*sign(p.y)<32.7))':
    group.startsWith('keeper')?null:
    k==='Batterybase'?(group==='B14'?
      'abs(p.y+26.7)<3.05 && abs(p.x+6.7)>17.5 && p.z>47.48 && p.z<51.2':
      'abs(p.y+17.2)<3.05 && abs(p.x)>27.5 && p.z>46.28 && p.z<50.0'):
    /^(Lid|LidBody|Cap)$/.test(k)?'abs(p.x)>64.0 || abs(p.y)>88.6 || p.z < 63.4 || (p.z < 66.0 && (abs(p.x)>61.1 || abs(p.y)>85.6) && max(abs(p.x)-61.0,abs(p.y)-85.5)>p.z-63.0)':
    /^(End|Shoe)/.test(k)?'((abs(p.y)>86.3 && p.z>83.72 && p.z<88.28 && abs(p.x)<40.0) || (p.z<76.1 && ((p.x*sign(p.y)<-43.3) || (p.x*sign(p.y)>24.0 && p.x*sign(p.y)<32.7))))':
    /^(Riser|Support)/.test(k)?(roll?`(p.y*${-roll}.0>53.0 || u.y*${-roll}.0< -44.0)`:'(p.x>53.0 || u.x< -44.0)'):
    k==='Rail'?'p.x>2.0 && p.x<82.0 && p.y>85.2 && p.z>9.5 && p.z<13.6':
    /^Rail[01]$/.test(k)?'abs(u.y)>85.2 && u.z>9.5 && u.z<13.6 && (u.y>0.0 ? u.x>2.0 && u.x<82.0 : u.x > -46.0 && u.x<34.0)':null
  if(!mask)return
  const mat=m.material=m.material.clone()
  mat.customProgramCacheKey=()=>mask+degrees+":"+roll
  mat.onBeforeCompile=shader=>{
    shader.uniforms.showTabs=tint
    shader.vertexShader='varying vec3 posCAD;\n'+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nposCAD=vec3(position.x,-position.z,position.y)*1000.0;')
    shader.fragmentShader='varying vec3 posCAD; uniform bool showTabs;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec3 p=posCAD;
      float h=p.z-${127+(keyed?10:0)+90*Math.sin(angle)+(degrees===45?8:0)};
      vec3 u=${roll
        ? `vec3(p.x,${Math.cos(angle)}*p.y+(${roll*Math.sin(angle)})*h,${Math.cos(angle)}*h-(${roll*Math.sin(angle)})*p.y)`
        : `vec3(${Math.cos(angle)}*p.x-${Math.sin(angle)}*h,p.y,${Math.sin(angle)}*p.x+${Math.cos(angle)}*h)`};
      if(showTabs && (${mask}))diffuseColor.rgb=vec3(1.0,.248,.021);
    `)
  }
}
const assembled={},loader=new GLTFLoader()
let angle='25',heading='A',model
function draw(){renderer.render(scene,camera)}
const frontColour=root.querySelector('#frontColour'),lidColour=root.querySelector('#lidColour')
frontColour.onchange=lidColour.onchange=()=>view(true)
function placeCartridge(){
  if(mode!=='pod'||!podTravel||!model)return
  model.traverseVisible(m=>{
    if(m.isMesh&&cartridge.test(m.name))m.position.y=-Number(podTravel.value)/1000
  })
}
function placeLid(){
  if(mode!=='access'||!travel||!model)return
  const t=Number(travel.value)
  model.traverseVisible(m=>{
    if(m.isMesh&&m.name.startsWith('Lid'))
      m.position.set(Math.max(0,t-30)/1000,.008*Math.min(t/30,1),0)
  })
}
function view(keepCamera=false){
  if (!assembled[board]) return
  if(travel)travel.parentElement.hidden=mode!=='access'
  const podButton=root.querySelector('[data-mode=pod]')
  if(podButton)podButton.hidden=board!=='B16'
  if(board==='B14'&&mode==='pod')mode='all'
  if(podTravel)podTravel.parentElement.hidden=mode!=='pod'||cutaway.checked
  const withdrawing=mode==='pod'&&!cutaway.checked&&Number(podTravel.value)>0
  if(cutaway)cutaway.parentElement.hidden=!['antenna','pod'].includes(mode)
  const section=mode==='antenna'&&cutaway?.checked
  renderer.toneMapping=mode==='empty'?T.LinearToneMapping:T.NoToneMapping
  renderer.toneMappingExposure=mode==='empty'?2.0:1
  if (model) scene.remove(model)
  const side=heading!=='A'
  const detail=mode==='riser' && (side||angle!=='25')?mode+(side?heading:'')+angle:
    mode==='keeper' && side?mode+heading:mode
  model=assembled[section?'antenna'+board:detail]||assembled[board]
  if(model===assembled[board])model.add(assembled.extra)
  scene.add(model)
  const bounds=new T.Box3()
  model.traverse(m=>{
    if(!m.isMesh)return
    const variant=m.name.match(/^[ALR](15|25|45)/)?.[0]||'A25'
    const k=m.name.replace(/^[ALR](15|25|45)/,''), solar=/^(AntennaBrace|PV|Shoe|Riser|Frame|Rail|Carrier|Key|Keeper)/.test(k)
    m.visible=mode==='solar'?solar:mode==='case'||mode==='front'||mode==='inside'?!solar:true
    if(model===assembled[board] && /^(Riser|Frame|Rail|PV|Keeper)/.test(k) && variant!==heading+angle)m.visible=false
    if(k.startsWith('A3'))m.visible=mode==='all'
    if(mode==='pod'){
      m.visible=/^A3(Pod|Sensor|Hood|Lugs|CapFix|Gasket|ADXL|LIS|Jumper_A3)/.test(k)
      if(withdrawing&&k.startsWith('A3Jumper_A3'))m.visible=false
      if(cutaway.checked&&/^(A3Pod_Sleeve|A3Jumper_A3|A3Lugs)/.test(k))m.visible=false
    }
    if(mode==='holder')m.visible=k.startsWith('Battery')
    if(mode==='empty')m.visible=k==='Case'||k==='FrontTree'
    if(k==='FrontTree')m.visible &&= frontColour.checked
    if(k.startsWith('Lid'))m.visible &&= (k!=='Lid')===lidColour.checked
    if(mode==='inside'&&/^(Lid|Clip)/.test(k))m.visible=false
    if(k==='PVService'&&mode!=='access')m.visible=false
    if(mode==='access'&&/^(Clip|PVCable)/.test(k))m.visible=false
    if(mode==='explode'&&k==='PVCable')m.visible=false
    m.position.set(0,mode==='holder'&&k==='Batteryframe'?.024:0,0)
    if(withdrawing&&cartridge.test(k))m.position.y=-.096
    // Fit the camera to the fully open lid so the slider never pushes it off screen.
    if(mode==='access'&&k.startsWith('Lid'))m.position.set(.15,.008,0)
    if(mode==='explode'){
      const sign=k.endsWith('0')?1:-1
      if(k.startsWith('Lid'))m.position.y=.076
      else if(k.startsWith('Clip')){
        const end=k.endsWith('3'),side=k[4]==='0'?1:-1
        m.position.set(end?0:side*.041,.076,end?-side*.04:0)
      }
      else if(k.startsWith('Key'))m.position.set(0,.17,k[3]==='0'?-.036:.036)
      else if(k.startsWith('Keeper'))m.position.set(side?(heading==='L'?sign:-sign)*.048:-.048,.245,side?0:-sign*.016)
      else if(k==='AntennaBrace')m.position.set(0,.109,-.107)
      else if(k==='FrontTree')m.position.x=.062
      else if(k==='Seal')m.position.y=.025
      else if(k.startsWith('Shoe'))m.position.set(0,.109,-sign*.035)
      else if(k==='Carrier')m.position.y=.143
      else if(k.startsWith('Riser'))m.position.y=.172
      else if(k==='Frame')m.position.y=.219
      else if(k.startsWith('Rail'))m.position.set(0,.272,-sign*.05)
      else if(k.startsWith('PV'))m.position.y=.318
    }
    if(m.visible)bounds.expandByObject(m,true)
  })
  if(keepCamera){placeLid();placeCartridge();draw();return}
  const centre=bounds.getCenter(new T.Vector3())
  const direction=withdrawing?[1,-.13,.44]:mode==='pod'?(cutaway.checked?[1,.09,.22]:[1,-.72,.65]):section?[-.08,1,-.33]:mode==='antenna'?[-.55,.46,-1]:mode==='access'?[.46,.32,-1]:mode==='foot'?[1,.06,-.08]:mode==='key'?[.12,.06,-1]:mode==='keeper'?[-.12,.08,1]:mode==='holder'?[1,.45,.54]:mode==='empty'?[.18,1,.035]:mode==='front'?[1,.06,.02]:mode==='shoe'?[-.28,.38,-1]:mode==='riser'?(side?[1,.13,-.12]:[.03,.05,1]):mode==='rail'?[.07,1,-.35]:mode==='joint'?[.22,.15,1]:mode==='inside'?[.28,1,.2]:mode==='solar'?[.7,-.75,1]:mode==='case'?[1,.43,.54]:[1,.52,.92]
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
  if(mode==='antenna'&&!section){
    centre.set(0,.080,-.105)
    dist=Math.max(.173,.215/camera.aspect)
  }
  if(mode==='front'){
    centre.set(.053,.034,0)
    dist=Math.max(.149,.294/camera.aspect)
  }
  camera.position.copy(centre).addScaledVector(back,dist)
  controls.target.copy(centre)
  controls.update()
  root.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.board===board||b.dataset.mode===mode||b.dataset.angle===angle||b.dataset.heading===heading)))
  const low=heading==='L'?'the service ports':'the antennas'
  root.querySelector('#description').textContent=side && ['solar','all','riser'].includes(mode)
    ? 'Turn the same two risers so the low ends face '+low+'. '+(heading==='R'?'Fit the empty frame before attaching the antennas. ':'')+'Slide the panel in from the logo side.'
    : side && mode==='keeper'?'Use the two slots at the high end. Slide one keeper in from the logo side and one from the bridge side. The raised pad goes under the tab.'
    : mode==='antenna'?(section?'The two inner hooks catch behind the uprights. Squeeze the tips together to release the brace.':descriptions.antenna)
      +(board==='B14'?' The Wi-Fi cradle stays empty on B14.':'')
    : mode==='holder'&&board==='B14'?'The USB plug stays on the fixed two-cell base when you lift the top. Keep the wires clear of the catch. Wire colours are illustrative.'
    : withdrawing?'Unplug and release both tabs. The board, RJ45 and recessed floor slide down together. The one-piece sleeve stays bolted to the plate.'
    : descriptions[mode]
  if(withdrawing)placeCartridge()
  placeLid()
  draw()
}
function resize(){
  if(!stage.clientWidth||!stage.clientHeight)return
  camera.aspect=stage.clientWidth/stage.clientHeight
  renderer.setSize(stage.clientWidth,stage.clientHeight,false)
  camera.updateProjectionMatrix()
  view()
}
root.querySelectorAll('button').forEach(b=>b.onclick=()=>{
  board=b.dataset.board||board
  mode=b.dataset.mode||mode
  if(b.dataset.angle||b.dataset.heading){
    angle=b.dataset.angle||angle
    heading=b.dataset.heading||heading
    if(!['all','solar','explode','riser','access','antenna'].includes(mode))mode='all'
  }
  view()
})
new ResizeObserver(resize).observe(stage)
return Promise.all(Object.entries(models).map(async ([key,buffer])=>{
  const data=Uint8Array.from(atob(buffer),c=>c.charCodeAt(0))
  assembled[key]=(await loader.parseAsync(data.buffer,'')).scene
  const materials=new Set()
  assembled[key].traverse(m=>{
    if(!m.isMesh)return
    // The R7 cells sit flush with the laminate. Resolve coincident faces
    // in the depth buffer without moving the CAD surface.
    if(m.name.endsWith('PVCells')){
      m.material=m.material.clone()
      m.material.polygonOffset=true
      m.material.polygonOffsetFactor=-1
      m.material.polygonOffsetUnits=-1
    }
    highlight(m,key)
    if(materials.has(m.material))return
    materials.add(m.material)
    m.material.flatShading=true
    m.material.color.convertSRGBToLinear()
  })
})).then(()=>{root.querySelector('#status').remove();resize()})
}
