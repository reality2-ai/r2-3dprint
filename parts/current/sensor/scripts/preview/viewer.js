import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js'
import {colourSelector} from './showcase/palette.js'
import {applyFinish,shadePodRecesses} from './showcase/finishes.js'
import {mountTree} from '../../tree-solar/view.js'

const el = s => document.querySelector(s)
const hash = location.hash.slice(1).replace(/^Screwless/i,'Clipped')
const start = hash==='PrintSnap'?'PrintSeat':hash
let splitPin = /SplitPin$/i.test(start)
const board = /B14/i.test(start)?'B14':'B16'
const defaultView = {access:4,solar:3,rail:5,exploded:1,shoes:2,inside:6,battery:7,
    board:8,mount:9,bracket:9,pod:10,slidepod:10,podopen:10,sensors:11,antenna:12,empty:13,lid:14,keeper:15,lugs:15,splitpin:15,padlock:15,drawing:9,drawingfit:9}
const initial = defaultView[start.replace(/^(Clipped)?(B14|B16)?/i,'').toLowerCase()] ?? 0
const rakTabs={RAK:'Assembled',RAKSolar:'Solar lid',RAKBelow:'Underneath',RAKCage:'Holder only',RAKParts:'Exploded',RAKLift:'Lift off',RAKKeeper:'Locking bar'};
let fullPlate=true;
const kitTabs={PrintBracket:'Assembled',PrintExploded:'Exploded',PrintBolt:'Bolt & nut',PrintThread:'Thread travel',PrintPlate:'Screw into plate',PrintJam:'Lock nut',PrintSeat:'Thread section',PrintPod:'A3 pod'};
const kitPair=['PrintBolt','PrintThread'];
function placePrintPart(p,id){
 // The GLB stores fitted coordinates. Start every pose from those vertices.
 p.position.set(0,0,0);
 p.quaternion.identity();
 if(view==='PrintExploded'){
   if(id==='Ends')p.position.x=p.name==='Ends_0'?-.025:.025;
   if(id==='Pin')p.position.y=-.047;
   if(id==="TestBack"||id==="TestBolts")p.position.y=.052;
   p.position.z=({Jam:.010,Nuts:.018,Strips:.042,Studs:.116,TestBack:.060,TestBolts:.102})[id]||0;
 }else if(view==='PrintJam'){
   if(id==='Plate')return;
   p.visible=p.visible&&p.name.endsWith('_0');
   if(id==='Jam'){
     // Wind the nut down the larger thread, with the bolt held seated.
     const remaining=4-Number(el('#turns').value);
     p.rotateZ(remaining*2*Math.PI);
     const axis=new T.Vector3(-.0375,.020,0);
     p.position.copy(axis).sub(axis.clone().applyQuaternion(p.quaternion));
     p.position.z=remaining*.0015;
   }
 }else if(view==='PrintPlate'){
   if(id==='Ends')p.position.x=p.name==='Ends_0'?-.022:.022;
   if(id==='Studs'){
     p.visible=p.visible&&p.name==='Studs_0';
     const turns=Number(el('#turns').value);
     p.rotateZ(-turns*2*Math.PI);
     const axis=new T.Vector3(-.0375,.020,0);
     p.position.copy(axis).sub(axis.clone().applyQuaternion(p.quaternion));
     p.position.z=(6.25-turns)*.00125;
   }
 }else if(kitPair.includes(view)){
   p.visible=p.visible&&(p.name==='Studs_0'||p.name==='Nuts_0');
   if(!p.visible)return;
   const nut=id==='Nuts',apart=view==='PrintBolt';
   // Place the selected bolt horizontally. Positive turns move the nut
   // towards the smaller thread, along local -Z on the fitted assembly.
   const turns=Number(el('#turns').value);
   p.rotateY(apart && nut ? -.69 : -Math.PI/2);
   if(nut&&!apart)p.rotateZ(-turns*2*Math.PI);
   p.position.set(.0375,-.020,apart && nut ? -.0373 : -.0273).applyQuaternion(p.quaternion);
   if(apart)p.position.x+=nut ? .035 : -.012;
   else if(nut)p.position.x+=.0015*turns;
 }
}

