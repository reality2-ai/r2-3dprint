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
const clampModels=[11,12,13,28]; // The B14 shell shares both cutaways.
const clampUrls=clampModels.map(i=>glbs[i]).map(g=>URL.createObjectURL(new Blob([g],{type:'model/gltf-binary'})));
const bracketUrl=glbs[14]&&URL.createObjectURL(new Blob([glbs[14]],{type:'model/gltf-binary'}));
const glandUrl=glbs[18]&&URL.createObjectURL(new Blob([glbs[18]],{type:'model/gltf-binary'}));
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
let useB14=false, service='usbc';
const serviceNames={usbc:'USB-C',m8:'M8 adapter',blank:'USB blank'};
const usbDetail=()=>useB14&&view==='USBC';
const insertGroups=['RadioBlank','Blank','Insert','Fitting'];
// The screen and the GLB download must use exactly the same alternatives.
// Apply only to the combined case and section, never the RAK or study kits.
function installed(name){
 const id=name.split('_')[0];
 if(name==='Body_B14' || name==='Body_Shell')return (name==='Body_B14')===useB14;
 if(usbDetail())return ['USB','Cap','Body','Lid'].includes(id)&&(id!=='Cap'||inputs.Cap.checked);
 if(id==='Board')return name.startsWith('Board_B14')===useB14;
 if(useB14&&view==='R16')return id==='Body';
 if(insertGroups.includes(id)){
   if(!useB14)return false;
   if(id==='Insert')return service===(name==='Insert_Blank'?'blank':'m8');
   return id!=='Fitting'||service==='m8';
 }
 if(!useB14)return true;
 if(id==='USB'||id==='Cap')return service==='usbc';
 return name!=='Gasket_Pod'&&!e2Only.has(id);
}
function modelUrl(){
 if(!compact)return urls[angle];
 const panelOnly=view==='Solar';
 const b14=view==='B14';
 const key=b14?'b14-'+insertStep:(useB14?'b14-'+service+'-'+(usbDetail()?'usb-'+inputs.Cap.checked:view==='R16'):'e2')+':'+angle+'-'+heading+(panelOnly?'-solar':'');
 if(!exportsByPose.has(key)){
   const src=glbs[b14?insertModel:assemblies[angle]], words=new Uint32Array(src,0,5);
   const sceneJSON=JSON.parse(new TextDecoder().decode(new Uint8Array(src,20,words[3])));
   const {rotation,move}=panelPose();
   sceneJSON.scenes[0].nodes=sceneJSON.scenes[0].nodes.filter(i=>{
     const node=sceneJSON.nodes[i];
     if(b14){
       const dz=insertOffset(node.name);
       if(dz===null)return false;
       if(dz)node.translation=[0,0,dz];
       return true;
     }
     if(!installed(node.name))return false;
     if(panelOnly&&(!node.name.startsWith('Solar_')||/^Solar_(Lead|Inline)/.test(node.name)))return false;
     if(rotating.test(node.name))node.rotation=[0,Math.sin(heading/2),0,Math.cos(heading/2)];
     if(node.name.startsWith('Solar_P105')){
       node.rotation=rotation.toArray();node.translation=move.toArray();
     }
     return !node.name.startsWith('Solar_Lead')||node.name===leadName();
   });
   // These exports have one mesh per root and no child hierarchy.
   const roots=sceneJSON.scenes[0];
   sceneJSON.nodes=roots.nodes.map(i=>sceneJSON.nodes[i]);
   sceneJSON.meshes=sceneJSON.nodes.map(node=>sceneJSON.meshes[node.mesh]);
   roots.nodes=sceneJSON.nodes.map((node,i)=>node.mesh=i);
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
let insideEntries=false, glandDetail=false;
// The RAK enclosure and the 73 mm case share one plate and clamp assembly.
const rakUrl=glbs[15]&&URL.createObjectURL(new Blob([glbs[15]],{type:'model/gltf-binary'}));
const podTabs={Mount:'A2 mount',Pod:'Bridge link',Connectors:'Connectors',USBC:'USB-C',PodOpen:'Open pod',Sensors:'Accelerometers',Disconnect:'Removal',J10:'J10 underside'};
const podUrl=glbs[21]&&URL.createObjectURL(new Blob([glbs[21]],{type:'model/gltf-binary'}));
const podLabels={Hood:'Recessed cap',Pod:'ASA sleeve',Gasket:'Cap gasket',Lugs:'Four mounting screws',CapFix:'Cap screws',Keys:'Edge keys',Sensor:'A2 PCB',Wires:'Eight conductors',ADXL355:'ADXL355',LIS2DW12:'LIS2DW12',PodPort:'Pod gland',MainPort:'Case socket',Jumper:'Sensor lead',USB:'USB-C service',Cap:'USB cap',Tail:'J10 lead',Bracket:'208 mm plate & clamps',Pin:'Keeper',Lock:'Lock',WiFi:'Wi-Fi',LoRa:'LoRa',Lid:'Cover',Inlay:'Tree insert'};
const sensorParts=['Sensor','ADXL355','LIS2DW12'];
const fixedPod=['Pod','Gasket','Hood',...sensorParts,'PodPort','Wires','Lugs','Keys','CapFix'];
const e2Only=new Set([...fixedPod.filter(id=>id!=='Gasket'),'Battery','WiFi','Jumper','Tail','MainPort','RadarWire','Lead']);
const podTargets={Mount:[-85,0],Pod:[-25,43],Connectors:[-32,86],USBC:[16,83],PodOpen:[-93,0],Sensors:[-95,0],Disconnect:[-24,44],J10:[0,52],J15:[-35,33]};
let podClosed=false,removalStep=0,socketEnd=0;
const tags=[];
function setupPod(){
 presets.Mount=[[540,98,114],9,152,21,'A2 · 44.8 × 60.5 mm including lugs · Four M3 × 10 screws into the 208 mm steel plate'];
 presets.Pod=[[465,-100,347],-8,328,21,'A2 behind the case · Unplug on the service end · No Ethernet or PoE'];
 const socketViews=[
   [[1,79],[[105,80,520],23,123,21,'Service end · Sensor link on the left · Capped USB-C on the right']],
   [[-18.5,81],[[62,25,530],18.5,59,21,'Amphenol LTW 8P8C · Sensor wiring only · No Ethernet or PoE']],
   [[-94,0],[[235,-215,185],-1,70,21,'Pod end · Rounded PG7 seat · Captive cable below the keeper']]
 ];
 function focusSocket(i){
   socketEnd=i;
   [podTargets.Connectors,presets.Connectors]=socketViews[i];
 }
 focusSocket(0);
 presets.USBC=[[110,65,490],19,63,21,'Entaniya CA158 · Ø15.8 mm D cutout · 15 mm across flat to edge · Cap and nut illustrative'];
 presets.PodOpen=[[540,68,35],16,122,26,''];
 presets.Sensors=[[510,0,0],31.6,40,21,'A2 · 28 × 28 mm · U1 ADXL355 measures vibration · U2 LIS2DW12 detects motion'];
 presets.J10=[[190,-520,105],32,106,21,'J10 · Rear socket faces +X · Attach the sensor lead before seating the board'];
 presets.Disconnect=[[470,75,240],8,381,21,''];
 const all=Object.keys({...studyLabels,...podLabels});
 for(const k of Object.keys(podTabs)){
   const show=k==='Mount'?[...fixedPod,'Bracket','Pin','Lock']:k==='J10'?['Board','MainPort','Tail']:k==='Sensors'?sensorParts:k==='PodOpen'?fixedPod:k==='USBC'?['Body','USB','Cap','Lid','MainPort']:all;
   hidden[k]=all.filter(id=>!show.includes(id)||id==='Legacy'||(['Connectors','USBC'].includes(k)&&(id==='Jumper'||(k==='USBC'&&id==='Cap')))||(['Pod','Disconnect','Connectors'].includes(k)&&['LoRa','WiFi'].includes(id)));
 }
 el('main').insertAdjacentHTML('beforeend','<div class="choice" id="podCover" hidden><button>Cutaway</button><button>Closed</button></div><div class="choice" id="unplug" hidden><button>Connected</button><button>Unplug</button><button>Lift case</button></div><div class="choice" id="socketEnds" hidden><button>Service end</button><button>Case socket</button><button>Pod end</button></div><div class="choice" id="usbCap" hidden><button>Open</button><button>Capped</button></div>');
 el('#socketEnds').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{focusSocket(i);apply();pose()});
 el('#podCover').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{podClosed=!!i;apply()});
 el('#unplug').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{removalStep=i;apply()});
 el('#usbCap').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{inputs.Cap.checked=!!i;apply()});
 for(const [name,x,y,z,side] of [['ADXL355',-93.19,33.6,-4,'right'],['LIS2DW12',-94.81,35.5,6.1,'left']]){
   const tag=document.createElement('div');
   tag.className='sensorTag '+side;tag.textContent=name;tag.hidden=true;
   el('main').append(tag);tags.push({tag,name,anchor:new T.Vector3(x,y,z)});
 }
}
function labelSensors(){
 for(const {tag,name,anchor} of tags){
   tag.hidden=view!=='Sensors'||!inputs[name].checked||camera.position.x<=anchor.x;
   if(tag.hidden)continue;
   const v=anchor.clone().project(camera);
   tag.style.left=(v.x+1)*50+'%';tag.style.top=(1-v.y)*50+'%';
   tag.hidden=Math.abs(v.x)>1||Math.abs(v.y)>1;
 }
}
function placePodPart(p,id){
 if(view==='PodOpen'){
   p.position.set(0,0,0);
   if(!fixedPod.includes(id))p.visible=false;
   return;
 }
 const loose=(view==='Disconnect'&&removalStep>0)||view==='Lift';
 // Withdraw along the port axis. Carry the free end of the flexible
 // cable with the plug and leave the strain relief at the pod fixed.
 if(p.name==='Jumper_Cable'){
   if(!p.userData.connected)p.userData.connected=p.geometry.attributes.position.clone();
   if(loose!==p.userData.unplugged){
     const rest=p.userData.connected,pos=p.geometry.attributes.position;
     for(let j=0;j<pos.count;j++){
       const blend=T.MathUtils.smoothstep(rest.getX(j),-.092,-.022);
       pos.setZ(j,rest.getZ(j)+(loose ? .034*blend : 0));
     }
     pos.needsUpdate=true;p.geometry.computeVertexNormals();p.geometry.computeBoundingSphere();
     p.userData.unplugged=loose;
   }
 }
 if(id==='Jumper'&&p.name!=='Jumper_Cable')p.position.z=loose ? .034 : 0;
 if(view==='Disconnect'){
   if(removalStep===2){
     if(id==='Pin'||id==='Lock')p.visible=false;
     if(/^Bracket_(Strip|Nut)/.test(p.name))p.position.x=-.0015;
     if(![...fixedPod,'Bracket','Jumper'].includes(id)&&(id!=='Tail'||p.name.startsWith('Tail_Main'))){
       p.position.y+=.105;p.position.x=-.0008;
     }
   }
 }
 if(view!=='Disconnect'||removalStep!==2)p.position.x=0;
}
const solarGlandUrl=glbs[23]&&URL.createObjectURL(new Blob([glbs[23]],{type:'model/gltf-binary'}));
let pvStep=0;
const terminalViews=[
 [[-165,240,-315],47.7,23,19,'J18 · Fixed Phoenix 1727010 · Red PV+ to pin 2 · Black GND to pin 1'],
 [[0,112,-415],46.4,17,19,'View from the antenna edge · Insert the bare wires horizontally · Tighten from above'],
 [[0,440,0.1],47,21,19,'Component side · J18 at top · Left screw 2 PV+ · Right screw 1 GND']
];
// The inserts share one GLB. Only the selected combination is displayed or exported.
const insertModel=27;
let insertStep=6;
const insertViews=[
 ['Blanks','blanks',[70,50,480],74,'B14 · RJ45 blank on the left · USB blank on the right'],
 ['M8 insert','adapter',[70,50,480],74,'B14 · RJ45 blank and USB-to-M8 adapter · Ø8.4 mm bore with hex seat'],
 ['With M8','fitted',[70,50,480],74,'B14 · Trial five-pin M8 · Check the nut, seal and thread reach'],
 ['Exploded','exploded',[265,390,285],94,'Service end cutaway · Fit both inserts from outside · Nut on the inside'],
 ['Grooves','grooves',[-85,180,-460],48,'Red shows the sealant path · Apply a continuous bead under each flange before fitting'],
 ['Wi-Fi blank','wifi',[35,85,-450],62,'B14 · Close the Wi-Fi seat on the right · Leave the left opening for LoRa'],
 ['USB-C fitted','usbc',[70,50,480],74,'B14 · RJ45 blank and USB-C · Print the Wi-Fi blank for the other end']
];
function insertOffset(name){
 const apart=insertStep===3, grooves=insertStep===4;
 if(name==='RadioBlank_WiFi')return apart||grooves?null:0;
 if(name.startsWith('USB_'))return insertStep>=5?0:null;
 if(name.startsWith('Cap_'))return insertStep===5?0:null;
 if(insertStep>=5&&name.startsWith('Insert_'))return null;
 if(name==='Blank_RJ45'||name==='Insert_Adapter'||name==='Insert_Blank'){
   if((name==='Insert_Blank'&&insertStep!==0)||(name==='Insert_Adapter'&&insertStep===0))return null;
   return apart ? .016 : 0;
 }
 if(name.startsWith('Fitting_')){
   if(apart)return name==='Fitting_Nut' ? -.017 : .038;
   return insertStep===2?0:null;
 }
 if(name.startsWith('Bead_'))return grooves?0:null;
 if(name==='Body_Section')return apart?0:null;
 return apart||grooves?null:0;
}
const insertLabels={RadioBlank:'Wi-Fi blank',Bead:'Sealant path',Blank:'RJ45 blank',Insert:'USB insert',Fitting:'M8 fitting'};
const studyTabs={...podTabs,B14:'Retrofit blanks',SlidePod:'ASA pod',R16:'Board fit',J15:'J15 relief',R16Outline:'Compare outlines',R16Gap:'Corner gap',J18:'J18 screws',SolarGland:'Solar gland',PVRoute:'Cable route',Edge:'Radar wires'};
const cutPodUrl=glbs[26]&&URL.createObjectURL(new Blob([glbs[26]],{type:'model/gltf-binary'}));
const sleeveUrl=glbs[25]&&URL.createObjectURL(new Blob([glbs[25]],{type:'model/gltf-binary'}));
const sleeveViews=[
 [[525,15,155],12,124,25,'One-piece ASA sleeve · Four M3 × 10 mounting screws · Two M3 × 10 cap screws'],
 [[485,103,120],12,153,25,'208 mm bridge plate · Four M3 taps for the pod · Centre bores unused'],
 [[470,-145,180],19,115,25,'Insert the A2 from below with the board raised 0.8 mm over the two locating bumps'],
 [[435,-235,160],31,76,26,'Cutaway · Two 0.6 mm rises engage the leading Ø2.8 holes · Solid rear rails support the PCB'],
 [[490,50,95],21,101,26,'Cutaway · Seat the board and slide in both orange edge keys · Check for play'],
 [[355,-275,145],0,115,25,'Recessed cap · Yellow gasket inside the skirt · Both screw bores outside the seal']
];
let sleeveStep=0;
function placeSleeve(p,id){
 const plate=sleeveStep===1;
 if(['Bracket','Pin','Lock'].includes(id))p.visible=p.visible&&plate;
 if(id==='Wires')p.visible=p.visible&&[0,1,4].includes(sleeveStep);
 if(id==='PodPort'&&[4,5].includes(sleeveStep))p.visible=false;
 if(id==='Keys')p.visible=p.visible&&![2,3].includes(sleeveStep);
 if(sensorParts.includes(id)){
   if(sleeveStep===2){p.position.y-=.032;p.position.x=.0008}
   if(sleeveStep===3)p.visible=false;
 }
 if(['Hood','CapFix','Gasket','PodPort'].includes(id)){
   if(sleeveStep===2||sleeveStep===3)p.visible=false;
   if(sleeveStep===5)p.position.y-=id==='Gasket'?.011:id==='CapFix'?.035:.021;
 }
}
const studyLabels={...podLabels,RadarWire:'J6 radar leads',Board:'B16E2 board',Body:'Compact base',Radar:'Factory radar',Entry:'PG7 solar gland',Lead:'Solar wiring',Legacy:'B16E1 outline'};
const studyUrls=glbs.slice(19,21).map(g=>URL.createObjectURL(new Blob([g],{type:'model/gltf-binary'})));
const gapArrows=new T.Group();
function setupStudy(){
 setupPod();
 hidden.B14=[];
 const choices=document.createElement('div');
 choices.className='choice';choices.id='b14';choices.hidden=true;
 choices.setAttribute('role','group');choices.setAttribute('aria-label','B14 service inserts');
 el('main').append(choices);
 for(const [i,[title]] of insertViews.entries()){
   const button=document.createElement('button');
   button.textContent=title;
   button.onclick=()=>{insertStep=i;select('B14')};
   button.dataset.step=i;
   if(i===6)choices.prepend(button);else choices.append(button);
 }
 presets.B14=[];
 presets.SlidePod=sleeveViews[0];hidden.SlidePod=[];
 podTargets.SlidePod=[-94,0];
 el('main').insertAdjacentHTML('beforeend','<div class="choice" id="sleeve" role="group" aria-label="ASA pod assembly" hidden><button>Pod</button><button>Plate</button><button>Insert</button><button>Rails</button><button>Seated PCB</button><button>Cap</button></div>');
 el('#sleeve').querySelectorAll('button').forEach((btn,i)=>btn.onclick=()=>{sleeveStep=i;apply();pose()});
 presets.J15=[[-115,460,280],43,41,19,'J15 · 15 mm for an upward right-angle USB-C plug · Straight tail fit unverified'];
 presets.R16=[[115,655,115],49,205,19,'B16E2 · 87 × 137 mm · R16 corners · 75 × 97 mm post pattern'];
 presets.R16Outline=[[0,500,.01],42,170,20,'B16E1 in slate · Orange is B16E2 · Net gain ≈ 747 mm² · Same four post centres'];
 presets.R16Gap=[[0,500,.01],69,20,19,'0.974 mm minimum in plan · Bare board passing the rim · R8 and R12 interfere'];
 presets.J18=terminalViews[0];
 el('main').insertAdjacentHTML('beforeend','<div class="choice" id="pvTerminal" role="group" aria-label="J18 connection" hidden><button>Wired</button><button>Wire entries</button><button>Screw heads</button></div>');
 el('#pvTerminal').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{pvStep=i;apply();pose()});
 presets.SolarGland=[[260,-160,305],-8,70,23,'PG7 trial · Washer outside · Locknut inside · Check seal on Ø3.2 mm P105 cable'];
 hidden.SolarGland=[];
 presets.PVRoute=[[280,75,-450],25,220,19,'P105 cable through PG7 · Route up the right edge to J18 screw terminals'];
 hidden.R16=['Lead','Entry','Radar','Legacy'];
 hidden.R16Gap=hidden.R16;
 hidden.J15=[...hidden.R16,'Body'];
 hidden.R16Outline=[];
 hidden.J18=['Body','Radar','Entry','RadarWire'];
 presets.Edge=[[535,225,45],40,47,19,'J6 · Four trial Ø1.2 mm wires rise beside the board · Solar lead in orange · 7.1 mm side gap'];
 hidden.Edge=['Body'];
 hidden.PVRoute=['Body'];
 el('main').insertAdjacentHTML('beforeend','<div class="choice" id="pcbTravel" hidden><label for="boardLift">Lift</label><input type="range" id="boardLift" min="0" max="70" value="0" step="1"><output for="boardLift"></output><button>Seat</button></div>');
 el('#boardLift').oninput=apply;
 el('#pcbTravel button').onclick=()=>{el('#boardLift').value=0;apply()};
 // Normal from the +X, +Y corner arc to the nearest edge of the rim.
 // Arrow tips mark the projected surfaces at the top of the insertion path.
 const centre=new T.Vector3(27.5,69.96,-52.5);
 const direction=new T.Vector3(37.611299-27.5,0,52.5-66.13353).normalize();
 for(const sign of [1,-1]){
   const tip=centre.clone().addScaledVector(direction,sign===1?16:16.974);
   const arrow=new T.ArrowHelper(direction.clone().multiplyScalar(sign),tip.addScaledVector(direction,-4*sign),4,0xff9526,1.3,.85);
   gapArrows.add(arrow);
 }
 gapArrows.visible=false;
 scene.add(gapArrows);
}
const rakTabs={RAK:'Mounted',RAKSolar:'Solar lid',RAKBelow:'Underneath',RAKCage:'Holder only',RAKParts:'Exploded',RAKLift:'Lift off'};
const rakLabels={Body:'RAK holder',Box:'RAK box & solar lid',Bolts:'Eight M3 × 16 screws',Radar:'Radar envelope',M8:'M8 connector',LoRa:'LoRa antenna',Bracket:'Bridge bracket & clamps',Pin:'Keeper pin',Lock:'Padlock'};
const kitUrl=glbs[16]&&URL.createObjectURL(new Blob([glbs[16]],{type:'model/gltf-binary'}));
let fullPlate=true;
const fullUrl=glbs[24]&&URL.createObjectURL(new Blob([glbs[24]],{type:'model/gltf-binary'}));
const backUrl=glbs[22]&&URL.createObjectURL(new Blob([glbs[22]],{type:'model/gltf-binary'}));
const seatUrl=glbs[17]&&URL.createObjectURL(new Blob([glbs[17]],{type:'model/gltf-binary'}));
const kitTabs={PrintBracket:'Assembled',PrintExploded:'Exploded',PrintBolt:'Bolt & nut',PrintThread:'Thread travel',PrintPlate:'Screw into plate',PrintJam:'Lock nut',PrintSeat:'Thread section',PrintPod:'A2 pod'};
const kitLabels={Plate:'Backplate',TestBack:'ASA pod',TestBolts:'M3 × 10 screws',Ends:'Keyed ends',Studs:'Threaded bolts',Nuts:'Clamp nuts',Jam:'Plate lock nuts',Strips:'Pressure strips',Pin:'Keeper pin'};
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
     const axis=new T.Vector3(-.037,.019,0);
     p.position.copy(axis).sub(axis.clone().applyQuaternion(p.quaternion));
     p.position.z=remaining*.0015;
   }
 }else if(view==='PrintPlate'){
   if(id==='Ends')p.position.x=p.name==='Ends_0'?-.022:.022;
   if(id==='Studs'){
     p.visible=p.visible&&p.name==='Studs_0';
     const turns=Number(el('#turns').value);
     p.rotateZ(-turns*2*Math.PI);
     const axis=new T.Vector3(-.037,.019,0);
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
   p.position.set(.037,-.019,apart && nut ? -.0373 : -.0273).applyQuaternion(p.quaternion);
   if(apart)p.position.x+=nut ? .035 : -.012;
   else if(nut)p.position.x+=.0015*turns;
 }
}
const compact=document.documentElement.dataset.compact==='true';
if(compact){
 el('main').insertAdjacentHTML('beforeend','<div class="choice" id="plateStyle" role="group" aria-label="Printed backplate" hidden><button>H2S · one piece</button><button>A1 mini</button></div>');
 el('#plateStyle').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{fullPlate=i===0;select(view)});
 presets.PrintBracket=[[105,85,485],0,142,16,''];
 presets.PrintExploded=[[285,270,465],6,245,16,'Red nuts lock against the plate · Gold nuts drive the blue strips · Four M3 × 10 screws hold the A2 pod'];
 presets.PrintBolt=[[165,105,490],0,52,16,'Matched print threads · 1.5 mm pitch · 0.25 mm radial clearance in the nut'];
 setupStudy();
 delete labels.M8;
 Object.assign(labels,podLabels,{RadarWire:'J6 radar leads',Lead:'Solar wiring',Board:'B16E2 · R16 PCB',Gasket:'Lid and pod seals',Lid:'Cover',Bracket:'Bridge bracket & clamps'});
 el('#ports button').textContent='Service';
 presets.PrintThread=[[65,85,490],0,39,16,'Turn the nut along the bolt · One turn moves it 1.5 mm'];
 presets.PrintJam=[[-420,170,135],19,59,16,'Hold the bolt head still · Turn the red nut against the plate · Gold nut adjusts the clamp'];
 presets.PrintSeat=[[0,0,300],0,23,17,'Red nut bears on the plate · 1.25 mm pitch inside the plate · 1.5 mm outside'];
 presets.PrintPod=[[42,50,310],-19,141,22,'A2 pod · Same four mounting points as the steel plate · Use real M3 × 10 screws'];
 presets.PrintPlate=[[-310,215,470],0,173,16,'Screw the small end into the plate · 1.25 mm per turn · Stop at the shoulder'];
 el('main').insertAdjacentHTML('beforeend','<div class="choice" id="travel" hidden><label for="turns">Turns</label><input type="range" id="turns" min="0" max="18" value="8" step="0.05"><output for="turns"></output></div>');
 el('#turns').oninput=apply;
 presets.RAK=[[365,215,435],22,238,15,'Unify 150 × 100 × 45 · Same bridge plate, clamps and keeper pin'];
 presets.RAKSolar=[[1,600,0],40,254,15,'Solar face unobstructed · All four corner guards stop below the lid seam'];
 presets.RAKBelow=[[170,-500,90],1,312,15,'Eight M3 × 16 screws into existing inserts · Centred Ø80 mm clearance in holder'];
 presets.RAKCage=[[310,350,310],24,221,15,'Print one holder · Flat face down · No changes to the steel bracket'];
 presets.RAKParts=[[310,160,515],55,378,15,'Box and radar lift together · Eight M3 × 16 screws from below'];
 presets.RAKLift=[[-350,140,480],67,354,15,'Pin removed · Clamp nuts backed off · Lift holder and case together'];
 for(const k of Object.keys(rakTabs)){
   const show=k==='RAKCage'?['Body']:Object.keys(rakLabels).filter(id=>!['RAKLift','RAKParts'].includes(k)||!['Pin','Lock'].includes(id));
   hidden[k]=Object.keys({...labels,...rakLabels}).filter(id=>!show.includes(id));
 }
 presets.Assembled=[[535,226,477],75,436,0,'73 mm · B16E2 with R16 corners · USB-C and A2 sensor link on the service end'];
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
 presets.Solar=[[360,320,530],133,330,0,'Voltaic P105 · Panel, frame and mounting hardware'];
 hidden.Solar=Object.keys(labels).filter(id=>id!=='Solar');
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
 tilt.insertAdjacentHTML('beforeend','<div id="heading" role="group" aria-label="Panel slope facing the bridge"><button>Left · Service</button><button>Away</button><button>Right · RF</button></div>');
 el('#heading').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{heading=(i-1)*Math.PI/2;apply()});
 el('#slide').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{slideStep=i;apply();pose()});
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="remove" role="group" aria-label="Remove solar assembly" hidden><button>Mounted</button><button>Unlocked</button><button>Withdrawn</button></div>');
 el('#remove').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{removeStep=i;apply();pose()});
 presets.Rim=[[335,286,405],39,258,0,'Bevelled cover · Recessed tree insert · PG7 solar gland and three spare pads'];
 labels.Entry='Solar gland and spare fittings';
 presets.Entries=[[135,-520,0],14,212,9,'Four-entry option · Four PG7 glands · Hide fittings to inspect bores'];
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="entrySide" role="group" aria-label="Cable entry inspection" hidden><button>Underside</button><button>Inside</button><button>PG7 detail</button></div>');
 el('#entrySide').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{
   select('Entries',i===1,i===2);
 });
 presets.Wiring=[[65,560,25],32,220,0,'P105 through PG7 to J18 · Loosen both solar screws before PCB removal'];

 presets.Lugs=[[-490,-145,120],21,163,0,''];
 labels.Radar='SEN0676 and locknut';
 labels.Body='Shell and mounting seat';
 presets.Section=[[0,0,480],25,139,1,'73 mm closed · 5 mm above pack · Lens projects 21.65 mm'];
 presets.Socket=[[145,130,240],13,115,2,'Trial seat · Factory radar above · Face seal in orange · Locknut below'];
 presets.Lens=[[135,-520,0],14,212,0,'Standard floor · PG7 solar gland and three solid pads · Factory lens'];
 presets.Ports=[[70,48,510],22,96,0,'Service end · Sensor socket and USB-C · 37 mm apart · 2.7 mm trial wall'];
 presets.Open[4]='Main board and battery removed · Intact SEN0676 on the floor';
 tilt.insertAdjacentHTML('afterend','<div class="choice" id="explode" role="group" aria-label="Exploded assembly" hidden><button>All parts</button><button>Enclosure</button><button>Solar mount</button></div>');
 el('#explode').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{explodeStep=i;apply();pose()});
 presets.Access=[[45,500,0],41,188,0,'R16 board · Both service ports below the PCB · Battery removed'];
 hidden.Access=['Lid','Solar','Bracket','Battery','Pin','Lock','Gasket','Lead'];
 hidden.Lens=hidden.Lens.filter(id=>id!=='Radar');
 hidden.Wiring.push('Battery','Body','Gasket');
 hidden.Ports=['Lead','Entry','Solar','Pin','Lock','Bracket','Battery','Radar','Board','Jumper','Tail','Cap'];
 const standalone=['Assembled','Solar','Antennas','Lift'];
 for(const k of ['Assembled','Solar','Antennas','Lift','Wiring','Access','Rim','Lens','Lid','Open','Lugs','Exploded','Slides','Ports','Remove']){
   if(!standalone.includes(k))hidden[k].push(...(k==='Exploded'?[]:fixedPod.filter(id=>id!=='Gasket')),'Jumper');
   if(!['Assembled','Lift','Solar','Antennas','Access'].includes(k))hidden[k].push('Tail');
   if(['Lens','Lugs','Slides','Wiring','Lid'].includes(k))hidden[k].push('USB','Cap','MainPort');
 }
 hidden.Ports.push('Gasket');
 hidden.Wiring=hidden.Wiring.filter(k=>k!=='Board');
 hidden.Open.push('Lead');
 hidden.Lift.push('Pin','Lock');
}
// Display offsets in mm. Keep the factory radar, panel laminate and welded
// studs intact. Move the two stacks apart along the camera's horizontal axis.
function explode(p,id){
 const name=p.name, solar=id==='Solar';
 if((explodeStep===1&&solar)||(explodeStep===2&&!solar)||/^Solar_(Lead|Inline)/.test(name)){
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
   if(['M8','USB','Cap','MainPort','Blank','Insert','Fitting'].includes(id))offset.z=77;
   if(id==='WiFi'||id==='LoRa'||id==='RadioBlank')offset.z=name.endsWith('Whip')?-139:-75;
   if(id==='Board')offset.y=184;
   if(id==='Battery')offset.y=name==='Battery_base'?227:name==='Battery_frame'?301:263;
   if(id==='Gasket')offset.y=345;
   if((id!=='Gasket'&&fixedPod.includes(id))||name==='Gasket_Pod')offset.set(id==='Lugs'?-97:-139,0,0);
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
function paint(){renderer.render(scene,camera);labelSensors()}
function resize(){
 const w=canvas.clientWidth,h=canvas.clientHeight;
 if(!h||!w)return;
 renderer.setSize(w,h,false);
 const v=glandDetail?78:view==='Seal'&&raised?40:presets[view][2];
 const width={B14:insertStep===3?110:94,SlidePod:[100,245,102,75,82,106][sleeveStep],Mount:246,J10:110,J15:53,Pod:400,Connectors:socketEnd?95:163,USBC:155,PodOpen:76,Sensors:54,Disconnect:430,R16:210,PVRoute:206,R16Outline:115,J18:32,SolarGland:75,PrintBracket:259,PrintExploded:325,PrintBolt:109,PrintThread:73,PrintPlate:305,PrintJam:81,PrintSeat:27,RAK:355,RAKSolar:352,RAKBelow:370,RAKLift:390,RAKCage:295,RAKParts:425,P105:panelStep===4?350:panelStep===1?265:400,Remove:removeStep===2?510:380,Bracket:compact&&bracketStep!==2?245:v,Clamp:clampStep?v:268,Access:279,Lugs:compact&&[1,2].includes(keeperStep)?v:246,Entries:glandDetail?52:215,Tracks:86,Exploded:compact?[970,560,525][explodeStep]:320,Section:compact?204:182,Slides:290}[view]||v;
 // Reserve space for the controls below the model, including wrapped panel buttons.
 const inset=compact&&['B14','SlidePod','PodOpen','Connectors','Disconnect','USBC','R16','SolarGland','PrintBracket','PrintExploded','PrintThread','PrintPlate','Solar','P105','Assembled','Lift','Exploded','Slides','Remove','Joints','Lid','Antennas','Lugs','Clamp','Bracket','Entries'].includes(view)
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
 if(studyTabs[view]){
   const [x,y]=podTargets[view]||({R16Gap:[37.3,-65.75],J18:[2.945,-65.4],PVRoute:[42,-23],Edge:[38,-34]})[view]||[0,0];
   controls.target.set(x,z,y);
   camera.position.set(...dir);
 }else if(kitTabs[view]){
   controls.target.set(view==='PrintJam'?-37:0,z,({PrintBracket:25,PrintExploded:70,PrintPlate:14,PrintJam:29})[view]||0);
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
 }else if(glandDetail){
   controls.target.set(0,-12,0);
   camera.position.set(105,64,220);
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
   controls.target.set(radioEnd?(compact?3.875:0):compact?2:-20,radioEnd&&compact?48:z,(radioEnd?-1:1)*(compact?79:78));
   camera.position.set(...(radioEnd?[90,32,-460]:dir));
 }else{
   controls.target.set(view==='Bracket'?-81:view==='Lugs'?-25:view==='Lid'?-23:compact&&view==='Section'?-24:0,view==='Seal'&&raised?3:z,0);
   camera.position.set(...dir);
 }
 // Longer working distance for details cut from the full enclosure.
 const minimum={SlidePod:sleeveStep===1?450:185,Mount:445,J10:190,J15:120,Pod:690,Disconnect:730,Connectors:socketEnd?180:690,USBC:255,PodOpen:202,Sensors:105,R16Gap:145,J18:205,PrintBracket:425,PrintExploded:505,PrintPlate:470,PrintJam:124,PrintBolt:165,PrintThread:115,Ports:150,Section:340,Entries:360,Access:350,Exploded:1800,Bracket:410};
 distance=glandDetail?125:Math.max(presets[view][2]*1.75,minimum[view]||0);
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
 el('#ports').querySelectorAll(':scope > button').forEach((b,i)=>b.setAttribute('aria-pressed',String(radioEnd===Boolean(i))));
 if(compact){
   el('#ports button:nth-child(2)').textContent=useB14?'LoRa only':'LoRa & Wi-Fi';
   el('#serviceType').hidden=!useB14||radioEnd;
   el('#serviceType').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(service===b.dataset.service)));
   el('#b14').hidden=view!=='B14';
   if(view==='B14'){
     const [,,dir,size,caption]=insertViews[insertStep];
     presets.B14=[dir,insertStep===5?49.5:18.5,size,insertModel,caption];
     podTargets.B14=insertStep===5?[3.875,-79]:[0,insertStep===3?90:79];
     el('#b14').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(Number(b.dataset.step)===insertStep)));
   }
   el('#socketEnds').hidden=view!=='Connectors';
   el('#socketEnds').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===socketEnd)));
   presets.PodOpen[3]=podClosed?25:26;
   presets.PodOpen[4]=podClosed?'ASA sleeve · Four mounting screws and two cap screws · All M3 × 10':'A2 slides in from below · Two locating bumps and two edge keys · Captive cable';
   el('#sleeve').hidden=view!=='SlidePod';
   el('#sleeve').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===sleeveStep)));
   presets.SlidePod=sleeveViews[sleeveStep];
   el('#podCover').hidden=view!=='PodOpen';
   el('#podCover').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===Number(podClosed))));
   el('#unplug').hidden=view!=='Disconnect';
   el('#unplug').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===removalStep)));
   presets.Disconnect[4]=['Support the case · Keep the pod bolted to the plate','Unplug at the case · Cable remains attached to the fixed pod','Keeper out · Clamps released · Case lifted clear of the fixed A2'][removalStep];
   el('#usbCap').hidden=view!=='USBC';
   el('#usbCap').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===Number(inputs.Cap.checked))));
   el('#pvTerminal').hidden=view!=='J18';
   el('#pvTerminal').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===pvStep)));
   presets.J18=terminalViews[pvStep];
   el('#pcbTravel').hidden=view!=='R16';
   const liftMm=Number(el('#boardLift').value);
   el('#pcbTravel button').disabled=liftMm===0;
   el('#pcbTravel output').value=liftMm+' mm';
   gapArrows.visible=view==='R16Gap'&&inputs.Body.checked&&inputs.Board.checked;
   el('#plateStyle').hidden=!['PrintBracket','PrintExploded'].includes(view);
   el('#plateStyle').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(fullPlate===(i===0))));
   presets.PrintBracket[4]=(fullPlate?'H2S · 16 parts':'A1 mini · 18 parts')+' · Four red plate lock nuts and four gold clamp nuts · A2 pod printed separately';
   el('#travel').hidden=!['PrintThread','PrintPlate','PrintJam'].includes(view);
   const pitch=view==='PrintPlate'?1.25:1.5;
   const turns=Number(el('#turns').value);
   el('#travel output').textContent=turns.toFixed(2)+' · '+(turns*pitch).toFixed(2)+' mm';
   el('#turns').setAttribute('aria-valuetext',turns.toFixed(2)+' turns, '+(turns*pitch).toFixed(2)+' millimetres');
   el('#entrySide').hidden=view!=='Entries';
   el('#entrySide').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===(glandDetail?2:insideEntries?1:0))));
   el('#bracket').hidden=view!=='Bracket';
   el('#bracket').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===bracketStep)));
   presets.Bracket[2]=bracketStep===2?125:154;
   presets.Bracket[4]=['Two blue pressure strips · Four M10 nuts backed off 15 mm for visibility · GLB shows fitted position',
     '12 anchor holes · Four M3 pod taps · Four M10 studs · Two pressure strips',
     'Side profile · Plate, nuts, pressure strips and stud heads'][bracketStep];
   el('#clamp').hidden=view!=='Clamp';
   el('#clamp').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===clampStep)));
   presets.Clamp[2]=clampStep?91:183;
   presets.Clamp[3]=clampModels[useB14&&!clampStep?3:clampStep];
   presets.Clamp[4]=['Vibration mount trial · Plate hidden · Two pressure strips and four M10 nuts',
     'Cut through one track lip · 0.7 mm behind the case · 0.8 mm under the heads',
     'Blue strip presses the green track against both stud heads · Nominal contact'][clampStep];
 }
 const whole=compact&&fullPlate&&presets[view][3]===16;
 const section=useB14&&(view==='R16'||view==='USBC')?assemblies[angle]:whole?24:glandDetail?18:joint&&raised?6:presets[view][3] || assemblies[angle];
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
     'Service end · ABUS 165/20 trial fit · Ø3 mm shackle through the pin',
     'Ø3.5 mm cross-hole · Centre 7 mm from tip',
     'Two Ø7 mm bores · 14 mm wide eyes'][keeperStep];
   el('#panelSteps').hidden=view!=='P105';
   el('#panelSteps').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(panelStep===i)));
   presets.P105[2]=[355,254,400,390,345][panelStep];
   presets.P105[4]=['Two 78 mm dovetails · 0.2 mm per side · Slide the frame onto both supports',
     'Two recessed M3 × 16 screws · 2 mm of material behind each blind pilot',
     'Fit two identical rails over the long edges · Turn one end for end',
     'Slide the panel and rails together towards the bridge · Guide the lead clear',
     'One M3 × 16 release screw on each side · Slide the panel out with both rails'][panelStep];
   el('#trial').hidden=view!=='Joints';
   el('#trial').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===trialStep)));
   presets.Joints[2]=trialStep===2?85:54;
   presets.Joints[4]=['32 mm samples · 12.4 mm foot in a 12.8 mm track · 0.2 mm per side','Shoe lip captures the carrier · Dovetail captures the foot','Screws removed · The two joints slide along the rails'][trialStep];
   el('#explode').hidden=view!=='Exploded';
   el('#explode').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(explodeStep===i)));
   presets.Exploded[2]=[933,799,862][explodeStep];
   presets.Exploded[4]=['Enclosure and solar mount · Select a group for a closer view',
     'Factory radar stays intact · Fit the locknut from below',
     'From the shoes to the panel · Gold screws above the frame lock it to the supports'][explodeStep];
   el('#remove').hidden=view!=='Remove';
   el('#remove').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(removeStep===i)));
   presets.Remove[4]=['Support the assembly · Release the P105 wires at J18 and loosen the gland','Remove both M3 × 16 carrier screws · Leave the two shoes locked','Slide 150 mm away from the bridge · Panel, frame, supports and carrier together'][removeStep];
   el('#slide').hidden=view!=='Slides';
   el('#slide').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(slideStep===i)));
   el('#heading').querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(heading===(i-1)*Math.PI/2)));
   presets.Slides[2]=slideStep===0?184:245;
   presets.Slides[4]=['Four sockets on the straight walls · Centres 76 mm apart','Slide 8.25 mm · Antenna shoe towards bridge · service shoe away','One M3 × 16 lock per end · Keys carry uplift','Matching 88 mm rails · 6 mm shelf · 3 mm clearance above lid'][slideStep];
 }
 el('#tilt').hidden=!solar || view==='Lid' || view==='P105' || view==='Remove' || (compact&&view==='Exploded');
 el('#caption').textContent=joint&&raised?'4 mm hollow tube · 5.4 × 3.2 mm groove · 0.8 mm proud':(solar?angle+'° · '+(compact?(heading<0?'Towards service ports':heading>0?'Towards antennas':'Away from bridge')+' · ':''):'')+presets[view][4];
 if(glandDetail)el('#caption').textContent='HP0720 trial fit · Locknut inside · Gold washer outside · Cap grips the cable';
 if(insideEntries)el('#caption').textContent='Four Ø25 mm recesses · 4.55 mm minimum gap to the PCB post feet';
 if(view==='Ports'&&radioEnd)el('#caption').textContent=compact?'LoRa and Wi-Fi · Solar cable enters underneath':'LoRa & Wi-Fi · Ø6.5 mm trial bores · 13 mm fittings across corners';
 if(useB14&&!kitTabs[view]&&!rakTabs[view]){
   const caption={
     Assembled:'B14 · '+serviceNames[service]+' · LoRa antenna · Solid walls at RJ45 and Wi-Fi',
     USBC:'B14 · USB-C panel socket · J12 power and J15 data need a separate harness',
     Access:'B14 · ADXL355 near centre · LIS2DW12 near the service edge · ESP32 PCB antenna',
     R16:'B14 · Submitted outline · 87 × 137 mm · 75 × 97 mm mounting pattern',
     Antennas:'B14 · External LoRa only · Wi-Fi antenna on the PCB',
     Ports:radioEnd?'B14 · LoRa on the left · Solid wall on the right':'B14 · Solid wall on the left · '+serviceNames[service]+' on the right',
     Section:'B14 · Section through the enclosure · B16E2 battery holder omitted',
     Remove:removeStep===0?'Disconnect solar at J1 and loosen the gland':null,
   }[view];
   if(caption)el('#caption').textContent=caption;
 }
 for(const b of el('#tilt').querySelectorAll(':scope > button'))b.setAttribute('aria-pressed',String(parseInt(b.textContent)===angle));
 el('#download').href=view==='Entries'?entryUrl:view==='Joints'?trialUrl:modelUrl();
 el('#download').download=(compact?'MarikoNode-73-':'MarikoNode-')+(view==='Entries'?'entries':view==='Joints'?'joints':(compact&&view==='Solar'?'solar-':'')+angle+(heading<0?'-service':heading>0?'-antenna':''))+'.glb';
 if(useB14&&!['Entries','Joints','Solar'].includes(view))el('#download').download='MarikoNode-73-B14-'+(view==='R16'?'fit':service+'-'+angle+(heading<0?'-service':heading>0?'-antenna':''))+'.glb';
 if(view==='B14'){
   el('#download').download='MarikoNode-73-b14-'+insertViews[insertStep][1]+'.glb';
 }else if(usbDetail()){
   el('#download').download='MarikoNode-73-B14-usbc-'+(inputs.Cap.checked?'capped':'open')+'.glb';
 }else if(view==='PodOpen'){
   el('#download').href=podClosed?sleeveUrl:cutPodUrl;
   el('#download').download=podClosed?'MarikoNode-73-a2-slide.glb':'MarikoNode-73-a2-slide-open.glb';
 }else if(podTabs[view]){
   el('#download').href=podUrl;
   el('#download').download='MarikoNode-73-pod.glb';
 }else if(view==='SlidePod'){
   el('#download').href=sleeveUrl;
   el('#download').download='MarikoNode-73-a2-slide.glb';
 }else if(view==='SolarGland'){
   el('#download').href=solarGlandUrl;
   el('#download').download='MarikoNode-73-solar-gland.glb';
 }else if(studyTabs[view]&&!(useB14&&view==='R16')){
   const comparison=view==='R16Outline';
   el('#download').href=studyUrls[comparison?1:0];
   el('#download').download='MarikoNode-73-r16'+(comparison?'-compare':'')+'.glb';
 }
 if(glandDetail){
   el('#download').href=glandUrl;
   el('#download').download='MarikoNode-73-pg7.glb';
 }
 if(compact&&view==='Bracket'){
   el('#download').href=bracketUrl;
   el('#download').download='MarikoNode-73-bracket.glb';
 }
 if(kitTabs[view]){
   el('#download').href=view==='PrintPod'?backUrl:view==='PrintSeat'?seatUrl:whole?fullUrl:kitUrl;
   el('#download').download=view==='PrintPod'?'MarikoNode-73-a2-pod.glb':view==='PrintSeat'?'MarikoNode-73-bracket-seat.glb':whole?'MarikoNode-73-bracket-full.glb':'MarikoNode-73-bracket-fit.glb';
 }
 if(rakTabs[view]){
   el('#download').href=rakUrl;
   el('#download').download='MarikoNode-73-rak.glb';
 }
 if(view==='Clamp'){
   el('#download').href=clampUrls[useB14&&!clampStep?3:clampStep];
   el('#download').download='MarikoNode-73-'+['clamp','released-section','clamped-section','clamp-b14'][useB14&&!clampStep?3:clampStep]+'.glb';
 }
 models.forEach((m,i)=>{m.visible=i===section || (free && i===7);if(!m.visible)return;
 m.traverse(p=>{if(!p.isMesh)return;const id=p.name.split('_')[0];
 p.visible=inputs[id].checked && (id!=='Inlay'||inputs.Lid.checked) && !(free && p.name==='Gasket_Closed');p.position.y=p.userData.y+lift(id,p.name);
 if(compact){
   if((i===1||Object.values(assemblies).includes(i))&&!installed(p.name)){p.visible=false;return}
   if(view==='Solar'&&id!=='Solar')p.visible=false;
   if(id==='RadarWire'){
     p.visible=p.visible&&inputs.Radar.checked&&inputs.Board.checked&&view!=='Exploded';
   }
   if(view==='B14'){
     const dz=insertOffset(p.name);
     p.visible=p.visible&&dz!==null;
     p.position.z=dz??0;
     return;
   }
   if(view==='SlidePod'){placeSleeve(p,id);return}
   if(usbDetail()){p.position.x=p.position.z=0;return}
   if(podTabs[view]){placePodPart(p,id);return}
   if(p.name==='Gasket_Pod'&&!inputs.Pod.checked)p.visible=false;
   if(id==='Jumper')placePodPart(p,id);
   if(view==='Ports'&&['WiFi','LoRa','Lead','RadioBlank'].includes(id)&&!radioEnd)p.visible=false;
   if(view==='Ports'&&['USB','MainPort','Blank','Insert','Fitting'].includes(id)&&radioEnd)p.visible=false;
   if(studyTabs[view]){
     // B14 fit reuses the assembly meshes after lift and exploded views.
     if(view==='R16')p.position.x=p.position.z=0;
     if(view==='J18'&&id==='Lead'&&pvStep===1)p.visible=false;
     if(id==='Board'){
       if(view==='R16')p.position.y+=Number(el('#boardLift').value)/1000;
       if(view==='R16Gap')p.position.y+=.0274;
     }
     return;
   }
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
     if([...fixedPod.filter(key=>key!=='Gasket'),'Jumper'].includes(id)||p.name==='Gasket_Pod')p.position.y=p.userData.y;
     else if(id!=='Bracket')p.position.x=-.0008;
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
   if(p.name.startsWith('Solar_Lead'))p.visible=p.visible&&view!=='Solar'&&p.name===leadName();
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
function select(k,inside=false,detail=false,compare=false){
 if(k==='B14')useB14=true;
 if(k==='USBC'&&useB14)service='usbc';
 if(!compatible(k))useB14=false;
 glandDetail=detail;
 view=k;
 insideEntries=compact&&k==='Entries'&&inside;
 if(compact&&!compare){
   if(k==='P105')panelStep=inside?1:4;
   if(k==='Exploded')explodeStep=inside?2:0;
   if(k==='Slides')slideStep=inside?0:3;
   if(k==='Remove')removeStep=2;
   if(k==='Lugs')keeperStep=0;
   if(k==='Bracket')bracketStep=0;
 }
 for(const [id,b] of Object.entries(buttons))b.setAttribute('aria-pressed',String(id===k));
 const available={
   Entries:['Body','Entry','Lid','Inlay'],Tracks:['Body','Bracket'],Seal:['Body','Lid','Gasket'],
   Socket:['Body','Radar'],Lens:['Body','Radar'],Joints:['Solar'],
   Section:['Body','Lid','Inlay','Gasket','Radar','Battery','Board',...(compact?['Bracket']:[])],
   Clamp:['Body','Bracket','Pin','Lock']
 };
 if(compact){
   const rak=Boolean(rakTabs[k]),kit=Boolean(kitTabs[k]),study=Boolean(studyTabs[k]);
   document.documentElement.classList.toggle('study',study);family(k);
   if(study){
     available[k]=k==='R16Outline'?['Board','Legacy']:['R16','R16Gap','J15'].includes(k)?['Body','Board']:['Body','Board','Radar','Entry','Lead','RadarWire'];
     if(k==='B14'){
       available[k]=insertStep>=5?['Blank','USB']:['Blank','Insert'];
       if(insertStep===5)available[k].push('Cap');
       available[k].push(insertStep===4?'Bead':'Body');
       if(insertStep<3||insertStep>=5)available[k].push('Lid','Inlay','RadioBlank');
       if(insertStep===2||insertStep===3)available[k].push('Fitting');
     }
     if(k==='SolarGland'){
       available[k]=['Entry','Lead','Body'];
     }
     if(k==='SlidePod'){
       sleeveStep=0;
       available[k]=[...fixedPod,'Bracket','Pin','Lock'];
     }
     if(k==='J18'){pvStep=0;available[k]=['Board','Lead']}
     if(k==='R16'&&!compare)el('#boardLift').value=0;
     if(podTabs[k]){
       podClosed=false;
       removalStep=0;
       available[k]=k==='Mount'?[...fixedPod,'Bracket','Pin','Lock']:k==='J10'?['Board','MainPort','Tail']:k==='Sensors'?sensorParts:k==='PodOpen'?fixedPod:k==='USBC'?['USB','Cap','Body','Lid','MainPort']:Object.keys(studyLabels).filter(id=>id!=='Legacy');
     }
   }
   if(kit){
     available[k]=kitPair.includes(k)?['Studs','Nuts']:k==='PrintPlate'?['Plate','Ends','Studs']:Object.keys(kitLabels);
     if(fullPlate)available[k]=available[k].filter(id=>id!=='Ends');
     if(k==='PrintJam')available[k]=['Plate','Studs','Jam','Nuts','Strips'];
     if(['PrintPlate','PrintThread','PrintJam'].includes(k)){
       el('#turns').max=k==='PrintJam'?4:k==='PrintPlate'?6.25:18;
       el('#turns').value=k==='PrintJam'?4:k==='PrintPlate'?2:8;
     }
     if(k==='PrintPod')available[k]=['TestBack','TestBolts'];
     if(k==='PrintSeat')available[k]=['Plate','Studs','Jam'];
     hidden[k]=Object.keys(kitLabels).filter(id=>!available[k].includes(id));
   }
   document.documentElement.classList.toggle('kit',kit);
   if(rak)available[k]=Object.keys(rakLabels);
   document.documentElement.classList.toggle('rak',rak);
   const model=kit?'PrintBracket':rak?'RAK':useB14?'B14':'B16';
   document.querySelectorAll('#cases button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.model===model)));
   el('h1 span').textContent=kit?'Bracket fit test':rak?'RAK Unify · 150 × 100 × 45':useB14?'73 mm · B14':'73 mm · B16E2';
   el('footer span').textContent=k==='B14'?'B14 retrofit · Printed inserts shown at size · Panel fittings illustrative · Check fit and sealing.':k==='SlidePod'?'ASA pod · Trial keys and gasket · Verify retention, sealing and vibration response on the bench.':podTabs[k]?'A2 fit study · Keep both centre anchor holes free · Verify fittings and seals before use.':study?'B16E2 · Y31 · Fixed J18 terminal · Lead routing and seals need a bench check.':kit?'Bench fit only · Print at 100% · Keep plastic hardware off the bridge.':rak?'RAK, fittings and radar shown for fit · Radar projection is illustrative.':caseNote;
   if(useB14&&!kit&&!rak&&k!=='B14'){
     el('footer span').textContent='B14 · Panel fittings illustrative. Internal wiring omitted. The B16E2 holder fouls J6.';
   }
   available.Fasteners=['Lid','Gasket'];
   available.Bracket=['Bracket'];
   available.Solar=available.P105=['Solar'];
   available.Entries.push('Radar');
   available.Lens.push('Entry');
   if(!study&&!kit&&!rak)for(const group of (available[k]?[available[k]]:[])){
     if(k==='Lens')group.push('MainPort','USB','Cap');
   }
 }
 const retrofit=useB14&&!kitTabs[k]&&!rakTabs[k]&&k!=='B14';
 const extras={Board:'B14 · PCB & accelerometers',Gasket:'Lid seal',Blank:'RJ45 blank',RadioBlank:'Wi-Fi blank',Insert:service==='blank'?'USB blank':'M8 insert',Fitting:'M8 fitting'};
 for(const [key,input] of Object.entries(inputs)){
   if(!compare||e2Only.has(key)||insertGroups.includes(key))input.checked=!hidden[k].includes(key) && (key!=='Lead'||!['Open','Exploded','Rim'].includes(k));
   input.parentNode.lastChild.textContent=(k==='B14'?insertLabels[key]||studyLabels[key]:k==='SolarGland'?{Entry:'PG7 gland',Lead:'P105 cable',Body:'Floor section'}[key]:k==='PrintSeat'?{Plate:'Socket section',Studs:'Bolt section',Jam:'Plate lock nut'}[key]:studyTabs[k]?studyLabels[key]:kitTabs[k]?kitLabels[key]:rakTabs[k]?rakLabels[key]:labels[key])||'';
   let show=available[k]?available[k].includes(key):!!labels[key];
   if(retrofit){
     if(extras[key])input.parentNode.lastChild.textContent=extras[key];
     if(e2Only.has(key)&&!(k==='SolarGland'&&key==='Lead'))show=false;
     if((key==='USB'||key==='Cap')&&service!=='usbc')show=false;
     if(insertGroups.includes(key)){
       show=!usbDetail()&&!available[k]&&(key==='Fitting'?service==='m8':key==='Insert'&&service!=='usbc');
       input.checked=show&&!(key==='RadioBlank'?hidden[k].includes('WiFi'):hidden[k].includes('USB'));
     }
   }
   input.parentNode.style.display=show?'':'';

 }
 el('details').hidden=glandDetail;
 if(insideEntries)inputs.Lid.checked=false;
 apply();if(!compare)pose();
}
// Common views keep their camera, panel pose and user-hidden parts on a
// board change. Specific connector and pod studies return to a comparable view.
function compatible(k){
 return !useB14 || ((!studyTabs[k]||['R16','B14','USBC','SolarGland'].includes(k))&&!['Wiring','Entries'].includes(k));
}
function chooseModel(model){
 if(model==='RAK'||model==='PrintBracket'){
   useB14=false;
   select(model);
   return;
 }
 const sameBoard=useB14===(model==='B14');
 useB14=model==='B14';
 if(rakTabs[view]||kitTabs[view]||sameBoard){
   select('Assembled');
   return;
 }
 if(view==='B14'||!compatible(view)){
   select(view==='B14'||view==='Connectors'?'Ports':podTabs[view]||view==='SlidePod'?'Assembled':'Access');
   return;
 }
 select(view,insideEntries,glandDetail,true);
}

const families={
 'Enclosure':['Assembled','Rim','Open','Lid','Fasteners','Seal','Lens','Entries','Socket','Section','Exploded'],
 'Board & ports':['Ports','B14','USBC','R16','J15','J10','J18','SolarGland','PVRoute','Edge','Antennas','Access','R16Outline','R16Gap'],
 'Bridge & pod':['Mount','SlidePod','Pod','PodOpen','Sensors','Connectors','Disconnect','Bracket','Clamp','Lugs','Tracks','Lift'],
 'Solar panel':['Solar','P105','Slides','Remove','Joints','Wiring']
};
function family(k){
 const groups=Object.entries(families), index=groups.findIndex(([,names])=>names.includes(k));
 const bar=el('#caseGroups');
 bar.hidden=index<0;
 bar.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(index===i)));
 for(const [,names] of groups)for(const n of names)buttons[n].hidden=index<0||!groups[index][1].includes(n)||!compatible(n);
 bar.children[2].textContent=useB14?'Bridge':'Bridge & pod';
}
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
   el('#ports').insertAdjacentHTML('beforeend','<div id="serviceType" role="group" aria-label="B14 service fitting" hidden></div>');
   for(const [id,title] of Object.entries(serviceNames)){
     const button=document.createElement('button');
     button.textContent=id==='usbc'?'USB-C port':title;
     button.dataset.service=id;
     button.onclick=()=>{service=id;select('Ports',false,false,true)};
     el('#serviceType').append(button);
   }
   const cases=document.createElement('div');
   cases.id='cases';cases.setAttribute('role','group');cases.setAttribute('aria-label','Model');
   for(const [model,title] of Object.entries({B14:'B14',B16:'B16',RAK:'RAK holder',PrintBracket:'Printed bracket'})){
     const button=document.createElement('button');
     button.dataset.model=model;
     button.textContent=title;
     button.onclick=()=>chooseModel(model);
     cases.append(button);
   }
   nav.before(cases);
   nav.insertAdjacentHTML('afterend','<nav id="caseGroups" aria-label="Case detail"></nav><nav id="rakViews" aria-label="RAK views"></nav><nav id="kitViews" aria-label="Printed bracket views"></nav>');
 }
 for(const [k,t] of Object.entries(compact?{...insertLabels,...studyLabels,...kitLabels,...rakLabels,...labels}:labels)){const l=document.createElement('label'),i=document.createElement('input');i.type='checkbox';inputs[k]=i;i.onchange=apply;l.append(i,t);el('details').append(l);}
 for(const k in presets){const b=document.createElement('button');b.textContent=studyTabs[k]||kitTabs[k]||rakTabs[k]||k;b.onclick=()=>select(k);el(kitTabs[k]?'#kitViews':rakTabs[k]?'#rakViews':'nav').append(b);buttons[k]=b;}
 for(const b of el('#tilt').querySelectorAll(':scope > button'))b.onclick=()=>{angle=parseInt(b.textContent);apply()};
 el('#ports').querySelectorAll(':scope > button').forEach((b,i)=>b.onclick=()=>{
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
 if(compact){
   for(const [title,names] of Object.entries(families)){
     const b=document.createElement('button');b.textContent=title;b.onclick=()=>select(names.find(compatible));el('#caseGroups').append(b);
     for(const n of names)el('#caseViews').append(buttons[n]);
   }
 }
 const start=location.hash.slice(1);
 useB14=compact&&['B14Case','B14','B14WiFi','B14USB'].includes(start);
 radioEnd=compact&&start==='RadioPorts';
 if(compact&&start==='B14USB')select('Ports');
 else if(compact&&start==='B14WiFi'){insertStep=5;select('B14')}
 else if(compact&&start==='PrintSnap')select('PrintSeat');
 else if(compact&&start==='EntryClearance')select('Entries',true);
 else if(compact&&start==='SolarClip')select('SolarGland');
 else if(compact&&start==='PG7')select('Entries',false,true);
 else if(compact&&start==='Sockets')select('Slides',true);
 else if(compact&&start==='SolarExploded')select('Exploded',true);
 else if(compact&&start==='FrameLocks')select('P105',true);
 else select(radioEnd?'Ports':Object.hasOwn(presets,start)?start:view);
 el('#msg').remove();new ResizeObserver(resize).observe(el('main'));
}
init().catch(e=>{console.error(e);el('#msg').textContent='3D preview needs WebGL 2. Use Download GLB to open the model in a 3D viewer.'});
