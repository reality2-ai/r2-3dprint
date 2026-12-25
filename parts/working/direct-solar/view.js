import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'

const $ = s => document.querySelector(s)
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
const render = () => renderer.render(scene,camera)
orbit.addEventListener('change',render)
const sky = new T.HemisphereLight(0xfafcff,0xe2e6eb,1.75)
sky.position.set(0,0,1)
scene.add(sky)
for(const [x,y,z,power] of [[3,1,5,2.05],[-2,1,2,1.1],[1,-2,.4,.65]]){
    const sun = new T.DirectionalLight(0xffffff,power)
    sun.position.set(x,y,z)
    scene.add(sun)
}
const options = {angle:1,direction:1,panel:0,view:0,stage:0}
let trial=false
function reset(){
    if(trial) camera.position.set(.64,1,.37)
    else camera.position.set(1,1.03,.24)
    orbit.target.set(0,0,0)
    fitCamera()
}
function fitCamera(){
    const exploded = options.view===1
    const dir=camera.position.clone().sub(orbit.target).normalize()
    const tall=options.angle===2
    const length=exploded?(tall?1190:1040):(tall?880:765)
    const extra=options.panel===1&&options.view!==2?80:0
    orbit.target.set(extra?33:10,0,(exploded?150:101)+(tall?32:0))
    if(trial) orbit.target.set(options.stage===2?0:-42,-5,options.stage===0?15:0)
    const distance=trial?(options.stage===2?197:356):length+extra
    camera.position.copy(orbit.target).add(dir.multiplyScalar(distance))
    orbit.update()
    render()
}
function resize(){
    const w=main.clientWidth,h=main.clientHeight
    renderer.setSize(w,h)
    camera.aspect=w/h
    camera.fov=2*Math.atan(.258/Math.min(camera.aspect,1))*180/Math.PI
    camera.updateProjectionMatrix()
    render()
}
window.addEventListener('resize',resize)
$('#reset').onclick=reset
resize()
reset()
new GLTFLoader().parse(Uint8Array.from(atob(window.data),x=>x.charCodeAt(0)).buffer,'',({scene:assembly})=>{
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
        const d=[-90,0,90][options.direction],a=[15,25,45][options.angle]
        const tag='A'+a+'D'+(d+90)
        const frame=new T.Matrix4().fromArray(window.poses[tag])
        const explode=options.view===1,holders=options.view===2,df=options.panel===1
        for(const obj of nodes){
            const k=obj.name
            obj.visible=true
            obj.position.set(0,0,0)
            obj.quaternion.identity()
            if(trial || k.startsWith('Test')){
                obj.visible=trial && k.startsWith('Test')
                if(k==='TestLugs' && options.stage===0) obj.position.z=35
                if(k==='TestPin' && options.stage!==2) obj.position.x=-91
            }else if(/^A\d/.test(k)){
                obj.visible=k.startsWith(tag)
                if(k.endsWith('Lead')) obj.visible &&= !holders && !explode && !df
                else if(explode) obj.position.y=k.endsWith('0')?55:-55
            }else if(/^(Frame|Rail|DF|FIT|Pin|PV)/.test(k)){
                const rail=/^(Rail|DF)/.test(k)
                obj.visible=!holders && (k==='Frame'||k.startsWith('Pin')||df===/^(DF|FIT)/.test(k))
                if(explode){
                    obj.position.z=rail?43:/^(PV|FIT)/.test(k)?75:0
                    if(rail) obj.position.y=k.endsWith('0')?55:-55
                    if(k.startsWith('Pin')) obj.position.x=-90
                }
                obj.applyMatrix4(frame)
                if(explode) obj.position.z+=60
            }else if(explode && ['Brace','Port1','Port3'].includes(k)) obj.visible=false
        }
        $('#info').hidden=trial
        $('#info').textContent=(d?'Swap the tall and short holders to reverse the slope. ':'Use a matched pair for the outward slope. ')+(df?'The DFRobot sheet is a size reference.':'Two red pins secure the base.')
        for(const [key,v] of Object.entries(options))
            document.querySelectorAll('#'+key+' button').forEach((b,i)=>b.setAttribute('aria-pressed',i===v))
        render()
    }
    for(const key of Object.keys(options))
        document.querySelectorAll('#'+key+' button').forEach((b,i)=>b.onclick=()=>{
            options[key]=i
            update()
            fitCamera()
        })
    $('#toggle').onclick=()=>{
        trial=!trial
        $('#full').hidden=trial
        $('#test').hidden=!trial
        $('#toggle').textContent=trial?'Full mount':'Plate 1 joint'
        $('#tag').textContent=trial?'H2S / Plate 1':'B16 / Flat-print trial'
        options.stage=0
        update()
        reset()
    }
    update()
    document.body.dataset.ready='true'
})