let tab = Object.hasOwn(rakTabs,start)?1:Object.hasOwn(kitTabs,start)?2:0
let view = tab ? start : ''
const details = ['Inside','Battery','Board','Mount','A3 pod','Sensors','Antenna','Case','Lid','Locking bar']
const directions = {
    RAKSolar:[.001,-.01,1],RAKBelow:[.4,-.2,-1],RAKLift:[-.7,-1,.27],
    PrintExploded:[.85,-1,.63],PrintJam:[-1,-.3,.4],PrintSeat:[0,-1,0],
    PrintPlate:[-.6,-1,.42],PrintThread:[.12,-1,.2],
    0:[.52,-1,.29],6:[.22,-.32,1],7:[.35,-.4,1],8:[.2,-.28,1],9:[1,-.25,.24],
    10:[1,-.4,-.22],11:[1,-.08,.04],12:[.7,1,.25],13:[.63,-1,1.2],14:[.4,-1,.83]
}
const notes = {
    RAK:'RAK Unify on the steel bridge plate with the clamps and locking bar fitted.',
    RAKSolar:'The four corner guards stop below the solar lid.',
    RAKBelow:'Eight M3 × 16 screws fasten the holder from below.',
    RAKCage:'The holder prints flat and fits the common bridge plate.',
    RAKParts:'The radar lifts with the box. The screws come out from below.',
    RAKLift:'Remove the keeper and release the clamps before lifting the holder.',
    PrintBracket:'Printed fit check only. Use the steel mount for field installations.',
    PrintExploded:'The inner nuts lock against the backplate. The outer nuts press the clamp strips into place.',
    PrintBolt:'Matched print threads with a 1.5 mm pitch.',
    PrintThread:'Each turn moves the nut 1.5 mm along the bolt.',
    PrintPlate:'The small end advances 1.25 mm per turn to the shoulder.',
    PrintJam:'Hold the bolt still while tightening the lock nut against the plate.',
    PrintSeat:'The printed bolt has a 1.25 mm pitch in the plate and 1.5 mm outside.',
    PrintPod:'Four M3 × 16 screws secure the A3 pod to the test plate.',
    6:'The lid and solar assembly are removed to show the electronics.',
    8:'Component shapes and wiring are for fit review.',
    9:'Steel plate, four studs, pressure strips, clamp nuts and locking pin.',
    10:'The board and connector withdraw through the bottom of the one-piece sleeve.',
    11:'ADXL355 and LIS2DW12 on the same slide-in PCB.',
    12:'The brace clips to the solar upright and holds the antenna vertical.',
    13:'Empty 73 mm housing with integral posts and bridge slides.',
    14:'The shared lid, seal and eight removable clips.'
}

function choices(selector,items){
    for(const [key,label] of Object.entries(items)){
        const button = document.createElement('button')
        button.textContent=label
        button.dataset.key=key
        el(selector).append(button)
    }
}

function drawingControls(){
    const dialog=el('#sheets'), paper=el('#paper')
    const buttons=[...dialog.querySelectorAll('nav button')]
    function sheet(index){
        buttons.forEach((button,i)=>{
            button.setAttribute('aria-pressed',i===index)
            paper.children[i].hidden=i!==index
        })
        paper.classList.remove('zoom')
        paper.scrollTo(0,0)
    }
    buttons.forEach((b,i)=>b.onclick=()=>sheet(i))
    paper.onclick=e=>{
        if(e.target===paper)return
        const x=e.offsetX/e.target.clientWidth, y=e.offsetY/e.target.clientHeight
        if(paper.classList.toggle('zoom')){
            paper.scrollTo(x*e.target.clientWidth-paper.clientWidth/2,y*e.target.clientHeight-paper.clientHeight/2)
        }
    }
    el('#drawing').onclick=()=>dialog.showModal()
    el('#closeDrawing').onclick=()=>dialog.close()
    sheet(/^drawingfit$/i.test(start) ? buttons.length-1 : 0)
    if(/^drawing(fit)?$/i.test(start))dialog.showModal()
}

function controls(){
    el('#recipe').before(el('#details').content.cloneNode(true))
    el('#full').before(el('#board'))
    el('#view').insertAdjacentHTML('beforeend','<h2>Inspect</h2>')
    choices('#view',details) // mountTree binds these after loading the shared scene.
    choices('#rak',rakTabs)
    choices('#kit',kitTabs)
    el('#board').setAttribute('aria-label','Board')
    el('#withdraw').value=start==='SlidePod'?0:96
}

function select(key){
    view=key
    const turns=el('#turns')
    turns.max=view==='PrintJam'?4:view==='PrintPlate'?6.25:18
    turns.value=view==='PrintJam'?4:view==='PrintPlate'?2:8
}

