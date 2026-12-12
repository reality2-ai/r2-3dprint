import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
const el=s=>document.querySelector(s), canvas=el('canvas'), scene=new T.Scene(), camera=new T.OrthographicCamera(-200,200,200,-200,1,4000);
const bytes=s=>Uint8Array.from(atob(s), c=>c.charCodeAt(0)).buffer;
const glbs=data.map(bytes);
const entryUrl=URL.createObjectURL(new Blob([glbs[9]],{type:'model/gltf-binary'}));
const assemblies={15:3,25:0,35:4};
const urls=Object.fromEntries(Object.entries(assemblies).map(([a,i])=>[a,URL.createObjectURL(new Blob([glbs[i]],{type:'model/gltf-binary'}))]));
let angle=25,raised=false,radioEnd=false;
const labels={Entry:'Cable membranes',Lead:'Solar lead to J1',Solar:'Panel & supports',Lid:'Lid',Inlay:'Router tree insert',Gasket:'Tube gasket',Battery:'Battery pack',Board:'PCB',Radar:'Bare radar PCB',Body:'Shell & lens',Bracket:'Side bracket',Lock:'Padlock',Pin:'Keeper pin',LoRa:'LoRa antenna',WiFi:'Wi-Fi antenna',M8:'M8 service connector'};
const presets={
 Assembled:[[475,155,-290],98,410,0,'High edge along the bridge · Level radar'],
 Rim:[[440,185,310],47,218,0,'One solar membrane · Two solid drill pads · Four lid screws from below'],
 Lid:[[0,600,55],80,222,0,'Four M3 × 10 clamps from below · Corner holes take four M3 × 16 solar screws'],
 Seal:[[110,80,490],0,33,5,'6 mm outer skirt · 3 mm inner lip · 20% nominal squeeze'],
 Entries:[[510,70,45],48,178,9,'Three openings · Solar in gold · Two spare membranes · Hide cable membranes to inspect the holes'],
 Wiring:[[145,560,95],48,256,0,'Solar cable through the outward wall to J1 · Trial route above the board'],
 Ports:[[90,32,460],61.5,69,0,'M8 · Ø8.4 mm trial bore · 11 mm fitting across corners'],
 Antennas:[[90,150,-530],96,325,0,'LoRa 150 mm · Wi-Fi 110 mm · Trial antenna sizes'],
 Solar:[[0,0,480],96,337,0,'Bridge on the left · Two matching spacers · Level radar'],
 Socket:[[140,275,270],26,115,2,'Test piece · Bare radar PCB lifted above the clips and integral lens'],
 Section:[[0,0,480],45,121,1,'Flat inside face · 22.4 mm board gap · Lens tip flush with the floor'],
 Lens:[[165,-395,190],42,277,0,'Underside · Four recessed clamp heads · Lens tip flush with the base'],
 Open:[[170,500,165],44,277,0,'PCB and pack removed · Hide the bare radar PCB to see the lens'],
 Exploded:[[250,142,550],239,730,0,'Lens stays in the shell · Bare radar, main board, battery pack and lid lift out'],
 Lift:[[245,148,485],134,411,0,'Unlocked · Box lifted 90 mm from the bridge bracket'],
 Tracks:[[0,0,460],0,53,8,'Left · 10 mm stop on upper flat     /     Right · 20 mm head channel and 13 mm throat'],
 Bracket:[[285,140,120],32,260,0,'Flat plate · Four welded M10 × 40 bolts · Upper flats support the tracks']
};
const hidden={Entries:[],Wiring:['Lid','Solar','Bracket','Pin','Lock','M8','LoRa','WiFi'],Rim:['Solar','Pin','Lock','Bracket','M8','LoRa','WiFi','Battery','Board','Radar'],Tracks:[],Ports:['Solar','Pin','Lock','Bracket','M8','LoRa','WiFi','Battery','Radar','Board'],Assembled:[],Antennas:[],Lid:['LoRa','WiFi','Solar','Bracket','Pin','Lock'],Seal:[],Solar:[],Lens:['M8','Gasket','LoRa','WiFi','Radar','Board','Battery','Solar','Pin','Bracket','Lock'],Open:['Pin','Lid','Solar','Bracket','Lock','Battery','Board'],Exploded:['Pin','Lock','Bracket'],Section:[],Socket:[],Lift:['Pin','Lock'],Bracket:['M8','Gasket','LoRa','WiFi','Lid','Solar','Battery','Board','Radar','Body','Lock']};
const offsets={Entry:0,Lead:0,M8:0,Inlay:303,Gasket:246,LoRa:0,WiFi:0,Solar:340,Lid:275,Battery:195,Board:144,Pin:0,Radar:102,Body:0,Bracket:0,Lock:0};
const portLight=new T.DirectionalLight(0xfff9ee,2.5);
const inputs={},buttons={};let renderer,controls,models,view='Assembled';
function paint(){renderer.render(scene,camera)}
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight;
 if(!h||!w)return;
 renderer.setSize(w,h,false);
 let v=view==='Seal'&&raised?40:presets[view][2],width=view==='Entries'?215:view==='Tracks'?86:view==='Exploded'?290:view==='Section'?112:v;
 const half=Math.max(v,width*h/w)*.5;
 camera.top=half;camera.bottom=-half;camera.right=half*w/h;camera.left=-camera.right;
 camera.updateProjectionMatrix();paint();
}
function pose(){
 const [dir,z]=presets[view];
 camera.zoom=1;
 if(view==='Ports'){
   controls.target.set(radioEnd?0:-20,z,radioEnd?-78:78);
   camera.position.set(...(radioEnd?[90,32,-460]:dir));
 }else{
   controls.target.set(view==='Bracket'?-81:0,view==='Seal'&&raised?3:z,0);
   camera.position.set(...dir);
 }
 camera.position.add(controls.target);
 controls.update();resize();
}
function apply(){
 const joint=view==='Seal';
 portLight.visible=view==='Ports';
 portLight.position.set(270,240,radioEnd?-145:145);
 el('#ports').hidden=view!=='Ports';
 el('#ports').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(radioEnd===Boolean(i))));
 const section=joint&&raised?6:presets[view][3] || assemblies[angle];
 const free=!presets[view][3] && (!inputs.Lid.checked || view==='Exploded');
 el('#tree').hidden=view!=='Lid' || !inputs.Lid.checked;
 el('#tree').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(inputs.Inlay.checked===Boolean(i))));
 el('#joint').hidden=!joint;
 el('#joint').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(raised===Boolean(i))));
 const solar=inputs.Solar.checked && !presets[view][3];
 el('#tilt').hidden=!solar || view==='Lid';
 el('#caption').textContent=joint&&raised?'4 mm hollow tube · 5.4 × 3.2 mm groove · 0.8 mm proud':(solar?angle+'° · ':'')+presets[view][4];
 if(view==='Ports'&&radioEnd)el('#caption').textContent='LoRa & Wi-Fi · Ø6.5 mm trial bores · 13 mm fittings across corners';
 for(const b of el('#tilt').querySelectorAll('button'))b.setAttribute('aria-pressed',String(parseInt(b.textContent)===angle));
 el('#download').href=view==='Entries'?entryUrl:urls[angle];
 el('#download').download=view==='Entries'?'MarikoNode-entries.glb':'MarikoNode-'+angle+'.glb';
 models.forEach((m,i)=>{m.visible=i===section || (free && i===7);if(!m.visible)return;
 m.traverse(p=>{if(!p.isMesh)return;const id=p.name.split('_')[0];
 p.visible=inputs[id].checked && (id!=='Inlay'||inputs.Lid.checked) && !(free && p.name==='Gasket_Closed');p.position.y=p.userData.y+(view==='Exploded'?offsets[id]/1000:view==='Socket'&&id==='Radar'?.032:view==='Lift'&&id!=='Bracket'?.09:0);
 });});paint();
}
function select(k){
 view=k;
 for(const [id,b] of Object.entries(buttons))b.setAttribute('aria-pressed',String(id===k));
 Object.keys(labels).forEach(key=>{inputs[key].checked=!hidden[k].includes(key) && (key!=='Lead'||!['Open','Exploded','Rim'].includes(k)); inputs[key].parentNode.style.display=((k==='Entries'&&!['Body','Entry','Lid','Inlay'].includes(key))||(k==='Tracks'&&!['Body','Bracket'].includes(key))||(k==='Seal'&&!['Body','Lid','Gasket'].includes(key))||(k==='Section'&&['M8','Pin','Lock','Solar','Bracket','LoRa','WiFi'].includes(key))||(['Socket','Lens'].includes(k)&&!['Body','Radar'].includes(key)))?'none':'';});
 apply();pose();
}
async function init(){
 renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 controls=new OrbitControls(camera,canvas);controls.minZoom=.25;controls.maxZoom=10;controls.addEventListener('change',paint);
 scene.add(portLight);
 scene.add(new T.HemisphereLight(0xf6fbff,0xe3e8f3,1.43));
 const key=new T.DirectionalLight(0xfff6e9,2.05);key.position.set(230,510,350);
 key.target.position.y=100;scene.add(key,key.target);key.castShadow=true;
 Object.assign(key.shadow.camera,{left:-310,right:310,bottom:-310,top:420,near:1,far:1400});key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=.21;key.shadow.bias=-.00013;
 const fill=new T.DirectionalLight(0xe6f7ff,1.1);fill.position.set(-280,260,-310);scene.add(fill);
 const underside=new T.DirectionalLight(0xfff9f1,2.35);
 underside.position.set(215,-225,110);scene.add(underside);
 const loader=new GLTFLoader();
 models=await Promise.all(glbs.map(async buffer=>{
 const {scene:m}=await loader.parseAsync(buffer,''); m.scale.setScalar(1000);
 m.traverse(p=>{if(!p.isMesh)return;p.castShadow=p.receiveShadow=true;
 if(p.geometry.index)p.geometry=p.geometry.toNonIndexed();p.geometry.computeVertexNormals();
 if(!p.material.userData.converted){p.material.color.convertSRGBToLinear();p.material.userData.converted=true}p.userData.y=p.position.y;
 });scene.add(m);return m;}));
 for(const [k,t] of Object.entries(labels)){const l=document.createElement('label'),i=document.createElement('input');i.type='checkbox';inputs[k]=i;i.onchange=apply;l.append(i,t);el('details').append(l);}
 for(const k in presets){const b=document.createElement('button');b.textContent=k;b.onclick=()=>select(k);el('nav').append(b);buttons[k]=b;}
 for(const b of el('#tilt').querySelectorAll('button'))b.onclick=()=>{angle=parseInt(b.textContent);apply()};
 el('#ports').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   radioEnd=Boolean(i);
   apply();pose();
 });
 el('#joint').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   const previousY=controls.target.y;
   raised=Boolean(i);
   inputs.Lid.checked=inputs.Gasket.checked=true;
   apply();
   if(view==='Seal'){controls.target.y=raised?3:0;camera.position.y+=controls.target.y-previousY;controls.update();resize()}
 });
 el('#tree').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   inputs.Inlay.checked=Boolean(i);
   apply();
 });
 el('#reset').onclick=pose;
 for(const [q,f] of [['#minus',.8],['#plus',1.25]])el(q).onclick=()=>{camera.zoom=T.MathUtils.clamp(camera.zoom*f,.25,10);resize()};
 select(Object.hasOwn(presets,location.hash.slice(1))?location.hash.slice(1):view);el('#msg').remove();new ResizeObserver(resize).observe(el('main'));
}
init().catch(e=>{console.error(e);el('#msg').textContent='3D preview needs WebGL 2. Use Download GLB to open the model in a 3D viewer.'});
