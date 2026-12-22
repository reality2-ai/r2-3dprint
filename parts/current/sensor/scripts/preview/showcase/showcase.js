import * as T from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { addScrewless,matches,finish,pose,solarSettings } from './parts.js';
import { setting } from './setting.js';
import { shading } from './shading.js';
import { field } from './surface.js';

const el=q=>document.querySelector(q);
const canvas=el('canvas'),state=el('#state');
const views={
  assembly:['MarikoNode 73','River & bridge sensing','The radar tracks river level. Two accelerometers measure bridge vibration from a pod on the steel mounting plate.'],
  solar:['Voltaic P105','Slide-out solar panel','Free the cable at J18 and the floor gland. Remove both side screws. The panel and both rails slide out together while the frame stays on the case.'],
  radar:['80 GHz radar','River level','The downward-facing lens measures the gap to the water from 0.15 to 40 m. When the river rises, that gap shrinks.'],
  vibration:['A3 direct RJ45','Bridge vibration','Both accelerometers slide in from below. The one-piece housing stays on the bridge. Sensor only. No Ethernet or PoE. Seal and fit under review.'],
  exploded:['Assembly detail','Inside the sensor','The enclosure and electronics are on the left. The solar mount is on the right. Wiring is hidden for clarity.'],
};
// Target, camera direction, minimum vertical and horizontal framing in millimetres.
const frames={
  assembly:[[0,72,30],[.96,.52,1.08],456,472],
  antenna:[[0,82,-80],[1.04,.34,-1],222,239],
  installation:[[0,65,21],[.64,.088,1],553,397],
  solar:[[15,87,27],[.59,.47,1.12],410,469],
  removed:[[70,85,30],[.56,.46,1.18],441,545],
  radar:[[0,32,22],[.64,-1.17,.56],434,514],
  vibration:[[-88,20,0],[1,.16,.36],167,288],
  sensors:[[-95,29,0],[1,.05,-.06],65,92],
  exploded:[[0,300,0],[.57,.32,1],906,1070],
};
const sceneHash=()=>location.hash.slice(1).split('?')[0].toLowerCase();
function initial(){
  const id=sceneHash().replace(/-(?:clipped|bolted|screwless|screwed)$/,'');
  // Older bridge links all open on the fitted B16.
  if(['','bridge','installation','span','dog','ute','plate'].includes(id))return 'installation';
  return id==='features'||id==='overview'?'radar':Object.hasOwn(views,id)?id:'assembly';
}
async function init(){
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(29,1,5,56000);
  const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false});
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate=false;
  const controls=new OrbitControls(camera,canvas);
  controls.enablePan=false;controls.zoomSpeed=.85;
  const load=async data=>(await new GLTFLoader().parseAsync(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer,'')).scene;
  const model=await load(assets.model);
  addScrewless(model,await load(assets.screwless));
  let mount='screwless';
  const parts=[];
  model.traverse(p=>{if(p.isMesh){finish(p);parts.push(p)}});
  const setSolar=solarSettings(parts,await load(assets.tilt));
  const tilt=el('.tilt');
  let direction='away',angle=25,height='low';
  const antennaSide=()=>new URLSearchParams(location.hash.split('?')[1]).get('side')==='antenna';
  function tiltSuffix(id){
    const params=new URLSearchParams();
    if(id==='bridge'&&antennaSide())params.set('side','antenna');
    if(direction!=='away'||angle!==25)params.set('tilt',direction+'-'+angle);
    if(height==='tall')params.set('height','tall');
    return params.size?'?'+params:'';
  }
  function setTilt(nextDirection,nextAngle,nextHeight){
    direction=nextDirection;
    angle=nextAngle;
    const outward=mount==='screwless'&&direction==='away';
    height=outward&&nextHeight==='tall'?'tall':'low';
    el('#heightChoice').hidden=!outward;
    setSolar(height==='tall'?'tall':direction,angle);
    for(const b of tilt.querySelectorAll('button')){
      b.setAttribute('aria-pressed',b.dataset.direction===direction||Number(b.dataset.angle)===angle||b.dataset.height===height);
    }
  }
  model.scale.setScalar(1000);
  scene.add(model);model.updateMatrixWorld(true);
  const env=setting(scene,renderer,model.getObjectByName('Bracket_Plate'));
  const narrow=matchMedia('(max-width:800px) and (min-height:631px), (max-aspect-ratio:5/6)');
  let view='assembly',detail=false,bridge=false,token=0,anim=0,drawFrame=0;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const paint=shading(renderer);
  const gl=renderer.getContext();
  const debug=gl.getExtension('WEBGL_debug_renderer_info');
  const software=debug&&/swiftshader|llvmpipe|software rasterizer/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL));
  let fence,interacting=false,moving=false;
  controls.addEventListener('start',()=>{interacting=true});
  controls.addEventListener('end',()=>{interacting=false;schedule()});
  let initialDistance=1;
  const render=()=>{
    drawFrame=0;
    el("main").classList.toggle("zoomed",controls.getDistance()<.91*initialDistance);
    if(fence){
      if((interacting||moving)&&gl.clientWaitSync(fence,0,0)===gl.TIMEOUT_EXPIRED){schedule();return}
      gl.deleteSync(fence);
    }
    if(interacting||moving)renderer.render(scene,camera);
    else paint(scene,camera,!bridge);
    canvas.dataset.mount=mount;
    canvas.dataset.drawn=view;
    canvas.dataset.tilt=direction+angle;
    canvas.dataset.height=height;
    canvas.dataset.detail=String(detail);
    canvas.dataset.ready=String(!moving&&!interacting);
    fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
    gl.flush();
  };
  function schedule(){if(!drawFrame)drawFrame=requestAnimationFrame(render)}
  controls.addEventListener('change',schedule);
  function frame(){
    const w=canvas.clientWidth,h=canvas.clientHeight;
    const portrait=narrow.matches, aspect=w/h;
    const focus=bridge&&antennaSide()?'antenna':detail?(view==='solar'?'removed':'sensors'):view;
    const [target,dir,high,wide]=focus==='removed'&&mount==='screwless'
      ?[[-41,117,20],[.56,.46,1.18],480,535]:frames[focus];
    const fillH=bridge?.98:portrait?(h<660?.41:.48):.83;
    const fillW=bridge?.9:portrait?.9:.61;
    const height=Math.max(high/fillH,wide/(aspect*fillW));
    if(!portrait)el('.copy').style.maxWidth=Math.min(340,.246*w)+'px';
    else el('.copy').style.maxWidth='';
    // Keep the same sightline through the railing on narrow screens.
    // Widen the lens instead of backing away from the installation.
    const radius=initialDistance=bridge?868:height/(2*Math.tan(T.MathUtils.degToRad(29/2)));
    camera.fov=bridge?T.MathUtils.radToDeg(2*Math.atan(height/(2*radius))):29;
    camera.clearViewOffset();
    camera.aspect=aspect;
    const cx=bridge?.5:portrait?.48:.61;
    const cy=bridge?(portrait?.55:.58):portrait?.382:.505;
    camera.setViewOffset(w,h,(.5-cx)*w,(.5-cy)*h,w,h);
    camera.updateProjectionMatrix();
    controls.target.fromArray(target);
    camera.position.fromArray(dir).setLength(radius).add(controls.target);
    controls.minDistance=radius*.34;controls.maxDistance=bridge?27000:radius*2.25;
    controls.minAzimuthAngle=bridge?.34:-Infinity;
    controls.maxAzimuthAngle=bridge?2.35:Infinity;
    controls.minPolarAngle=bridge?.64:0;
    controls.maxPolarAngle=bridge?1.86:Math.PI;
    controls.update();
    env.light(bridge,view==='exploded',controls.target);
    renderer.shadowMap.needsUpdate=true;
    schedule();
  }
  function fitCanvas(){
    renderer.setPixelRatio(Math.min(2,devicePixelRatio,2200/Math.max(canvas.clientWidth,canvas.clientHeight)));
    renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
  }
  const action=el('.action');
  function showText(){
    el('main').classList.toggle('bridge',bridge);
    el('#stamp').hidden=!bridge;
    el('.copy').hidden=bridge;
    for(const b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',b.dataset.view===view);
    for(const id of ['studio','bridge'])el('#'+id).setAttribute('aria-pressed',(id==='bridge')===bridge);
    for(const b of document.querySelectorAll('[data-case]'))b.setAttribute('aria-pressed',b.dataset.case===mount);
    tilt.hidden=!bridge && !['assembly','solar'].includes(view);
    if(bridge){el('main').append(tilt);return}
    action.before(tilt);
    const [eyebrow,title,original]=views[view];
    const desc=mount==='screwless'&&view==='assembly'
      ?'Eight clips hold the lid. Two uprights slide into the case from opposite directions. Two pins secure the one-piece solar cradle.'
      :mount==='screwless'&&view==='solar'
      ?'Take the case off the bridge. Free the lead at J18 and the gland, remove the short stop and slide the panel out towards the bridge end.'
      :original;
    el('#eyebrow').textContent=eyebrow;
    el('h1').textContent=title;
    el('p').textContent=view==='vibration'&&detail?'The ADXL355 and LIS2DW12 share a rigid board. The enclosure is hidden here to show both components.':desc;
    action.hidden=!['solar','vibration'].includes(view);
    action.textContent=view==='solar'?(detail?'Slide back in':'Slide panel out'):(detail?'Show pod':'See accelerometers');
  }
  function arrange(animate,keepCamera=false){
    cancelAnimationFrame(anim);moving=false;
    const movements=[];
    for(const part of parts){
      const end=matches(part,mount)?pose(part.name,view,detail,direction,angle,mount):null;
      part.visible=!!end;
      if(!end)continue;
      end.multiplyScalar(.001);
      if(animate&&!software&&!part.position.equals(end))movements.push([part,part.position.clone(),end]);
      else part.position.copy(end);
    }
    if(keepCamera){renderer.shadowMap.needsUpdate=true;schedule()}
    else frame();
    if(movements.length){
      const start=performance.now();
      function step(now){
        const t=T.MathUtils.clamp((now-start)/850,0,1);
        for(const [p,from,to] of movements)p.position.lerpVectors(from,to,t*t*(3-2*t));
        moving=t<1;renderer.shadowMap.needsUpdate=true;schedule();
        if(t<1)anim=requestAnimationFrame(step);
      }
      anim=requestAnimationFrame(step);
    }
  }
  async function select(id){
    const seq=++token;
    if(id==='installation'){
      state.hidden=false;state.textContent='Preparing the bridge…';
      await env.loadBridge();
      if(seq!==token)return;
    }
    const option=new URLSearchParams(location.hash.split('?')[1]).get('tilt');
    const setting=option?.match(/^(left|away|right)-(15|25|35|45)$/);
    // Retain the chosen direction on old links to the steep option.
    const steep=setting?.[2]==='35';
    const next=/-(?:bolted|screwed)$/i.test(sceneHash())?'screwed':'screwless';
    const swapping=document.body.dataset.view===id&&mount!==next;
    mount=next;
    setTilt(setting?.[1]||'away',steep?45:Number(setting?.[2]||25),new URLSearchParams(location.hash.split('?')[1]).get('height'));
    if(steep)history.replaceState(null,'','#'+sceneHash()+tiltSuffix(id==='installation'?'bridge':id));
    view=id;bridge=id==='installation';field.value=bridge?1:0;
    if(!swapping)detail=false;
    showText();arrange(!swapping&&!reduced.matches&&id==='exploded',swapping);
    state.hidden=true;
    document.body.dataset.view=view;
  }
  for(const b of tilt.querySelectorAll('button'))b.onclick=()=>{
    setTilt(b.dataset.direction||direction,Number(b.dataset.angle)||angle,b.dataset.height||height);
    const id=bridge?'bridge':view;
    history.replaceState(null,'','#'+id+(mount==='screwed'?'-bolted':'-clipped')+tiltSuffix(id));
    arrange(false,true);
  };
  action.onclick=()=>{detail=!detail;showText();arrange(!reduced.matches&&view==='solar')};
  function route(id,variant=mount){
    const hash='#'+id+(variant==='screwed'?'-bolted':'-clipped')+tiltSuffix(id);
    if(location.hash===hash)select(initial()).catch(fail);
    else location.hash=hash;
  }
  for(const b of document.querySelectorAll('[data-case]'))b.onclick=()=>{
    if(b.dataset.case!==mount)route(bridge?'bridge':view,b.dataset.case);
  };
  for(const button of document.querySelectorAll('[data-view]'))button.onclick=()=>route(button.dataset.view);
  el('#studio').onclick=()=>route('assembly');
  el('#bridge').onclick=()=>route('bridge');
  window.onhashchange=()=>select(initial()).catch(fail);
  el('#reset').onclick=frame;
  function zoom(factor){
    camera.position.sub(controls.target).multiplyScalar(factor).add(controls.target);
    controls.update();
  }
  el('#plus').onclick=()=>zoom(.8);el('#minus').onclick=()=>zoom(1.25);
  canvas.onkeydown=e=>{
    if(!e.key.startsWith('Arrow'))return;
    e.preventDefault();
    const p=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    p.theta+=({ArrowRight:.12,ArrowLeft:-.12}[e.key]||0);
    p.phi+=({ArrowDown:.12,ArrowUp:-.12}[e.key]||0);
    camera.position.setFromSpherical(p.makeSafe()).add(controls.target);controls.update();
  };
  window.addEventListener('resize',()=>{fitCanvas();frame()});
  fitCanvas();
  await select(initial());
}
function fail(e){console.error(e);state.hidden=false;state.textContent='Unable to load the 3D view. Enable WebGL 2 and reload this page.'}
init().catch(fail);