function poseOther(group,withPod){
    const allow = {
        PrintPlate:['Plate','Ends','Studs'], PrintJam:['Plate','Studs','Jam','Nuts','Strips'],
        PrintPod:['TestBack','TestBolts'], RAKCage:['Body']
    }[view]
    for(const p of group.children){
        const id=p.name.split('_')[0]
        p.visible=(!allow||allow.includes(id)) && (withPod || !id.startsWith('Test'))
        if(tab===2){
            placePrintPart(p,id)
            continue
        }
        p.position.set(0,0,0)
        if(view==='RAKParts'||view==='RAKLift'){
            if(['Pin','Lock'].includes(id)) p.visible=false
            if(view==='RAKParts'){
                if(['Box','Radar','M8','LoRa'].includes(id))p.position.y=.098
                if(id==='Bolts')p.position.y=-.058
                if(id==='Bracket')p.position.x=-.076
            }else if(id!=='Bracket')p.position.set(-.0008,.09,0)
            else if(/^Bracket_(Nut|Strip)/.test(p.name))p.position.x=-.0015
        }
    }
}

function poseMain(assembly,extras,options,trial){
    const mode=options.view, b16=Boolean(options.board), suffix=b16?'16':'14'
    const active=new Set()
    if(!trial){
        if([0,1,9,15].includes(mode)) active.add('Mount')
        if(b16 && [0,1,9,10,11].includes(mode)) active.add('Pod')
        if(b16 && mode===0) active.add('Link')
        if([0,1,4,6,8].includes(mode)) active.add('Board'+suffix)
        if([0,1,4,6,7].includes(mode)) active.add('Battery'+suffix)
        if(b16 && [0,4,6].includes(mode)) active.add('Wiring16')
    }
    const travel=Number(el('#withdraw').value)
    el('#mm').textContent=travel+' mm'
    for(const p of extras.children){
        const id=p.name.split('_')[0]
        p.visible=active.has(id)
        p.position.set(0,0,0)
        if(!p.visible)continue
        if(mode===1 && ['Mount','Pod'].includes(id)) p.position.x=-.105
        if(mode===10 && !/^Pod_(Pod_Sleeve|Lugs_)/.test(p.name))p.position.y=-travel/1000
        if(mode===11)p.visible=/^Pod_(Sensor_|ADXL|LIS|PodPort_)/.test(p.name)
    }
    if(!trial)for(const p of assembly.children){
        const k=p.name
        if(mode===1 && /^(Clip|Lid|Seal)/.test(k))p.position.z=25
        if(mode===6)p.visible &&= /^(B1|Tree|Radar|Gland)/.test(k)
        else if(mode===12)p.visible &&= k==='Brace' || /^B1[46]Port[01]$/.test(k) ||
            (b16 && /^B16Port[23]$/.test(k)) || /H0$/.test(k)
        else if(mode===13||mode===15)p.visible &&= k.endsWith('Case')
        else if(mode===14)p.visible &&= /^(Lid|Seal|Clip)/.test(k)
        else if(mode>=7)p.visible=false
    }
}

// Fit the visible parts in camera coordinates. Ignore all hidden variants.
function frame(scene,camera,orbit){
    const direction=camera.position.clone().sub(orbit.target).normalize()
    const axes=new T.Matrix4().lookAt(direction,new T.Vector3(),camera.up)
    const inv=axes.clone().transpose(), bounds=new T.Box3(), parts=[]
    scene.updateMatrixWorld()
    scene.traverseVisible(p=>{
        if(!p.isMesh)return
        if(!p.geometry.boundingBox)p.geometry.computeBoundingBox()
        const b=p.geometry.boundingBox.clone().applyMatrix4(inv.clone().multiply(p.matrixWorld))
        bounds.union(b)
        parts.push(b)
    })
    if(!parts.length)return
    const centre=bounds.getCenter(new T.Vector3())
    const hy=Math.tan(camera.fov*Math.PI/360),hx=hy*camera.aspect
    let distance=0
    for(const box of parts){
        const lo=box.min.sub(centre),hi=box.max.sub(centre)
        distance=Math.max(distance,hi.z+1.13*Math.max(-lo.x/hx,hi.x/hx,-lo.y/hy,hi.y/hy))
    }
    orbit.minDistance=12
    orbit.target.copy(centre.applyMatrix4(axes))
    camera.position.copy(orbit.target).addScaledVector(direction,distance)
}

