import * as T from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
const el=s=>document.querySelector(s), canvas=el('canvas'), scene=new T.Scene();
const perspective=new T.PerspectiveCamera(32,1,.25,10000);
const orthographic=new T.OrthographicCamera(-200,200,200,-200,.25,10000);
let camera=perspective, distance=1;
const bytes=s=>Uint8Array.from(atob(s), c=>c.charCodeAt(0)).buffer;
const glbs=data.map(bytes);
const trialUrl=glbs[10]&&URL.createObjectURL(new Blob([glbs[10]],{type:'model/gltf-binary'}));
const clampUrls=glbs.slice(11,14).map(g=>URL.createObjectURL(new Blob([g],{type:'model/gltf-binary'})));
const bracketUrl=glbs[14]&&URL.createObjectURL(new Blob([glbs[14]],{type:'model/gltf-binary'}));
const entryUrl=URL.createObjectURL(new Blob([glbs[9]],{type:'model/gltf-binary'}));
const assemblies={15:3,25:0,35:4};
const urls=Object.fromEntries(Object.entries(assemblies).map(([a,i])=>[a,URL.createObjectURL(new Blob([glbs[i]],{type:'model/gltf-binary'}))]));
let angle=25,raised=false,radioEnd=false,heading=0,slideStep=3,trialStep=0,keeperStep=0,clampStep=0,bracketStep=0;
const rotating=/^Solar_(Frame|Backing|Cells|Support|Feet|PanelBolts)/;
// Rotate only the panel subassembly, with its fixing pattern, in downloaded
// GLBs too. These nodes use world-space vertices and identity transforms.
const exportsByPose=new Map();
function panelUrl(){
 if(!heading)return urls[angle];
 const key=angle+'-'+heading;
 if(!exportsByPose.has(key)){
   const src=glbs[assemblies[angle]], words=new Uint32Array(src,0,5);
   const sceneJSON=JSON.parse(new TextDecoder().decode(new Uint8Array(src,20,words[3])));
   for(const node of sceneJSON.nodes)if(rotating.test(node.name)){
     node.rotation=[0,Math.sin(heading/2),0,Math.cos(heading/2)];
   }
   const json=new TextEncoder().encode(JSON.stringify(sceneJSON)), padding=' '.repeat((4-json.length%4)%4);
   const header=words.slice();
   header[3]=json.length+padding.length;
   header[2]+=header[3]-words[3];
   exportsByPose.set(key,URL.createObjectURL(new Blob([header,json,padding,src.slice(20+words[3])],{type:'model/gltf-binary'})));
 }
 return exportsByPose.get(key);
}
const labels={Entry:'Cable membranes',Lead:'Solar lead to J1',Solar:'Panel & supports',Lid:'Lid',Inlay:'Router tree insert',Gasket:'Tube gasket',Battery:'Battery pack',Board:'PCB',Radar:'Bare radar PCB',Body:'Shell & lens',Bracket:'Side bracket',Lock:'Padlock',Pin:'Keeper pin',LoRa:'LoRa antenna',WiFi:'Wi-Fi antenna',M8:'M8 service connector'};
const presets={
 Assembled:[[475,155,-290],98,410,0,'High edge along the bridge · Level radar'],
 Rim:[[440,185,310],47,218,0,'One solar membrane · Two solid drill pads · Four lid screws from below'],
 Lid:[[-52,600,0],55,252,0,'Tree roots face the mounting plate · Four clamps below · Four solar screw holes'],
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
 Lugs:[[-500,-230,220],35,174,0,'Bridge side · Joined lugs at ±58 mm · Show the pin and padlock in Parts'],
 Tracks:[[0,0,460],0,53,8,'Left · 10 mm stop on upper flat     /     Right · 20 mm head channel and 13 mm throat'],
 Bracket:[[285,140,120],32,260,0,'12 M8 mounting positions · 180 or 120 mm spacing · Four welded M10 × 40 bolts']
};
const hidden={Lugs:['Solar','Bracket','Pin','Lock','M8','LoRa','WiFi','Radar','Board','Battery','Entry','Lead'],Entries:[],Wiring:['Lid','Solar','Bracket','Pin','Lock','M8','LoRa','WiFi'],Rim:['Solar','Pin','Lock','Bracket','M8','LoRa','WiFi','Battery','Board','Radar'],Tracks:[],Ports:['Solar','Pin','Lock','Bracket','M8','LoRa','WiFi','Battery','Radar','Board'],Assembled:[],Antennas:[],Lid:['LoRa','WiFi','Solar','Lead','Pin','Lock'],Seal:[],Solar:[],Lens:['M8','Gasket','LoRa','WiFi','Radar','Board','Battery','Solar','Pin','Bracket','Lock'],Open:['Pin','Lid','Solar','Bracket','Lock','Battery','Board'],Exploded:['Pin','Lock','Bracket'],Section:[],Socket:[],Lift:['Pin','Lock'],Bracket:Object.keys(labels).filter(id=>id!=='Bracket')};
const offsets={Entry:0,Lead:0,M8:0,Inlay:303,Gasket:246,LoRa:0,WiFi:0,Solar:340,Lid:275,Battery:195,Board:144,Pin:0,Radar:102,Body:0,Bracket:0,Lock:0};
const compact=document.documentElement.dataset.compact==='true';
if(compact){
 presets.Assembled=[[385,205,-510],100,407,0,'73 mm case · Intact SEN0676 · Independent solar carrier'];
 presets.Lid[4]='Roots towards the bridge · Eight independent lid screws';
 labels.Pin='Full-length pin';
 labels.Bracket='Bracket & clamps';
 presets.Bracket=[[285,132,440],26,154,14,''];
 presets.Tracks[4]='Left · Upper stud seat     /     Right · Track lip held between the blue strip and stud head';
 presets.Lift[4]='Pin and padlock removed · Clamps released · Case lifted 90 mm';
 hidden.Exploded=['Pin','Lock'];
 hidden.Lugs=hidden.Lugs.filter(id=>!['Pin','Lock','Bracket'].includes(id));
 presets.Slides=[[195,120,-470],51,245,0,''];
 presets.Joints=[[500,100,-152],94,54,10,''];
 hidden.Joints=Object.keys(labels).filter(id=>id!=='Solar');
 hidden.Slides=['Bracket','LoRa','WiFi','M8','Lead','Lock','Pin','Board','Battery','Radar'];
 presets.Solar=[[0,0,480],104,374,0,'View from the antenna end · Bridge at left'];
 presets.Clamp=[[-480,-165,225],21,183,11,''];
 hidden.Clamp=Object.keys(labels).filter(id=>!['Bracket','Pin','Lock','Body'].includes(id));
 const tilt=el('#tilt');
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="bracket" role="group" aria-label="Bracket inspection" hidden><button>Nuts backed off</button><button>Fitted</button><button>Side view</button></div>');
 el('#bracket').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   const refit=bracketStep===2||i===2;
   bracketStep=i;
   apply();if(refit)pose();
 });
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="clamp" role="group" aria-label="Vibration mount trial" hidden><button>Overview</button><button>Released</button><button>Clamped</button></div>');
 el('#clamp').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   const refit=!clampStep||!i;
   clampStep=i;
   apply();if(refit)pose();
 });
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="keeper" role="group" aria-label="Keeper pin" hidden><button>Fitted</button><button>Padlock end</button><button>Cross-hole</button><button>Bare lugs</button></div>');
 el('#keeper').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   keeperStep=i;
   inputs.Pin.checked=i!==3;
   inputs.Lock.checked=i<2;
   inputs.Bracket.checked=i===0;
   apply();pose();
 });
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="trial" role="group" aria-label="Slide samples" hidden><button>Seated</button><button>No screws</button><button>Partway out</button></div>');
 el('#trial').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{trialStep=i;apply();pose()});
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="slide" role="group" aria-label="Solar attachment" hidden><button>Sockets</button><button>Slide in</button><button>Locked</button><button>Carrier</button></div>');
 tilt.insertAdjacentHTML('beforeend','<div id="heading" role="group" aria-label="Panel slope facing the bridge"><button>Left · M8</button><button>Away</button><button>Right · RF</button></div>');
 el('#heading').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{heading=(i-1)*Math.PI/2;apply()});
 el('#slide').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{slideStep=i;apply()});
 presets.Rim=[[335,286,405],39,258,0,'Bevelled cover · Recessed tree insert · Solar inlet and two closed pads'];

 presets.Lugs=[[-490,-145,120],21,163,0,''];
 labels.Radar='SEN0676 and locknut';
 labels.Body='Shell and mounting seat';
 presets.Section=[[0,0,480],25,139,1,'73 mm closed · 5 mm above pack · Lens projects 21.65 mm'];
 presets.Socket=[[145,130,240],13,115,2,'Trial seat · Factory radar above · Face seal in orange · Locknut below'];
 presets.Lens=[[150,-410,160],24,252,0,'Underside · G1½ retaining nut · Factory lens'];
 presets.Ports=[[300,55,410],49.5,51,0,'M8 · 2.4 mm wall · 1 mm hex lip · Ø24 mm plug clearance'];
 presets.Open[4]='Main board and battery removed · Intact SEN0676 on the floor';
 presets.Exploded[4]='Install the radar before the PCB · Fit the locknut from below';
 presets.Access=[[45,500,0],41,188,0,'Cable exits above PCB · M8 on the left · Battery removed'];
 hidden.Access=['Lid','Solar','Bracket','Battery','Pin','Lock','Gasket','Lead'];
 hidden.Lens=hidden.Lens.filter(id=>id!=='Radar');
 hidden.Wiring=hidden.Wiring.filter(id=>id!=='Radar');
}
function lift(id,name){
 if(compact&&id==='Radar'){
   if(view==='Socket')return name==='Radar_Nut'?-.015:name==='Radar_FaceSeal'?.006:.020;
   if(view==='Exploded')return name==='Radar_Nut'?-.036:name==='Radar_FaceSeal'?.012:.064;
 }
 if(view==='Exploded')return offsets[id]/1000;
 if(view==='Socket'&&id==='Radar')return .032;
 return view==='Lift'&&id!=='Bracket'?.09:0;
}
const detailLight=new T.DirectionalLight(0xfff9ee,2.5);
const inputs={},buttons={};let renderer,controls,models,view='Assembled';
function paint(){renderer.render(scene,camera)}
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight;
 if(!h||!w)return;
 renderer.setSize(w,h,false);
 const v=view==='Seal'&&raised?40:presets[view][2];
 const width={Bracket:compact&&bracketStep!==2?245:v,Clamp:clampStep?v:268,Access:279,Lugs:compact&&[1,2].includes(keeperStep)?v:246,Entries:215,Tracks:86,Exploded:320,Section:compact?204:182,Slides:290}[view]||v;
 // Reserve space for the controls below the model, including wrapped panel buttons.
 const inset=compact&&['Solar','Assembled','Lift','Exploded','Slides','Joints','Lid','Antennas','Lugs','Clamp','Bracket'].includes(view)
   ?Math.min(.52*h,(w<=620?165:view==='Assembled'?44:96)):0;
 const half=Math.max(v*h/(h-inset),width*h/w)*.5;
 // Match the two projections at the orbit target, including on narrow screens.
 if(camera.isPerspectiveCamera){
   camera.aspect=w/h;
   camera.fov=T.MathUtils.radToDeg(2*Math.atan(half/distance));
 }else{
   camera.top=half;camera.bottom=-half;camera.right=half*w/h;camera.left=-camera.right;
 }
 camera.setViewOffset(w,h,0,inset*.32,w,h);paint();
}
function magnification(){
 return camera.isPerspectiveCamera?distance/controls.getDistance():camera.zoom;
}
function zoomTo(scale){
 scale=T.MathUtils.clamp(scale,controls.minZoom,controls.maxZoom);
 if(camera.isPerspectiveCamera){
   camera.position.sub(controls.target).setLength(distance/scale).add(controls.target);
 }else camera.zoom=scale;
 controls.update();resize();
}
function project(){
 const scale=magnification(),previous=camera;
 camera=el('#projection').value==='perspective'?perspective:orthographic;
 controls.object=camera;
 camera.position.copy(previous.position).sub(controls.target).setLength(distance).add(controls.target);
 zoomTo(scale);
}
function pose(){
 const [dir,z]=presets[view];
 camera.zoom=1;
 if(compact&&view==='Bracket'){
   controls.target.set(...(bracketStep===2?[-84,z,0]:[-90,z,13]));
   camera.position.set(...(bracketStep===2?[5,0,480]:dir));
 }else if(view==='Clamp'){
   controls.target.set(...(clampStep?[-78,30,40]:[-51,z,0]));
   camera.position.set(...(clampStep?[0,0,400]:dir));
 }else if(compact&&view==='Lugs'){
   const close=keeperStep===1||keeperStep===2;
   controls.target.set(close?-82:-54,close?(keeperStep===1?-6:7):z,close?77:0);
   camera.position.set(...(close?[-400,keeperStep===1?120:390,210]:dir));
 }else if(view==='Joints'){
   controls.target.set(0,z,0);
   camera.position.set(...(trialStep===2?[320,195,370]:dir));
 }else if(view==='Slides'){
   controls.target.set(-15,z,45);
   camera.position.set(...dir);
 }else if(view==='Ports'){
   controls.target.set(radioEnd?0:-20,z,(radioEnd?-1:1)*(compact?79:78));
   camera.position.set(...(radioEnd?[90,32,-460]:dir));
 }else{
   controls.target.set(view==='Bracket'?-81:view==='Lugs'?-25:view==='Lid'?-23:compact&&view==='Section'?-24:0,view==='Seal'&&raised?3:z,0);
   camera.position.set(...dir);
 }
 // Longer working distance for details cut from the full enclosure.
 const minimum={Ports:150,Section:340,Entries:360,Access:350,Exploded:1800,Bracket:410};
 distance=Math.max(presets[view][2]*1.75,minimum[view]||0);
 controls.minDistance=distance/controls.maxZoom;
 controls.maxDistance=distance/controls.minZoom;
 camera.position.setLength(distance).add(controls.target);
 controls.update();resize();
}
function apply(){
 const joint=view==='Seal';
 detailLight.visible=(compact&&view==='Bracket')||view==='Ports'||view==='Lugs'||view==='Clamp';
 if(view==='Bracket')detailLight.position.set(50,200,380);
 else if(view==='Lugs')detailLight.position.set(-310,115,-200);
 else detailLight.position.set(270,240,radioEnd?-145:145);
 el('#ports').hidden=view!=='Ports';
 el('#ports').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(radioEnd===Boolean(i))));
 if(compact){
   el('#bracket').hidden=view!=='Bracket';
   el('#bracket').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===bracketStep)));
   presets.Bracket[2]=bracketStep===2?125:154;
   presets.Bracket[4]=['Two blue pressure strips · Four M10 nuts backed off 15 mm for visibility · GLB shows fitted position',
     '12 mounting holes · Four M10 studs · Two blue pressure strips · Four gold nuts',
     'Side profile · Plate, nuts, pressure strips and stud heads'][bracketStep];
   el('#clamp').hidden=view!=='Clamp';
   el('#clamp').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===clampStep)));
   presets.Clamp[2]=clampStep?91:183;
   presets.Clamp[3]=11+clampStep;
   presets.Clamp[4]=['Vibration mount trial · Plate hidden · Two pressure strips and four M10 nuts',
     'Cut through one track lip · 0.7 mm behind the case · 0.8 mm under the heads',
     'Blue strip presses the green track against both stud heads · Nominal contact'][clampStep];
 }
 const section=joint&&raised?6:presets[view][3] || assemblies[angle];
 const free=!presets[view][3] && (!inputs.Lid.checked || view==='Exploded');
 el('#tree').hidden=view!=='Lid' || !inputs.Lid.checked;
 el('#tree').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(inputs.Inlay.checked===Boolean(i))));
 el('#joint').hidden=!joint;
 el('#joint').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(raised===Boolean(i))));
 const solar=inputs.Solar.checked && !presets[view][3] && view!=='Slides';
 if(compact){
   el('#keeper').hidden=view!=='Lugs';
   el('#keeper').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===keeperStep)));
   presets.Lugs[2]=[173,82,38,173][keeperStep];
   presets.Lugs[4]=['Ø6 × 150 mm under head · Both lower studs captured · Plate hidden',
     'M8 end · ABUS 165/20 trial fit · Ø3 mm shackle through the pin',
     'Ø3.5 mm cross-hole · Centre 7 mm from tip',
     'Two Ø7 mm bores · 14 mm wide eyes'][keeperStep];
   el('#trial').hidden=view!=='Joints';
   el('#trial').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===trialStep)));
   presets.Joints[2]=trialStep===2?85:54;
   presets.Joints[4]=['32 mm samples · M3 locks stop sliding','Shoe lip captures the carrier · Dovetail captures the foot','Screws removed · The two joints slide along the rails'][trialStep];
   el('#slide').hidden=view!=='Slides';
   el('#slide').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(slideStep===i)));
   el('#heading').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(heading===(i-1)*Math.PI/2)));
   presets.Slides[4]=['Four external sockets · Eight lid clamps stay seated','Engage from the ends · Slide 14.5 mm towards the bridge','One M3 lock per end · Keys carry uplift','97 mm rails · Two M3 locks · Choose either pair of top channels'][slideStep];
 }
 el('#tilt').hidden=!solar || view==='Lid';
 el('#caption').textContent=joint&&raised?'4 mm hollow tube · 5.4 × 3.2 mm groove · 0.8 mm proud':(solar?angle+'° · '+(compact?(heading<0?'Towards M8':heading>0?'Towards antennas':'Away from bridge')+' · ':''):'')+presets[view][4];
 if(view==='Ports'&&radioEnd)el('#caption').textContent=compact?'LoRa & Wi-Fi · Ø6.5 mm bores · 13 mm hexes · 2.4 mm wall · 1 mm lips':'LoRa & Wi-Fi · Ø6.5 mm trial bores · 13 mm fittings across corners';
 for(const b of el('#tilt').querySelectorAll(':scope > button'))b.setAttribute('aria-pressed',String(parseInt(b.textContent)===angle));
 el('#download').href=view==='Entries'?entryUrl:view==='Joints'?trialUrl:panelUrl();
 el('#download').download=(compact?'MarikoNode-73-':'MarikoNode-')+(view==='Entries'?'entries':view==='Joints'?'joints':angle+(heading<0?'-m8':heading>0?'-antenna':''))+'.glb';
 if(compact&&view==='Bracket'){
   el('#download').href=bracketUrl;
   el('#download').download='MarikoNode-73-bracket.glb';
 }
 if(view==='Clamp'){
   el('#download').href=clampUrls[clampStep];
   el('#download').download='MarikoNode-73-'+['clamp','released-section','clamped-section'][clampStep]+'.glb';
 }
 models.forEach((m,i)=>{m.visible=i===section || (free && i===7);if(!m.visible)return;
 m.traverse(p=>{if(!p.isMesh)return;const id=p.name.split('_')[0];
 p.visible=inputs[id].checked && (id!=='Inlay'||inputs.Lid.checked) && !(free && p.name==='Gasket_Closed');p.position.y=p.userData.y+lift(id,p.name);
 if(compact){
   // The captive strips stay with the plate during removal. Reset each
   // transform when changing views so the fitted position is repeatable.
   const nut=p.name.startsWith('Bracket_Nut');
   p.position.x=0;
   if(view==='Lift'){
     if(id!=='Bracket')p.position.x=-.0008;
     else if(nut||p.name.startsWith('Bracket_Strip'))p.position.x=-.0015;
   }
   if(view==='Bracket'&&bracketStep===0&&nut)p.position.x=-.015;
 }
 if(compact && (view==='Lugs'||(view==='Clamp'&&!clampStep)) && p.name==='Bracket_Plate')p.visible=false;
 if(compact && id==='Solar'){
   if(view==='Joints'){
     if(/Trial(Top|Side)$/.test(p.name))p.visible=p.visible&&trialStep===0;
     p.position.x=trialStep===2?(p.name.endsWith('Foot') ? .019 : p.name.endsWith('Shoe')?-.019:0):0;
   }
   if(rotating.test(p.name))p.rotation.y=heading;
   if(p.name.startsWith('Solar_Shoe'))p.position.x=view==='Slides'&&slideStep===1 ? .0145 : 0;
   if(view==='Slides'){
     const stage=p.name.startsWith('Solar_Shoe')?1:p.name.startsWith('Solar_Stop')?2:
       ['Solar_Carrier','Solar_Anchors'].includes(p.name)?3:4;
     p.visible=p.visible&&slideStep>=stage;
   }
 }
 });});paint();
}
function select(k){
 view=k;
 if(compact&&k==='Lugs')keeperStep=0;
 if(compact&&k==='Bracket')bracketStep=0;
 for(const [id,b] of Object.entries(buttons))b.setAttribute('aria-pressed',String(id===k));
 const available={
   Entries:['Body','Entry','Lid','Inlay'],Tracks:['Body','Bracket'],Seal:['Body','Lid','Gasket'],
   Socket:['Body','Radar'],Lens:['Body','Radar'],Joints:['Solar'],
   Section:['Body','Lid','Inlay','Gasket','Radar','Battery','Board',...(compact?['Bracket']:[])],
   Clamp:['Body','Bracket','Pin','Lock']
 };
 if(compact)available.Bracket=['Bracket'];
 for(const [key,input] of Object.entries(inputs)){
   input.checked=!hidden[k].includes(key) && (key!=='Lead'||!['Open','Exploded','Rim'].includes(k));
   input.parentNode.style.display=available[k]&&!available[k].includes(key)?'none':'';
 }
 apply();pose();
}
async function init(){
 renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
 renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 if(!compact)camera=orthographic;
 el('#projection').value=camera.isPerspectiveCamera?'perspective':'orthographic';
 el('#projection').onchange=project;
 controls=new OrbitControls(camera,canvas);controls.minZoom=.25;controls.maxZoom=10;controls.addEventListener('change',paint);
 scene.add(detailLight);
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
 for(const b of el('#tilt').querySelectorAll(':scope > button'))b.onclick=()=>{angle=parseInt(b.textContent);apply()};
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
 for(const [q,f] of [['#minus',.8],['#plus',1.25]])el(q).onclick=()=>zoomTo(magnification()*f);
 if(compact){buttons.Solar.after(buttons.Slides,buttons.Joints);buttons.Lugs.after(buttons.Clamp)}
 const start=location.hash.slice(1);
 radioEnd=compact && start==='RadioPorts';
 select(radioEnd?'Ports':Object.hasOwn(presets,start)?start:view);
 el('#msg').remove();new ResizeObserver(resize).observe(el('main'));
}
init().catch(e=>{console.error(e);el('#msg').textContent='3D preview needs WebGL 2. Use Download GLB to open the model in a 3D viewer.'});
