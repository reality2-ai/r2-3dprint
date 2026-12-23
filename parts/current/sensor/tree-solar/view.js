import {bowPanel} from './flex.js'
import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'

export function mountTree(root,poses,data,board='B16',view=0,extend=null){
const $ = s => root.querySelector(s)
const renderer = new T.WebGLRenderer({antialias:true,alpha:true})
renderer.setPixelRatio(Math.min(2,devicePixelRatio))
const main = $('main')
main.appendChild(renderer.domElement)
const scene = new T.Scene()
const camera = new T.PerspectiveCamera(29,1,20,3000)
camera.up.set(0,0,1)
const orbit = new OrbitControls(camera,renderer.domElement)
orbit.minDistance = 140
orbit.maxDistance = 2000
// A parallel projection keeps the back edge from obscuring the tiny
// clearance at the front of the groove. Orbit and zoom still work.
const sectionCamera = new T.OrthographicCamera(-1,1,1,-1,.1,3000)
let inspection
function render(){
    if(trial ? options.stage!==3 : options.view!==5 || inspection?.other()) return renderer.render(scene,camera)
    const halfHeight = camera.position.distanceTo(orbit.target)*Math.tan(camera.fov*Math.PI/360)
    sectionCamera.top=halfHeight
    sectionCamera.bottom=-halfHeight
    sectionCamera.right=halfHeight*camera.aspect
    sectionCamera.left=-sectionCamera.right
    sectionCamera.position.copy(camera.position)
    sectionCamera.quaternion.copy(camera.quaternion)
    sectionCamera.updateProjectionMatrix()
    renderer.render(scene,sectionCamera)
}
orbit.addEventListener('change',render)
const sky = new T.HemisphereLight(0xfafcff,0xe2e6eb,1.75)
sky.position.set(0,0,1)
scene.add(sky)
for(const [x,y,z,power] of [[3,1,5,2.05],[-2,1,2,1.1],[1,-2,.4,.65]]){
    const sun = new T.DirectionalLight(0xffffff,power)
    sun.position.set(x,y,z)
    scene.add(sun)
}
const options = {board:board==='B16'?1:0,angle:1,direction:1,panel:0,view,stage:0,lip:1}
let trial=false
function reset(){
    if(trial && options.stage===3) camera.position.set(0,1,0)
    else if(trial) camera.position.set(.64,1,.37)
    else if(options.view===5) camera.position.set(1,0,0)
    else camera.position.set(.70,-1.28,.34)
    orbit.target.set(0,0,0)
    inspection?.orient(trial)
    fitCamera()
}
function fitCamera(){
    if(inspection?.fit(trial)){
        orbit.update()
        render()
        return
    }
    const rail=!trial && options.view===5
    const roof=trial && options.stage===3
    orbit.minDistance=rail||roof?18:140
    const exploded = options.view===1
    const dir=camera.position.clone().sub(orbit.target).normalize()
    const rear=options.direction===1
    const steepLow=rear && options.angle===2
    const length=exploded?1040:steepLow?815:765
    const extra=options.panel===1&&options.view!==2?80:0
    orbit.target.set(extra?33:10,0,(exploded?150:101)+(steepLow?13:0))
    if(options.view===4) orbit.target.set(rear?-102:0,0,85)
    if(options.view===3) orbit.target.set(-95,0,options.direction===1 && options.angle===2 ? 215 : 146)
    if(trial) orbit.target.set(options.stage===2?0:-42,-5,options.stage===0?15:0)
    if(roof) orbit.target.set(0,0,4)
    if(rail) orbit.target.set(0,67,24)
    const distance=rail?59:roof?85:trial?(options.stage===2?197:356):options.view===3?1420:options.view===4?(rear?1140:1420):length+extra
    camera.position.copy(orbit.target).add(dir.multiplyScalar(distance))
    orbit.update()
    render()
}
function resize(){
    const w=main.clientWidth,h=main.clientHeight
    if(!w||!h)return
    renderer.setSize(w,h)
    camera.aspect=w/h
    camera.fov=2*Math.atan(.258/Math.min(camera.aspect,1))*180/Math.PI
    camera.updateProjectionMatrix()
    render()
}
new ResizeObserver(resize).observe(main)
$('#reset').onclick=reset
resize()
reset()
new GLTFLoader().parse(Uint8Array.from(atob(data),x=>x.charCodeAt(0)).buffer,'',({scene:assembly})=>{
    scene.add(assembly)
    const nodes=assembly.children
    for(const n of nodes){
        n.material.flatShading=true
        if(!n.material.userData.corrected){
            n.material.color.convertSRGBToLinear()
            n.material.userData.corrected=true
        }
        n.material.needsUpdate=true
    }
    function update(){
        inspection?.prepare(trial)
        const d=[-90,0,90][options.direction],a=[15,25,45][options.angle]
        const rear=d===0
        const tag='A'+a+'D'+(d+90)
        const plate=poses.plates[tag]
        const frame=new T.Matrix4().fromArray(poses[tag])
        const load=options.view===3,explode=options.view===1,holders=options.view===2,df=options.panel===1
        const rail=!trial && options.view===5
        const previous=options.lip===0, overlay=options.lip===2
        const stop=df ? .63 : 1.01
        const liftPanel=Number($('#lift').value)*stop/100
        $('#channel').hidden=!rail
        $('#slope').hidden=rail
        $('#gap').textContent=liftPanel.toFixed(2)+' mm'
        const service=options.view===4
        const slider=$('#slide')
        if(slider.dataset.rear!==String(rear)){
            slider.dataset.rear=String(rear)
            slider.min=rear?0:-110
            slider.value=60
        }
        const back=rear || Number(slider.value)<0
        const progress=Math.abs(Number(slider.value))
        const lift=Math.min(1,progress/10)*poses.lift
        const travel=Math.max(0,progress-10)*poses.travel/100
        $('#loading').hidden=trial || !load
        $('#service').hidden=trial || !service
        $('#position').textContent=travel ? travel+(back?' mm back':' mm forward') : lift.toFixed(1)+' mm up'
        for(const obj of nodes){
            const k=obj.name
            obj.visible=true
            obj.position.set(0,0,0)
            obj.quaternion.identity()
            if(rail || k.startsWith('Rail')){
                obj.visible=rail && k.startsWith(df?'RailDF':'RailPV')
                if(k.endsWith('Channel')) obj.visible &&= !previous
                else if(k.endsWith('Previous')) obj.visible &&= previous
                else if(k.endsWith('Added')) obj.visible &&= overlay
                else if(obj.visible) obj.position.z=liftPanel
            }else if(trial || k.startsWith('Test')){
                obj.visible=trial && k.startsWith('Test') && (k.startsWith('TestCut')===(options.stage===3))
                if(k==='TestLugs' && options.stage===0) obj.position.z=35
                if(k==='TestPin' && options.stage!==2) obj.position.x=-91
            }else if(/^A\d/.test(k)){
                obj.visible=k.startsWith(tag)
                if(k.endsWith('Lead')) obj.visible &&= !holders && !load && !explode && !df && (!service || back)
                else if(k.endsWith('Parked')) obj.visible &&= service && !df && !back
                else if(explode) obj.position.y=k.endsWith('0')?55:-55
            }else if(/^(Frame|DF|Pin|PV)/.test(k)){
                const sheet=k.startsWith('PV') || (k.startsWith('DF')&&k!=='DFFrame')
                obj.visible=!holders && (k.startsWith('Pin')||df===k.startsWith('DF'))
                if(explode){
                    if(sheet) obj.position.z=68
                    if(k.startsWith('Pin')) obj.position.x=-90
                }
                if(sheet){
                    // Bow before crossing the two stops. Settle only after full travel.
                    const travel=load ? Number($('#travel').value) : 100
                    bowPanel(obj.geometry,Math.min(1,travel/8,(100-travel)/8))
                    if(load) obj.position.x=-(df?300:245)*Math.max(0,Math.min(1,(92-travel)/84))
                }
                obj.applyMatrix4(frame)
                if(explode) obj.position.z+=60
            }else if(service && k==='Lid') obj.position.set(back?-travel:travel,0,lift)
            else if(service && k.startsWith('Clip')) obj.visible=false
            else if(/^B1[46]/.test(k)) {
                obj.visible=k.startsWith(options.board?'B16':'B14') && !(explode && /Port[13]$/.test(k))
            }else if(explode && k==='Brace') obj.visible=false
        }
        $('#jointHint').textContent=options.stage===3?
            'The cradle grows inwards at 45° above the rounded finger. Only 3.7 mm remains to bridge.':
            'To release, squeeze both tips together and pull the pin out by its wide head.'
        $('#board').hidden=rail
        $('#recipe').hidden=trial
        const cradlePlate=poses.plates[df?'FIT0600':'P105']
        const casePlate=poses.plates[options.board?'B16':'B14']
        $('#recipe').textContent=rail?'H2S · Plate '+cradlePlate+' · 8 mm outer brim':
            'H2S plates · '+[casePlate,poses.plates.white,poses.plates.clips,plate,cradlePlate].join(' + ')
        $('#info').hidden=trial
        $('#info').textContent=rail ?
            (overlay ? 'Orange shows the extra material supporting the hook. The groove is unchanged.' :
             previous ? 'The old outside slope left a thin joint below the groove.' :
             'Outside wall at the panel seat: '+(df?'5.45':'6.05')+' mm. The reinforcement continues below the groove.')+
            (df?' Gold shows the eyelet envelope.':' Blue shows the 3.6 mm panel.') :
            load ? 'Bow the centre gently upwards across the width. Slide past both raised stops, then let the panel settle flat. Reverse to remove.' :
            rear ?
            (service ? 'Unclip, lift 8 mm and slide back. Take the case off first if the wall blocks access.' :
             'The lid slides out the back. Remove the case from the bracket first if the bridge blocks access.') :
            service ?
            'Slide left for back or right for front. The lid lifts 8 mm first. Move the cable aside for front access.' :
            'Swap the two side holders to reverse the slope. '+(df?'The DFRobot sheet is a size reference.':'Two long pins secure the cradle. The panel drops behind the two fixed stops.')
        for(const [key,v] of Object.entries(options))
            root.querySelectorAll('#'+key+' button').forEach((b,i)=>b.setAttribute('aria-pressed',i===v))
        inspection?.update(trial)
        render()
    }
    inspection=extend?.({scene,renderer,assembly,camera,orbit,options,update,reset,render})
    for(const key of Object.keys(options))
        root.querySelectorAll('#'+key+' button').forEach((b,i)=>b.onclick=()=>{
            const wasRail=options.view===5
            options[key]=i
            update()
            if(key==="stage" || (inspection && key==="view") || wasRail!==(options.view===5)) reset()
            else fitCamera()
        })
    $('#travel').oninput=update
    $('#slide').oninput=update
    $('#lift').oninput=update
    $('#toggle').onclick=()=>{
        trial=!trial
        $('#full').hidden=trial
        $('#test').hidden=!trial
        $('#toggle').textContent=trial?'Full mount':'Joint detail'
        $('#tag').textContent=trial?'H2S · Cradle joint':'H2S · Clipped case'
        options.stage=0
        update()
        reset()
    }
    if(location.hash.toLowerCase()==='#joint'){
        $('#toggle').click()
        $('#stage button:last-child').click()
    }else {
        update()
        if(inspection) reset()
    }
    ;(root.host||document.body).dataset.ready='true'
})

}
