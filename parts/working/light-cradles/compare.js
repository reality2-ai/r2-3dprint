import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'

const $ = s => document.querySelector(s)
const main = $('main')
const opts=new URLSearchParams(location.search)
const opt={panel:opts.has('df')?1:0,model:0,pose:opts.has('side')?3:0}
const viewId = ()=>[opt.panel,opt.model,opt.pose].join('-')
const capture = location.hash==='#capture'
function interactive(canvas,gl){
    const scene = new T.Scene()
    const renderer = new T.WebGLRenderer({canvas, context:gl, antialias:true,alpha:true})
    main.appendChild(renderer.domElement)
    const camera = new T.PerspectiveCamera(29,1,1,3000)
    camera.up.set(0,0,1)
    const orbit = new OrbitControls(camera,renderer.domElement)
    orbit.minDistance=80
    orbit.maxDistance=1250
    const render = ()=>renderer.render(scene,camera)
    orbit.addEventListener('change',render)
    const sky = new T.HemisphereLight(0xfffcf8,0xd3e6ea,1.8)
    sky.position.set(0,0,1)
    scene.add(sky)
    for(const [x,y,z,i] of [[1,-2,4,2.3],[-3,2,1,1.4],[0,1,-3,1.6]]){
        const sun=new T.DirectionalLight(0xffffff,i)
        sun.position.set(x,y,z)
        scene.add(sun)
    }
    function resize(){
        const {clientWidth:w,clientHeight:h}=main
        renderer.setPixelRatio(Math.min(devicePixelRatio,2))
        renderer.setSize(w,h)
        camera.aspect=w/h
        camera.fov=2*Math.atan(.26/Math.min(camera.aspect,1))*180/Math.PI
        camera.updateProjectionMatrix()
        render()
    }
    new ResizeObserver(resize).observe(main)
    let assembly
    new GLTFLoader().parse(Uint8Array.from(atob(encoded),x=>x.charCodeAt(0)).buffer,'',({scene:loaded})=>{
            for(const part of loaded.children){
                const name=part.name
                const colour=name.includes('Panel')?(name.includes('Eye')?0xcc9343:0x263849):
                    /^(Pin|Stop)/.test(name)?0xd95c28:0x307c74
                part.material=new T.MeshStandardMaterial({color:colour,roughness:.64,flatShading:true})
            }
            scene.add(loaded)
            assembly=loaded
            update(assembly)
            if(capture) captureViews()
        })
    function reset(){
        const mid=opt.panel?44:15.25
        orbit.target.set(mid,0,6)
        camera.position.set(opt.pose===3?0:.62,-1.34,opt.pose===3?0:opt.pose===2?-1.08:.89).normalize()
            .multiplyScalar(opt.panel?730:620).add(orbit.target)
        orbit.update()
        render()
    }

    function captureViews(){
        const images={}
        for(opt.panel of [0,1]) for(opt.model of [0,1,2,3]) for(opt.pose of [0,1,2,3]){
            update(assembly)
            reset()
            images[viewId()]=canvas.toDataURL('image/webp',.94)
        }
        document.body.textContent=JSON.stringify(images)
    }
    resize()
    reset()
    return {group:()=>assembly,reset,render}
}
function pictures(){
    const img = document.createElement('img')
    img.alt='CAD preview of selected solar cradle'
    img.style='width:100%;height:100%;object-fit:contain'
    main.replaceChildren(img)
    $('#reset').hidden=true
    $('footer').textContent='Image mode · Select a view'
    return {group:()=>null,reset:()=>{},render:()=>{img.src=stills[viewId()]}}
}
const canvas=document.createElement('canvas')
const gl = location.hash==='#images' ? null : canvas.getContext('webgl2',{alpha:true,antialias:true})
const viewer=gl ? interactive(canvas,gl) : pictures()
function update(group){
    const tag=opt.panel?'FIT0600':'P105'
    const offset=[drop[opt.panel],12,0,0][opt.model]
    for(const part of group?.children||[]){
        const k=part.name
        const sheet=k.startsWith(tag+'Panel')
        const fitted=opt.pose===1||opt.pose===3
        part.visible=k===tag+['Slim','Low12','Earlier','Stock'][opt.model]||
          (fitted && (sheet||k.startsWith('Pin')||k===['StopLow','Stop12','Stop','Stop'][opt.model]))
        part.position.z=sheet ? -offset : 0
    }
    for(const key in opt){
        $('#'+key).querySelectorAll('button').forEach((el,i)=>el.setAttribute('aria-pressed',i===opt[key]))
    }
    $('#plate').textContent=opt.model?'Earlier design · comparison only':'H2S · Cradle plate '+plates[tag]
    $('#estimate').textContent=opt.model?'Historical estimate includes the pins and stop.':
        '8 mm outer brim. Print the two long pins and short stop on clips plate '+plates.clips+'.'
    $('#total').textContent=[
        ['3 h 12 min · 60.4 g','3 h 40 min · 70.7 g','4 h 18 min · 84.9 g','5 h 46 min · 128.2 g'],
        ['3 h 45 min · 71.2 g','4 h 09 min · 80.1 g','4 h 49 min · 94.8 g','6 h 24 min · 142.2 g']
    ][opt.panel][opt.model]
    const height=(opt.panel?50.4:51.4)-offset
    $('#delta').textContent=height.toFixed(1)+' mm tall'+(!offset?'':' · '+offset+' mm lower')
    $('#fit').textContent=opt.model===3?'The original cradle has full-length channels on both sides.':
        (opt.panel?'Four supports per side. ':'Three supports per side. ')+
        (!offset?'Original height and rear stop.':'Keep the same uprights and pins. Use the matching rear stop.')
    viewer.render()
}
for(const key in opt) $('#'+key).querySelectorAll('button').forEach((button,i)=>{
    button.onclick=()=>{
        const changeView=key==='panel'||(key==='pose'&&(i>=2||opt.pose>=2))
        opt[key]=i
        update(viewer.group())
        if(changeView) viewer.reset()
    }
})
$('#reset').onclick=viewer.reset
if(!gl) update(null)
else canvas.addEventListener('webglcontextlost',()=>location.replace(location.pathname+'?fallback#images'))
