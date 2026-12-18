import * as T from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { finish,pose } from './parts.js';
import { setting } from './setting.js';
import { shading } from './shading.js';
import { field } from './surface.js';

const el=q=>document.querySelector(q);
const canvas=el('canvas'),state=el('#state');
const views={
  assembly:['MarikoNode 73','River & bridge sensing','The radar tracks river level. Two accelerometers measure bridge vibration from a pod on the steel mounting plate.'],
  solar:['Voltaic P105','Slide-out solar panel','Free the cable at J18 and the floor gland. Remove both side screws. The panel and both rails slide out together while the frame stays on the case.'],
  radar:['80 GHz radar','River level','The downward-facing lens measures the gap to the water from 0.15 to 40 m. When the river rises, that gap shrinks.'],
  vibration:['A2 vibration pod','Bridge vibration','Four screws secure the pod to the steel plate. The two accelerometers stay in position when the main unit lifts off.'],
  exploded:['Assembly detail','Inside the sensor','The enclosure and electronics are on the left. The solar mount is on the right. Wiring is hidden for clarity.'],
};
// Target, camera direction, minimum vertical and horizontal framing in millimetres.
const frames={
  assembly:[[0,72,30],[.96,.52,1.08],456,472],
  bridge:[[0,65,21],[1.18,.32,1.23],459,494],
  solar:[[15,87,27],[.59,.47,1.12],410,469],
  removed:[[70,85,30],[.56,.46,1.18],441,545],
  radar:[[0,32,22],[.64,-1.17,.56],434,514],
  vibration:[[-88,20,0],[1,.16,.36],167,288],
  sensors:[[-95,29,0],[1,.05,-.06],65,92],
  exploded:[[0,300,0],[.57,.32,1],906,1070],
};
function initial(){
  const id=location.hash.slice(1).toLowerCase();
  return id==='bridge'||id==='installation'?'bridge':id==='features'||id==='overview'?'radar':Object.hasOwn(views,id)?id:'assembly';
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
  const model=(await new GLTFLoader().parseAsync(Uint8Array.from(atob(assets.model),c=>c.charCodeAt(0)).buffer,'')).scene;
  const parts=[];
  model.traverse(p=>{if(p.isMesh){finish(p);parts.push(p)}});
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
    else paint(scene,camera);
    canvas.dataset.drawn=view;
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
    const focus=detail?(view==='solar'?'removed':'sensors'):view;
    const [target,dir,high,wide]=frames[focus];
    const fillH=bridge?.98:portrait?(h<660?.41:.48):.83;
    const fillW=bridge?.9:portrait?.9:.61;
    const height=Math.max(high/fillH,wide/(aspect*fillW));
    if(!portrait)el('.copy').style.maxWidth=Math.min(340,.246*w)+'px';
    else el('.copy').style.maxWidth='';
    const radius=initialDistance=height/(2*Math.tan(T.MathUtils.degToRad(camera.fov/2)));
    camera.clearViewOffset();
    camera.aspect=aspect;
    const cx=bridge?.5:portrait?.48:.61;
    const cy=bridge?.49:portrait?.382:.505;
    camera.setViewOffset(w,h,(.5-cx)*w,(.5-cy)*h,w,h);
    camera.updateProjectionMatrix();
    controls.target.fromArray(target);
    camera.position.fromArray(dir).setLength(radius).add(controls.target);
    controls.minDistance=radius*.34;controls.maxDistance=radius*2.25;
    controls.minAzimuthAngle=bridge?.34:-Infinity;
    controls.maxAzimuthAngle=bridge?2.35:Infinity;
    controls.minPolarAngle=bridge?.98:0;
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
    if(bridge)return;
    const [eyebrow,title,desc]=views[view];
    el('#eyebrow').textContent=eyebrow;
    el('h1').textContent=title;
    el('p').textContent=view==='vibration'&&detail?'The ADXL355 and LIS2DW12 share a rigid board. The enclosure is hidden here to show both components.':desc;
    action.hidden=!['solar','vibration'].includes(view);
    action.textContent=view==='solar'?(detail?'Slide back in':'Slide panel out'):(detail?'Show pod':'See accelerometers');
  }
  function arrange(animate){
    cancelAnimationFrame(anim);moving=false;
    const movements=[];
    for(const part of parts){
      const end=pose(part.name,view,detail);
      part.visible=!!end;
      if(!end)continue;
      end.multiplyScalar(.001);
      if(animate&&!software&&!part.position.equals(end))movements.push([part,part.position.clone(),end]);
      else part.position.copy(end);
    }
    frame();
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
    if(id==='bridge'){
      state.hidden=false;state.textContent='Preparing the bridge…';
      await env.loadBridge();
      if(seq!==token)return;
    }
    view=id;bridge=id==='bridge';detail=false;field.value=bridge?1:0;
    showText();arrange(!reduced.matches&&id==='exploded');
    el('#save').disabled=false;state.hidden=true;
    document.body.dataset.view=view;
  }
  action.onclick=()=>{detail=!detail;showText();arrange(!reduced.matches&&view==='solar')};
  const route=id=>{if(location.hash==='#'+id)select(id).catch(fail);else location.hash=id};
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
  el('#save').onclick=()=>{
    // Render the same scene, in the user's pose, without the web controls.
    const button=el('#save');button.disabled=true;
    button.querySelector('span').textContent='Saving…';
    const saved=()=>{button.disabled=false;button.querySelector('span').textContent='Save image'};
    const oldSize=renderer.getSize(new T.Vector2()),ratio=renderer.getPixelRatio();
    const out=document.createElement('canvas'),ctx=out.getContext('2d');
    const dims=oldSize.clone().multiplyScalar(2560/Math.max(oldSize.x,oldSize.y)).round();
    const photo=camera.clone();
    photo.clearViewOffset();photo.aspect=dims.x/dims.y;photo.updateProjectionMatrix();
    try{
      cancelAnimationFrame(anim);moving=false;
      for(const part of parts)if(part.visible)part.position.copy(pose(part.name,view,detail)).multiplyScalar(.001);
      renderer.setPixelRatio(1);
      renderer.setSize(dims.x,dims.y,false);
      renderer.shadowMap.needsUpdate=true;paint(scene,photo);
      out.width=dims.x;out.height=dims.y;
      ctx.drawImage(canvas,0,0);
      const em=Math.max(20,Math.min(dims.x,dims.y)*.017);
      const label='CONCEPT RENDER';
      ctx.font='600 '+em+'px system-ui';ctx.letterSpacing=em*.12+'px';
      const length=ctx.measureText(label).width;
      ctx.translate(dims.x-length-2.5*em,dims.y-3.6*em);
      ctx.fillStyle='rgba(8,55,50,.93)';ctx.fillRect(0,0,length+em*1.6,em*2.1);
      ctx.fillStyle='white';ctx.fillText(label,em*.8,em*1.41);
      const file='MarikoNode-73-'+view+(detail?'-detail':'')+'.png';
      out.toBlob(blob=>{
        saved();
        if(!blob){fail(new Error('PNG export failed'));return}
        const a=document.createElement('a');a.download=file;a.href=URL.createObjectURL(blob);
        a.click();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
      });
    }catch(error){saved();throw error}finally{
      renderer.setSize(oldSize.x,oldSize.y,false);renderer.setPixelRatio(ratio);schedule();
    }
  };
  window.addEventListener('resize',()=>{fitCanvas();frame()});
  fitCanvas();
  await select(initial());
}
function fail(e){console.error(e);state.hidden=false;state.textContent='Unable to load the 3D view. Enable WebGL 2 and reload this page.'}
init().catch(fail);