// Add softbox highlights to broad, planar faces. The reflection moves
// with the camera. Brush grain stays aligned with the part as it turns.
function brushedSteel(shader){
    const pos='varying vec3 steelPosition;\n'
    shader.vertexShader=pos+shader.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\nsteelPosition=position*1000.;')
    shader.fragmentShader=pos+shader.fragmentShader.replace('#include <opaque_fragment>',`
        vec3 reflection=reflect(-normalize(vViewPosition),normal);
        float across=dot(reflection.xy,vec2(.87,.49));
        float softbox=1.-smoothstep(.01,.24,abs(across+.065));
        float shade=1.-smoothstep(.015,.22,abs(across-.18));
        vec2 uv=floor(vec2(dot(steelPosition,vec3(.14,.09,.13)),
                           dot(steelPosition,vec3(.02,4.,3.7))));
        float grain=fract(sin(dot(uv,vec2(17.13,93.87)))*2131.131)-.5;
        outgoingLight*=.84+.72*softbox-.45*shade+.09*grain;
        outgoingLight+=vec3(.035,.04,.045)*softbox;
        #include <opaque_fragment>`)
}

function finishAssembly(scene,renderer,groups){
    // Reflections give the flats, bevels and threads distinct highlights.
    const room=new RoomEnvironment()
    const pmrem=new T.PMREMGenerator(renderer)
    const reflections=pmrem.fromScene(room,.025,.1,100).texture
    room.dispose()
    pmrem.dispose()
    for(const light of scene.children)if(light.isLight)light.intensity*=.74
    const key=scene.children.find(p=>p.isDirectionalLight)
    key.position.set(390,-240,650)
    key.castShadow=true
    key.shadow.mapSize.set(2048,2048)
    Object.assign(key.shadow.camera,{left:-300,right:300,bottom:-300,top:300,near:20,far:1600})
    key.shadow.camera.updateProjectionMatrix()
    key.shadow.normalBias=.25
    key.shadow.bias=-.00006
    renderer.shadowMap.enabled=true
    renderer.shadowMap.type=T.PCFSoftShadowMap
    renderer.shadowMap.autoUpdate=false
    for(const group of groups)for(const part of group.children){
        part.castShadow=part.receiveShadow=true
        const material=part.material.clone()
        if(!applyFinish(part.name,material))continue
        if(material.metalness>.5){
            material.onBeforeCompile=brushedSteel
            material.envMap=reflections
            material.envMapIntensity=.85
        }
        part.material=material
        shadePodRecesses(part)
    }
}

