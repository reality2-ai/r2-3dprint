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
let panelStep=4,angle=25,raised=false,radioEnd=false,heading=0,slideStep=3,removeStep=2,explodeStep=0,trialStep=0,keeperStep=0,clampStep=0,bracketStep=0;
const rotating=/^Solar_(Support|Feet|BeamBolts)/;
function leadName(){return 'Solar_Lead'+(heading<0?'M8':heading>0?'RF':'Away')}
// Tilt the frame about the centre of the two keyed seats, keeping the
// long axis facing outboard. Model-space Y is height, in metres.
const panelHeight=pitch=>127+90*Math.sin(pitch);
function panelPose(){
 const pitch=T.MathUtils.degToRad(angle);
 const spin=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),heading);
 const tilt=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,-1),pitch);
 const rotation=spin.clone().multiply(tilt).multiply(spin.invert()).multiply(tilt.invert());
 const pivot=new T.Vector3(0,panelHeight(pitch)/1000,0);
 return {rotation,move:pivot.clone().sub(pivot.applyQuaternion(rotation))};
}
// Rotate only the panel subassembly, with its fixing pattern, in downloaded
// GLBs too. These nodes use world-space vertices and identity transforms.
const exportsByPose=new Map();
function panelUrl(){
 if(!compact)return urls[angle];
 const key=angle+'-'+heading;
 if(!exportsByPose.has(key)){
   const src=glbs[assemblies[angle]], words=new Uint32Array(src,0,5);
   const sceneJSON=JSON.parse(new TextDecoder().decode(new Uint8Array(src,20,words[3])));
   const {rotation,move}=panelPose();
   sceneJSON.scenes[0].nodes=sceneJSON.scenes[0].nodes.filter(i=>{
     const node=sceneJSON.nodes[i];
     if(rotating.test(node.name))node.rotation=[0,Math.sin(heading/2),0,Math.cos(heading/2)];
     if(node.name.startsWith('Solar_P105')){
       node.rotation=rotation.toArray();node.translation=move.toArray();
     }
     return !node.name.startsWith('Solar_Lead')||node.name===leadName();
   });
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
let insideEntries=false;
// The RAK enclosure and the 73 mm case share one plate and clamp assembly.
const rakUrl=glbs[15]&&URL.createObjectURL(new Blob([glbs[15]],{type:'model/gltf-binary'}));
const rakTabs={RAK:'Mounted',RAKSolar:'Solar lid',RAKBelow:'Underneath',RAKCage:'Holder only',RAKParts:'Exploded',RAKLift:'Lift off'};
const rakLabels={Body:'RAK holder',Box:'RAK box & solar lid',Bolts:'Eight M3 screws',Radar:'Radar envelope',M8:'M8 connector',LoRa:'LoRa antenna',Bracket:'Bridge bracket & clamps',Pin:'Keeper pin',Lock:'Padlock'};
const kitUrl=glbs[16]&&URL.createObjectURL(new Blob([glbs[16]],{type:'model/gltf-binary'}));
const snapUrl=glbs[17]&&URL.createObjectURL(new Blob([glbs[17]],{type:'model/gltf-binary'}));
const kitTabs={PrintBracket:'Assembled',PrintExploded:'Exploded',PrintBolt:'Bolt & nut',PrintThread:'Thread travel',PrintPlate:'Plate & keys',PrintSnap:'Snap fit'};
const kitLabels={Plate:'Centre plate',Ends:'Keyed ends',Studs:'Threaded bolts',Nuts:'Threaded nuts',Strips:'Pressure strips',Pin:'Keeper pin'};
const kitPair=['PrintBolt','PrintThread'];
function placePrintPart(p,id){
 // The GLB stores fitted coordinates. Start every pose from those vertices.
 p.position.set(0,0,0);
 p.quaternion.identity();
 if(view==='PrintExploded'){
   if(id==='Ends')p.position.x=p.name==='Ends_0'?-.025:.025;
   if(id==='Pin')p.position.y=-.047;
   p.position.z=({Nuts:.012,Strips:.042,Studs:.116})[id]||0;
 }else if(view==='PrintPlate'){
   if(id==='Ends')p.position.x=p.name==='Ends_0'?-.022:.022;
   if(id==='Studs'){
     p.visible=p.visible&&p.name==='Studs_0';
     p.position.z=.028;
   }
 }else if(kitPair.includes(view)){
   p.visible=p.visible&&(p.name==='Studs_0'||p.name==='Nuts_0');
   if(!p.visible)return;
   const nut=id==='Nuts',apart=view==='PrintBolt';
   // Place the selected bolt horizontally. Positive turns move the nut
   // towards the square end, along local -Z on the fitted assembly.
   const turns=Number(el('#turns').value);
   p.rotateY(apart && nut ? -.69 : -Math.PI/2);
   if(nut&&!apart)p.rotateZ(-turns*2*Math.PI);
   p.position.set(.037,-.019,apart && nut ? -.0373 : -.0273).applyQuaternion(p.quaternion);
   if(apart)p.position.x+=nut ? .035 : -.012;
   else if(nut)p.position.x+=.0015*turns;
 }
}
const compact=document.documentElement.dataset.compact==='true';
if(compact){
 presets.PrintBracket=[[265,140,485],0,142,16,'14 A1 mini parts · Four threaded bolts and nuts · Two captive strips and one keeper pin'];
 presets.PrintExploded=[[480,315,288],-8,245,16,'Pass the bolts through the blue strips, thread on the nuts, then seat the square ends'];
 presets.PrintBolt=[[165,105,490],0,52,16,'Matched print threads · 1.5 mm pitch · 0.25 mm radial clearance in the nut'];
 presets.PrintThread=[[65,85,490],0,39,16,'Turn the nut along the bolt · One turn moves it 1.5 mm'];
 presets.PrintSnap=[[0,0,300],0,23,17,'Cut through the socket · 0.5 mm ridge on the square end · 0.55 mm groove in the green plate'];
 presets.PrintPlate=[[-310,215,470],0,173,16,'164 mm centre · Two keyed ends extend the plate to 208 mm · Square sockets for the printed bolts'];
 el('main').insertAdjacentHTML('beforeend','<div class="choice" id="travel" hidden><label for="turns">Turns</label><input type="range" id="turns" min="0" max="18" value="8" step="0.05"><output for="turns"></output></div>');
 el('#turns').oninput=apply;
 presets.RAK=[[365,215,435],22,238,15,'Unify 150 × 100 × 45 · Same bridge plate, clamps and keeper pin'];
 presets.RAKSolar=[[1,600,0],40,254,15,'Solar face unobstructed · All four corner guards stop below the lid seam'];
 presets.RAKBelow=[[170,-500,90],1,312,15,'Eight M3 screws into existing inserts · Centred Ø80 mm clearance in holder'];
 presets.RAKCage=[[310,350,310],24,221,15,'Print one holder · Flat face down · No changes to the steel bracket'];
 presets.RAKParts=[[310,160,515],55,378,15,'Box and radar lift together · Screws enter from underneath the holder'];
 presets.RAKLift=[[-350,140,480],67,354,15,'Pin removed · Clamp nuts backed off · Lift holder and case together'];
 for(const k of Object.keys(rakTabs)){
   const show=k==='RAKCage'?['Body']:Object.keys(rakLabels).filter(id=>!['RAKLift','RAKParts'].includes(k)||!['Pin','Lock'].includes(id));
   hidden[k]=Object.keys({...labels,...rakLabels}).filter(id=>!show.includes(id));
 }
 presets.Assembled=[[420,295,-530],106,465,0,'Voltaic P105 · 5 W · Slide-in edge rails · Two M3 release screws'];
 presets.P105=[[120,-420,290],156,404,0,'P105 slide-in frame'];
 hidden.P105=Object.keys(labels).filter(k=>k!=='Solar');
 presets.Lift[2]=485;
 presets.Antennas[2]=408;
 presets.Exploded=[[345,212,590],283,830,0,''];
 presets.Lid[4]='Roots towards the bridge · All eight screws fit from below';
 presets.Fasteners=[[315,-450,58],54,210,0,'Lid underside · Eight M3 × 10 screws withdrawn · Blind holes outside the gasket'];
 hidden.Fasteners=Object.keys(labels).filter(k=>!['Lid','Gasket'].includes(k));
 labels.Pin='Full-length pin';
 labels.Bracket='Bracket & clamps';
 presets.Bracket=[[285,132,440],26,154,14,''];
 presets.Tracks[4]='Left · Upper stud seat     /     Right · Track lip held between the blue strip and stud head';
 presets.Lift[4]='Pin and padlock removed · Clamps released · Case lifted 90 mm';
 hidden.Exploded=['Lead'];
 hidden.Lugs=hidden.Lugs.filter(id=>!['Pin','Lock','Bracket'].includes(id));
 presets.Slides=[[195,120,-470],51,245,0,''];
 presets.Remove=[[140,140,530],111,360,0,''];
 hidden.Remove=['Lead','Board','Battery','Radar'];
 presets.Joints=[[500,100,-152],86,54,10,''];
 hidden.Joints=Object.keys(labels).filter(id=>id!=='Solar');
 hidden.Slides=['Bracket','LoRa','WiFi','M8','Lead','Lock','Pin','Board','Battery','Radar'];
 presets.Solar=[[0,0,480],115,407,0,'Voltaic P105 · Bridge at left · Cable end outboard'];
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
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="panelSteps" role="group" aria-label="Fit P105" hidden><button>Frame</button><button>Frame locks</button><button>Edge rails</button><button>Slide panel</button><button>Secured</button></div>');
 el('#panelSteps').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{panelStep=i;apply();pose()});
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="trial" role="group" aria-label="Slide samples" hidden><button>Seated</button><button>No screws</button><button>Partway out</button></div>');
 el('#trial').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{trialStep=i;apply();pose()});
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="slide" role="group" aria-label="Solar attachment" hidden><button>Sockets</button><button>Slide in</button><button>Locked</button><button>Carrier</button></div>');
 tilt.insertAdjacentHTML('beforeend','<div id="heading" role="group" aria-label="Panel slope facing the bridge"><button>Left · M8</button><button>Away</button><button>Right · RF</button></div>');
 el('#heading').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{heading=(i-1)*Math.PI/2;apply()});
 el('#slide').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{slideStep=i;apply();pose()});
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="remove" role="group" aria-label="Remove solar assembly" hidden><button>Mounted</button><button>Unlocked</button><button>Withdrawn</button></div>');
 el('#remove').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{removeStep=i;apply();pose()});
 presets.Rim=[[335,286,405],39,258,0,'Bevelled cover · Recessed tree insert · Cable entries underneath'];
 presets.Entries=[[135,-520,0],14,212,9,'Four-entry floor · Solar in gold · Hide cable membranes to see the holes'];
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="entrySide" role="group" aria-label="Cable entry inspection" hidden><button>Underside</button><button>Inside</button></div>');
 el('#entrySide').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   insideEntries=Boolean(i);
   inputs.Lid.checked=!insideEntries;
   apply();pose();
 });
 presets.Wiring=[[65,560,25],32,220,0,'Floor inlet to J1 via the outer PCB edge · Show PCB in Parts to check the route'];

 presets.Lugs=[[-490,-145,120],21,163,0,''];
 labels.Radar='SEN0676 and locknut';
 labels.Body='Shell and mounting seat';
 presets.Section=[[0,0,480],25,139,1,'73 mm closed · 5 mm above pack · Lens projects 21.65 mm'];
 presets.Socket=[[145,130,240],13,115,2,'Trial seat · Factory radar above · Face seal in orange · Locknut below'];
 presets.Lens=[[135,-520,0],14,212,0,'Standard floor · Solar membrane in gold · Three solid drill pads · Factory lens'];
 presets.Ports=[[300,55,410],49.5,51,0,'M8 · 2.4 mm wall · 1 mm hex lip · Ø24 mm plug clearance'];
 presets.Open[4]='Main board and battery removed · Intact SEN0676 on the floor';
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="explode" role="group" aria-label="Exploded assembly" hidden><button>All parts</button><button>Enclosure</button><button>Solar mount</button></div>');
 el('#explode').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{explodeStep=i;apply();pose()});
 presets.Access=[[45,500,0],41,188,0,'Cable exits above PCB · M8 on the left · Battery removed'];
 hidden.Access=['Lid','Solar','Bracket','Battery','Pin','Lock','Gasket','Lead'];
 hidden.Lens=hidden.Lens.filter(id=>id!=='Radar');
 hidden.Wiring.push('Board','Battery');
}
// Display offsets in mm. Keep the factory radar, panel laminate and welded
// studs intact. Move the two stacks apart along the camera's horizontal axis.
function explode(p,id){
 const name=p.name, solar=id==='Solar';
 if((explodeStep===1&&solar)||(explodeStep===2&&!solar)||name.startsWith('Solar_Lead')){
   p.visible=false;
   return;
 }
 const offset=new T.Vector3();
 if(solar){
   const side=name.endsWith('M8')?1:-1;
   if(name.startsWith('Solar_Shoe'))offset.z=side*19;
   else if(name.startsWith('Solar_Stop'))offset.z=side*64;
   else if(name.startsWith('Solar_Anchor'))offset.set(0,0,side*64);
   else if(name==='Solar_Carrier')offset.y=112;
   else if(name==='Solar_Feet')offset.y=259;
   else if(name.startsWith('Solar_Support'))offset.y=189;
   else if(name==='Solar_BeamBolts')offset.y=344;
   else if(name==='Solar_P105Adapter')offset.y=286;
   else {
     // Spread the edge rails and their screws in the selected panel plane.
     const spread=name.startsWith('Solar_P105Bolt')?143:name.startsWith('Solar_P105Rail')?78:0;
     offset.z=spread*side;
     offset.applyAxisAngle(new T.Vector3(0,0,-1),T.MathUtils.degToRad(angle)).applyQuaternion(p.quaternion);
     offset.y+=460;
   }
 }else{
   if(id==='Bracket')offset.x=name.startsWith('Bracket_Nut')?-114:name.startsWith('Bracket_Strip')?-79:-162;
   if(id==='Pin')offset.set(-70,-57,0);
   if(id==='Lock')offset.set(-70,-93,0);
   if(id==='Entry')offset.y=-64;
   if(id==='Radar')offset.y=name==='Radar_Nut'?-62:name==='Radar_FaceSeal'?112:147;
   if(id==='M8')offset.z=77;
   if(id==='WiFi'||id==='LoRa')offset.z=name.endsWith('Whip')?-139:-75;
   if(id==='Board')offset.y=184;
   if(id==='Battery')offset.y=name==='Battery_base'?227:name==='Battery_frame'?301:263;
   if(id==='Gasket')offset.y=345;
   if(id==='Lid')offset.y=name==='Lid_Cover'?400:-103;
   if(id==='Inlay')offset.y=490;
 }
 if(!explodeStep)offset.addScaledVector(new T.Vector3(.864,0,-.505),solar?233:-202);
 p.position.addScaledVector(offset,.001);
}
function lift(id,name){
 if(view==='Fasteners'&&id==='Lid'&&name!=='Lid_Cover')return -.033;
 if(compact&&view==='Exploded')return 0;
 if(compact&&id==='Radar'){
   if(view==='Socket')return name==='Radar_Nut'?-.015:name==='Radar_FaceSeal'?.006:.020;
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
 const width={PrintBracket:259,PrintExploded:325,PrintBolt:109,PrintThread:73,PrintPlate:305,PrintSnap:24,RAK:355,RAKSolar:352,RAKBelow:370,RAKLift:390,RAKCage:295,RAKParts:425,P105:panelStep===4?350:panelStep===1?265:400,Remove:removeStep===2?510:380,Bracket:compact&&bracketStep!==2?245:v,Clamp:clampStep?v:268,Access:279,Lugs:compact&&[1,2].includes(keeperStep)?v:246,Entries:215,Tracks:86,Exploded:compact?[970,560,525][explodeStep]:320,Section:compact?204:182,Slides:290}[view]||v;
 // Reserve space for the controls below the model, including wrapped panel buttons.
 const inset=compact&&['PrintThread','Solar','P105','Assembled','Lift','Exploded','Slides','Remove','Joints','Lid','Antennas','Lugs','Clamp','Bracket','Entries'].includes(view)
   ?Math.min(.52*h,(w<=620?165:view==='Assembled'?44:96)):0;
 const half=Math.max(v*h/(h-inset),width*h/w)*.5;
 // Match the two projections at the orbit target, including on narrow screens.
 if(camera.isPerspectiveCamera){
   if(compact)camera.near=Math.max(.25,distance/45);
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
 if(kitTabs[view]){
   controls.target.set(0,z,({PrintBracket:25,PrintExploded:70,PrintPlate:14})[view]||0);
   camera.position.set(...dir);
 }else if(rakTabs[view]){
   controls.target.set(view==='RAKCage'?-16:-28,z,view==='RAKCage'?0:-17);
   camera.position.set(...dir);
 }else if(compact&&view==='Exploded'){
   controls.target.set(0,[318,234,366][explodeStep],0);
   camera.position.set(...dir);
 }else if(compact&&view==='Bracket'){
   controls.target.set(...(bracketStep===2?[-84,z,0]:[-90,z,13]));
   camera.position.set(...(bracketStep===2?[5,0,480]:dir));
 }else if(view==='Entries'&&insideEntries){
   controls.target.set(-9,25,0);
   camera.position.set(1,500,0);
 }else if(view==='Clamp'){
   controls.target.set(...(clampStep?[-78,30,40]:[-51,z,0]));
   camera.position.set(...(clampStep?[0,0,400]:dir));
 }else if(compact&&view==='Lugs'){
   const close=keeperStep===1||keeperStep===2;
   controls.target.set(close?-82:-54,close?(keeperStep===1?-6:7):z,close?77:0);
   camera.position.set(...(close?[-400,keeperStep===1?120:390,210]:dir));
 }else if(view==='P105'){
   const pitch=T.MathUtils.degToRad(angle);
   controls.target.set([38,0,18,53,18][panelStep],0,panelStep===0&&heading?35:0);
   controls.target.applyAxisAngle(new T.Vector3(0,0,-1),pitch).applyQuaternion(panelPose().rotation);
   controls.target.y+=panelHeight(pitch);
   camera.position.set(...(panelStep===1?[265,370,414]:panelStep===2?[290,425,235]:panelStep===0?[-230,-425,255]:dir));
 }else if(view==='Joints'){
   controls.target.set(0,z,0);
   camera.position.set(...(trialStep===2?[320,195,370]:dir));
 }else if(view==='Slides'){
   controls.target.set(...(slideStep===0?[0,38,65]:slideStep===1?[0,55,0]:[-15,z,45]));
   camera.position.set(...(slideStep===0?[145,87,535]:slideStep===1?[0,610,60]:dir));
 }else if(view==='Remove'){
   controls.target.set(removeStep===2?78:0,z,0);
   camera.position.set(...dir);
 }else if(view==='Ports'){
   controls.target.set(radioEnd?(compact?3.875:0):-20,z,(radioEnd?-1:1)*(compact?79:78));
   camera.position.set(...(radioEnd?[90,32,-460]:dir));
 }else{
   controls.target.set(view==='Bracket'?-81:view==='Lugs'?-25:view==='Lid'?-23:compact&&view==='Section'?-24:0,view==='Seal'&&raised?3:z,0);
   camera.position.set(...dir);
 }
 // Longer working distance for details cut from the full enclosure.
 const minimum={PrintBracket:425,PrintExploded:505,PrintPlate:470,PrintBolt:165,PrintThread:115,Ports:150,Section:340,Entries:360,Access:350,Exploded:1800,Bracket:410};
 distance=Math.max(presets[view][2]*1.75,minimum[view]||0);
 controls.minDistance=distance/controls.maxZoom;
 controls.maxDistance=distance/controls.minZoom;
 camera.position.setLength(distance).add(controls.target);
 controls.update();resize();
}
function apply(){
 const joint=view==='Seal';
 detailLight.visible=(compact&&['Bracket','Entries','Lens'].includes(view))||view==='Ports'||view==='Lugs'||view==='Clamp';
 if(view==='Bracket')detailLight.position.set(50,200,380);
 else if(view==='Lugs')detailLight.position.set(-310,115,-200);
 else if(view==='Entries'&&insideEntries)detailLight.position.set(70,480,90);
 else if(view==='Entries'||view==='Lens')detailLight.position.set(190,-370,225);
 else detailLight.position.set(270,240,radioEnd?-145:145);
 el('#ports').hidden=view!=='Ports';
 el('#ports').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(radioEnd===Boolean(i))));
 if(compact){
   el('#travel').hidden=view!=='PrintThread';
   const turns=Number(el('#turns').value);
   el('#travel output').textContent=turns.toFixed(2)+' · '+(turns*1.5).toFixed(2)+' mm';
   el('#turns').setAttribute('aria-valuetext',turns.toFixed(2)+' turns, '+(turns*1.5).toFixed(2)+' millimetres');
   el('#entrySide').hidden=view!=='Entries';
   el('#entrySide').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(insideEntries===Boolean(i))));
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
 const solar=inputs.Solar.checked && !presets[view][3] && view!=='Slides' && !(compact&&view==='Exploded'&&explodeStep===1);
 if(compact){
   el('#keeper').hidden=view!=='Lugs';
   el('#keeper').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===keeperStep)));
   presets.Lugs[2]=[173,82,38,173][keeperStep];
   presets.Lugs[4]=['Ø6 × 150 mm under head · Both lower studs captured · Plate hidden',
     'M8 end · ABUS 165/20 trial fit · Ø3 mm shackle through the pin',
     'Ø3.5 mm cross-hole · Centre 7 mm from tip',
     'Two Ø7 mm bores · 14 mm wide eyes'][keeperStep];
   el('#panelSteps').hidden=view!=='P105';
   el('#panelSteps').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(panelStep===i)));
   presets.P105[2]=[355,254,400,390,345][panelStep];
   presets.P105[4]=['Two 78 mm dovetails · Slide the empty frame onto both supports',
     'Two recessed M3 × 16 screws · 2 mm of material behind each blind pilot',
     'Fit two identical rails over the long edges · Turn one end for end',
     'Slide the panel and rails together towards the bridge · Guide the lead clear',
     'One M3 release screw on each side · Slide the panel out with both rails'][panelStep];
   el('#trial').hidden=view!=='Joints';
   el('#trial').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===trialStep)));
   presets.Joints[2]=trialStep===2?85:54;
   presets.Joints[4]=['32 mm samples · 1.5 mm floor under the vertical lock socket','Shoe lip captures the carrier · Dovetail captures the foot','Screws removed · The two joints slide along the rails'][trialStep];
   el('#explode').hidden=view!=='Exploded';
   el('#explode').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(explodeStep===i)));
   presets.Exploded[2]=[933,799,862][explodeStep];
   presets.Exploded[4]=['Enclosure and solar mount · Select a group for a closer view',
     'Factory radar stays intact · Fit the locknut from below',
     'From the shoes to the panel · Gold screws above the frame lock it to the supports'][explodeStep];
   el('#remove').hidden=view!=='Remove';
   el('#remove').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(removeStep===i)));
   presets.Remove[4]=['Support the assembly and disconnect the solar lead','Remove both M3 × 18 carrier screws · Leave the two shoes locked','Slide 150 mm away from the bridge · Panel, frame, supports and carrier together'][removeStep];
   el('#slide').hidden=view!=='Slides';
   el('#slide').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(slideStep===i)));
   el('#heading').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(heading===(i-1)*Math.PI/2)));
   presets.Slides[2]=slideStep===0?184:245;
   presets.Slides[4]=['Four sockets on the straight walls · Centres 76 mm apart','Slide 8.25 mm · Antenna shoe towards bridge · M8 shoe away','One M3 lock per end · Keys carry uplift','Matching 88 mm rails · 6 mm shelf · 3 mm clearance above lid'][slideStep];
 }
 el('#tilt').hidden=!solar || view==='Lid' || view==='P105' || view==='Remove' || (compact&&view==='Exploded');
 el('#caption').textContent=joint&&raised?'4 mm hollow tube · 5.4 × 3.2 mm groove · 0.8 mm proud':(solar?angle+'° · '+(compact?(heading<0?'Towards M8':heading>0?'Towards antennas':'Away from bridge')+' · ':''):'')+presets[view][4];
 if(insideEntries)el('#caption').textContent='Four Ø25 mm recesses · 4.55 mm minimum gap to the PCB post feet';
 if(view==='Ports'&&radioEnd)el('#caption').textContent=compact?'LoRa & Wi-Fi · Ø6.5 mm bores · 13 mm hexes · 2.4 mm wall · 1 mm lips':'LoRa & Wi-Fi · Ø6.5 mm trial bores · 13 mm fittings across corners';
 for(const b of el('#tilt').querySelectorAll(':scope > button'))b.setAttribute('aria-pressed',String(parseInt(b.textContent)===angle));
 el('#download').href=view==='Entries'?entryUrl:view==='Joints'?trialUrl:panelUrl();
 el('#download').download=(compact?'MarikoNode-73-':'MarikoNode-')+(view==='Entries'?'entries':view==='Joints'?'joints':angle+(heading<0?'-m8':heading>0?'-antenna':''))+'.glb';
 if(compact&&view==='Bracket'){
   el('#download').href=bracketUrl;
   el('#download').download='MarikoNode-73-bracket.glb';
 }
 if(kitTabs[view]){
   el('#download').href=view==='PrintSnap'?snapUrl:kitUrl;
   el('#download').download=view==='PrintSnap'?'MarikoNode-73-bracket-snap.glb':'MarikoNode-73-bracket-fit.glb';
 }
 if(rakTabs[view]){
   el('#download').href=rakUrl;
   el('#download').download='MarikoNode-73-rak.glb';
 }
 if(view==='Clamp'){
   el('#download').href=clampUrls[clampStep];
   el('#download').download='MarikoNode-73-'+['clamp','released-section','clamped-section'][clampStep]+'.glb';
 }
 models.forEach((m,i)=>{m.visible=i===section || (free && i===7);if(!m.visible)return;
 m.traverse(p=>{if(!p.isMesh)return;const id=p.name.split('_')[0];
 p.visible=inputs[id].checked && (id!=='Inlay'||inputs.Lid.checked) && !(free && p.name==='Gasket_Closed');p.position.y=p.userData.y+lift(id,p.name);
 if(compact){
   if(kitTabs[view]){placePrintPart(p,id);return}
   // The captive strips stay with the plate during removal. Reset each
   // transform when changing views so the fitted position is repeatable.
   const nut=p.name.startsWith('Bracket_Nut');
   p.position.x=p.position.z=0;
   if(view==='RAKParts'){
     if(['Box','Radar','M8','LoRa'].includes(id))p.position.y+=.098;
     if(id==='Bolts')p.position.y-=.058;
     if(id==='Bracket')p.position.x=-.076;
   }
   if(view==='RAKLift'){
     if(id!=='Bracket'){p.position.y+=.09;p.position.x=-.0008}
     else if(nut||p.name.startsWith('Bracket_Strip'))p.position.x=-.0015;
   }
   if(view==='Lift'){
     if(id!=='Bracket')p.position.x=-.0008;
     else if(nut||p.name.startsWith('Bracket_Strip'))p.position.x=-.0015;
   }
   if(view==='Bracket'&&bracketStep===0&&nut)p.position.x=-.015;
 }
 if(compact && (view==='Lugs'||(view==='Clamp'&&!clampStep)) && p.name==='Bracket_Plate')p.visible=false;
 if(compact && id==='Solar'){
   if(view==='P105'&&!/^Solar_(P105|BeamBolts|Support)/.test(p.name))p.visible=false;
   if(view==='P105'&&panelStep===0&&p.name==='Solar_BeamBolts')p.visible=false;
   if(view==='P105'&&panelStep===1&&p.name.startsWith('Solar_P105')&&p.name!=='Solar_P105Adapter')p.visible=false;
   if(view==='P105'&&panelStep===2&&!p.name.startsWith('Solar_P105'))p.visible=false;
   if(view==='Joints'){
     if(/Trial(Top|Side)$/.test(p.name))p.visible=p.visible&&trialStep===0;
     p.position.x=trialStep===2?(p.name.endsWith('Foot') ? .019 : p.name.endsWith('Shoe')?-.019:0):0;
   }
   if(rotating.test(p.name))p.rotation.y=heading;
   if(p.name.startsWith('Solar_Lead'))p.visible=p.visible&&p.name===leadName();
   if(p.name.startsWith('Solar_P105')){
     const {rotation,move}=panelPose();
     p.quaternion.copy(rotation);
     p.position.copy(move);p.position.y+=lift(id,p.name);
     if(view==='Lift')p.position.x-=.0008;
     if(view==='P105'&&panelStep<4&&panelStep!==1){
       const frame=p.name==='Solar_P105Adapter';
       if(p.name.startsWith('Solar_P105Bolt') || (panelStep===0&&!frame) || (panelStep===2&&frame))p.visible=false;
       const slide=panelStep===0 ? .069 : panelStep===3&&!frame ? .078 : 0;
       const spread=panelStep===2 ? (p.name.endsWith('RailRF') ? -.028 : p.name.endsWith('RailM8') ? .028 : 0) : 0;
       const offset=panelStep===0&&heading ? new T.Vector3(0,0,slide) : new T.Vector3(slide,0,spread);
       offset.applyAxisAngle(new T.Vector3(0,0,-1),T.MathUtils.degToRad(angle)).applyQuaternion(rotation);
       p.position.add(offset);
     }
   }
   if(p.name.startsWith('Solar_Shoe'))p.position.x=view==='Slides'&&slideStep===1 ? (p.name.endsWith('M8')?-.00825:.00825) : 0;
   if(view==='Remove'){
     if(p.name.startsWith('Solar_Lead')||(removeStep>0&&p.name.startsWith('Solar_Anchor')))p.visible=false;
     if(removeStep===2&&!/^Solar_(Shoe|Stop)/.test(p.name))p.position.x+=.15;
   }
   if(view==='Slides'){
     const stage=p.name.startsWith('Solar_Shoe')?1:p.name.startsWith('Solar_Stop')?2:
       p.name==='Solar_Carrier'||p.name.startsWith('Solar_Anchor')?3:4;
     p.visible=p.visible&&slideStep>=stage;
   }
 }
   if(compact&&view==='Exploded')explode(p,id);
 });});paint();
}
function select(k,inside=false){
 view=k;
 insideEntries=compact&&k==='Entries'&&inside;
 if(compact&&k==='P105')panelStep=inside?1:4;
 if(compact&&k==='Exploded')explodeStep=inside?2:0;
 if(compact&&k==='Slides')slideStep=inside?0:3;
 if(compact&&k==='Remove')removeStep=2;
 if(compact&&k==='Lugs')keeperStep=0;
 if(compact&&k==='Bracket')bracketStep=0;
 for(const [id,b] of Object.entries(buttons))b.setAttribute('aria-pressed',String(id===k));
 const available={
   Entries:['Body','Entry','Lid','Inlay'],Tracks:['Body','Bracket'],Seal:['Body','Lid','Gasket'],
   Socket:['Body','Radar'],Lens:['Body','Radar'],Joints:['Solar'],
   Section:['Body','Lid','Inlay','Gasket','Radar','Battery','Board',...(compact?['Bracket']:[])],
   Clamp:['Body','Bracket','Pin','Lock']
 };
 if(compact){
   const rak=Boolean(rakTabs[k]),kit=Boolean(kitTabs[k]);
   if(kit){
     available[k]=kitPair.includes(k)?['Studs','Nuts']:k==='PrintPlate'?['Plate','Ends','Studs']:Object.keys(kitLabels);
     if(k==='PrintSnap')available[k]=['Plate','Studs'];
     hidden[k]=Object.keys(kitLabels).filter(id=>!available[k].includes(id));
   }
   document.documentElement.classList.toggle('kit',kit);
   if(rak)available[k]=Object.keys(rakLabels);
   document.documentElement.classList.toggle('rak',rak);
   document.querySelectorAll('#cases button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===(kit?2:rak?1:0))));
   el('h1 span').textContent=kit?'Bracket fit test':rak?'RAK Unify · 150 × 100 × 45':caseTitle;
   el('footer span').textContent=kit?'Bench fit only · Print at 100% · Keep plastic hardware off the bridge.':rak?'RAK, fittings and radar shown for fit · Radar projection is illustrative.':caseNote;
   available.Fasteners=['Lid','Gasket'];
   available.Bracket=['Bracket'];
   available.P105=['Solar'];
   available.Entries.push('Radar');
   available.Lens.push('Entry');
 }
 for(const [key,input] of Object.entries(inputs)){
   input.checked=!hidden[k].includes(key) && (key!=='Lead'||!['Open','Exploded','Rim'].includes(k));
   input.parentNode.lastChild.textContent=(k==='PrintSnap'?{Plate:'Socket section',Studs:'Bolt section'}[key]:kitTabs[k]?kitLabels[key]:rakTabs[k]?rakLabels[key]:labels[key])||'';
   input.parentNode.style.display=(available[k]?!available[k].includes(key):!labels[key])?'none':'';
 }
 if(insideEntries)inputs.Lid.checked=false;
 apply();pose();
}
const caseTitle=el('h1 span').textContent;
const caseNote=el('footer span').textContent;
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
 // The 0.02 mm STEP cell faces sit almost flush with the laminate.
 if(p.name==='Solar_P105Cells')Object.assign(p.material,{polygonOffset:true,polygonOffsetFactor:-.1,polygonOffsetUnits:-4});
 if(p.geometry.index)p.geometry=p.geometry.toNonIndexed();p.geometry.computeVertexNormals();
 if(!p.material.userData.converted){p.material.color.convertSRGBToLinear();p.material.userData.converted=true}p.userData.y=p.position.y;
 });scene.add(m);return m;}));
 if(compact){
   const nav=el('nav');
   nav.id='caseViews';
   nav.insertAdjacentHTML('beforebegin','<div id="cases" role="group" aria-label="Model"><button>73 mm case</button><button>RAK holder</button><button>Printed bracket</button></div>');
   nav.insertAdjacentHTML('afterend','<nav id="rakViews" aria-label="RAK views"></nav><nav id="kitViews" aria-label="Printed bracket views"></nav>');
   el('#cases').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>select(['Assembled','RAK','PrintBracket'][i]));
 }
 for(const [k,t] of Object.entries(compact?{...kitLabels,...rakLabels,...labels}:labels)){const l=document.createElement('label'),i=document.createElement('input');i.type='checkbox';inputs[k]=i;i.onchange=apply;l.append(i,t);el('details').append(l);}
 for(const k in presets){const b=document.createElement('button');b.textContent=kitTabs[k]||rakTabs[k]||k;b.onclick=()=>select(k);el(kitTabs[k]?'#kitViews':rakTabs[k]?'#rakViews':'nav').append(b);buttons[k]=b;}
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
 if(compact){buttons.Solar.after(buttons.P105,buttons.Slides,buttons.Remove,buttons.Joints);buttons.Lugs.after(buttons.Clamp);buttons.Lid.after(buttons.Fasteners)}
 const start=location.hash.slice(1);
 radioEnd=compact && start==='RadioPorts';
 if(compact&&start==='EntryClearance')select('Entries',true);
 else if(compact&&start==='Sockets')select('Slides',true);
 else if(compact&&start==='SolarExploded')select('Exploded',true);
 else if(compact&&start==='FrameLocks')select('P105',true);
 else select(radioEnd?'Ports':Object.hasOwn(presets,start)?start:view);
 el('#msg').remove();new ResizeObserver(resize).observe(el('main'));
}
init().catch(e=>{console.error(e);el('#msg').textContent='3D preview needs WebGL 2. Use Download GLB to open the model in a 3D viewer.'});