function inspect(models,{scene,renderer,assembly,camera,orbit,options,update,reset,render}){
    // Both steel assemblies use the same keeper and cross-hole coordinates.
    const pin=models.extras.getObjectByName('Mount_Lock_SplitPin').clone()
    pin.name='Lock_SplitPin'
    models.rak.add(pin)
    finishAssembly(scene,renderer,[assembly,...Object.values(models)])
    const showColours=colourSelector(assembly.children,render)
    camera.near=.3
    camera.updateProjectionMatrix()
    for(const group of Object.values(models))scene.add(group)
    const all = s=>[...document.querySelectorAll(s)]
    const mainViews=all('#view button')
    const retainers=all('#retainer button')
    const detail=()=>tab===1 ? view==='RAKKeeper' : !tab && options.view===15
    retainers.forEach((b,i)=>b.onclick=()=>{
        splitPin=Boolean(i)
        update()
        if(detail())reset()
    })
    all('#cases button').forEach((b,i)=>b.onclick=()=>{
        if(tab===i)return
        if(!el('#test').hidden)el('#toggle').click()
        tab=i
        select(['','RAK','PrintBracket'][tab])
        if(tab===0)options.view=0
        el('aside').scrollTop=0
        update()
        reset()
    })
    all('#style button').forEach((b,i)=>b.onclick=()=>{
        fullPlate=!i
        update()
        reset()
    })
    for(const b of all('#kit button,#rak button'))b.onclick=()=>{
        select(b.dataset.key)
        update()
        reset()
    }
    el('#turns').oninput=update
    el('#withdraw').oninput=()=>{update();frame(scene,camera,orbit);orbit.update()}
    select(view)
    const custom=trial=>tab!==0 || (!trial && options.view!==5)
    return {
        other:()=>tab!==0,
        prepare(){
            if(!options.board){
                if([10,11].includes(options.view))options.view=9
                if(view==='PrintPod')select('PrintBracket')
            }
        },
        update(trial){
            renderer.shadowMap.needsUpdate=true
            const b16=Boolean(options.board),mode=options.view
            const key=tab===1?'rak':tab===2?(view==='PrintSeat'?'bracket-seat':
                       fullPlate?'bracket-full':'bracket-fit'):'extras'
            for(const [id,group] of Object.entries(models)) group.visible=id===key
            assembly.visible=!tab
            if(tab)poseOther(models[key],b16)
            else poseMain(assembly,models.extras,options,trial)
            if(tab)el('#accents').hidden=true
            else showColours()
            const steel=tab!==2 && models[key].children.some(p=>p.visible && p.name.endsWith('Pin_Retainer'))
            el('#retainer').hidden=!steel
            if(steel){
                for(const p of models[key].children){
                    if(/^(Mount_)?Lock_/.test(p.name))p.visible=p.name.endsWith('SplitPin')===splitPin
                }
                retainers.forEach((b,i)=>b.setAttribute('aria-pressed',Boolean(i)===splitPin))
            }
            el('#tag').textContent=trial?'H2S · Cradle joint':['H2S · 73 mm case','RAK Unify','Bench test'][tab]
            el('h1').textContent=['MarikoNode','RAK Holder','Printed Bracket'][tab]
            all('#cases button').forEach((b,i)=>b.setAttribute('aria-pressed',i===tab))
            all('#style button').forEach((b,i)=>b.setAttribute('aria-pressed',Boolean(i)!==fullPlate))
            all('#rak button,#kit button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.key===view))
            el('#full').hidden=!!tab||trial
            el('#other').hidden=!tab
            el('#printed').hidden=tab!==2
            el('#holder').hidden=tab!==1
            el('#board').hidden=tab===1||trial
            el('#toggle').hidden=!!tab||(!trial&&mode>=6)
            el('#recipe').hidden=!!tab||trial||mode>=6
            el('#slope').hidden=mode===5 || (mode>=6&&mode!==12)
            el('#panel').hidden=mode>=6
            el('#panel').previousElementSibling.hidden=mode>=6
            if(!tab && !trial && mode===0)el('#info').textContent=b16 ?
                'Select Mount to see the steel bracket and A3 pod behind the case. No wind rating.' :
                'Select Mount to see the steel plate, clamps and keeper. No wind rating.'
            el('#podTravel').hidden=!!tab||trial||mode!==10
            el('#warning').hidden=!b16||trial||!(tab===0?[0,1,9,10,11].includes(mode):
                ['PrintBracket','PrintExploded','PrintPod'].includes(view))
            for(const i of [10,11])mainViews[i].hidden=!b16
            el('[data-key="PrintPod"]').hidden=!b16
            el('#travelNut').hidden=!['PrintJam','PrintPlate','PrintThread'].includes(view)
            el('#count').textContent=el('#turns').value
            if(tab||mode>=6)el('#info').textContent=notes[view||mode]||
                (b16?'Three-cell B16 holder.':'Two-cell B14 holder with USB receptacle pocket.')
            if(detail()||(!tab && mode===9))el('#info').textContent=splitPin ?
                '3.2 × 16 mm split pin through the Ø3.5 hole. Spread the legs below the bar. Replace after removal. Retention only.' :
                'One Ø3 mm padlock leg passes through the Ø3.5 cross-hole in the locking bar. Check the shackle opens clear of the case.'
        },
        orient(trial){
            if(custom(trial))camera.position.set(...(directions[view||options.view]||
                (tab===2?[.3,-1,.25]:[.62,-1,.4])))
        },
        fit(trial){
            if(!custom(trial))return false
            if(detail()){
                // The bar runs along Y. Look along its free end towards the case eye.
                orbit.minDistance=12
                orbit.target.set(-82,-74,splitPin?6:-6)
                camera.position.set(splitPin ? .55 : .73,-1,.12).normalize()
                    .multiplyScalar((splitPin?64:149)/Math.min(1,camera.aspect)).add(orbit.target)
            }else frame(scene,camera,orbit)
            return true
        }
    }
}

async function init(){
    drawingControls()
    controls()
    const loader=new GLTFLoader()
    const models={}
    for(const [name,data] of Object.entries(inspectionModels)){
        const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0))
        const {scene:group}=await loader.parseAsync(bytes.buffer,'')
        group.scale.setScalar(1000)
        group.rotation.x=Math.PI/2
        for(const p of group.children){
            const m=p.material
            if(m.userData.corrected)continue
            m.color.convertSRGBToLinear()
            m.flatShading=true
            m.userData.corrected=true
        }
        models[name]=group
    }
    mountTree(document,treePoses,treeData,board,initial,api=>inspect(models,api))
}
init().catch(e=>{
    console.error(e)
    el('#msg').textContent='Enable WebGL 2 and reload to see the assembly.'
})
