import * as T from 'three';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

import { weather } from './surface.js';
// The two exports use the same datum. Keep a single fitted board, bracket,
// sensor pod, cable harness and PV laminate in both scenes.
export function addScrewless(model,clips){
  const replacements={
    Case:'Body_Shell',Lid:'Lid_Cover',FrontTree:'Front_Tree',
    Carrier:'Solar_Carrier',Frame:'Solar_P105Adapter',
    Shoe0:'Solar_ShoeRadio',Shoe1:'Solar_ShoeM8',
    Riser0:'Solar_Support1',Riser1:'Solar_Support0',
    Rail0:'Solar_P105RailRF',Rail1:'Solar_P105RailM8',
    BoardScrew0:'Board_Screw0',BoardScrew1:'Board_Screw1',
    BoardScrew2:'Board_Screw2',BoardScrew3:'Board_Screw3'
  };
  for(const side of [0,1]){
    replacements['Keeper'+side]='Solar_Keeper'+side;
    for(const end of [0,1])replacements['Key'+side+end]='Solar_Key'+side+end;
    for(const seat of [0,1,2,3])replacements['Clip'+side+seat]='Lid_Clip'+side+seat;
  }
  model.traverse(p=>{
    if(p.isMesh && /^(Body_Shell|Lid_|Inlay_|Solar_(Shoe|Stop|Anchor|Feet|Carrier|Support|P105Adapter|P105Rail|P105Bolt|BeamBolts))/.test(p.name))
      p.userData.mount='screwed';
  });
  for(const [source,name] of Object.entries(replacements)){
    const part=clips.getObjectByName(source);
    if(!part?.isMesh)throw new Error('Missing screwless part '+source);
    part.name=name;
    part.userData.mount='screwless';
    model.add(part);
  }
}
export function matches(part,mount){
  return !part.userData.mount||part.userData.mount===mount;
}

export function finish(part){
  const n=part.name,m=part.material=part.material.clone();
  m.color.convertSRGBToLinear();
  m.flatShading=false;
  const metal=/^(Bracket_|Pin_|Lock_|Lugs_|CapFix_|Lid_(Clamps|Corners)|Solar_(P105Bolt|Stop|Anchor|BeamBolts|Feet)|.*RPSMA|Board_Screw|Board_J18Screw)/.test(n);
  const plastic=/^(Front_Tree|Body_Shell|Lid_Cover|Lid_Clip|Solar_(Key|Keeper|Shoe|Support|Carrier|P105Rail|P105Adapter)|Pod_Sleeve|Hood_Cap)/.test(n);
  const cell=n==='Solar_P105Cells';
  if(cell){m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-1;}
  if(metal){
    m.metalness=.83;m.roughness=.29;
    m.color.set(/^Bracket_(Plate|Strip)/.test(n)?0x929ea0:m.color.r>m.color.b*1.4?0xe6ae58:0xc2caca);
  }else if(cell){
    m.metalness=.33;m.roughness=.21;m.color.set(0x153450);
  }else if(/^Radar_(Housing|Lens|Nut)$/.test(n)){
    // Black moulded exterior, with a smoother finish on the dome.
    m.color.set(0x151618);
    m.roughness=n==='Radar_Lens'?.36:.57;
    m.metalness=0;
  }else if(plastic){
    if(part.userData.mount==='screwless')m.color.set(n==='Front_Tree'?0x08634c:0xefece1);
    m.roughness=.55;m.metalness=.03;
  }else if(/Whip|Jumper|^Lead_|^USB_|^Solar_Lead/.test(n)){
    m.roughness=.49;m.metalness=.05;
  }
  if(!part.geometry.attributes.normal){
    // Flat CAD facets at sharp edges, smooth only adjacent faces within 26 degrees.
    if(!n.startsWith('Board_Parts')){
      // The normal helper bins coordinates at 0.01 units. Work in mm to avoid
      // grouping unrelated faces, then restore every original vertex in metres.
      const g=part.geometry.toNonIndexed(), original=g.attributes.position.clone();
      g.scale(1000,1000,1000);
      toCreasedNormals(g,26*Math.PI/180);
      g.setAttribute('position',original);
      part.geometry=g;
    }
    else m.flatShading=true;
  }
  part.castShadow=part.receiveShadow=true;
  if(!m.flatShading)weather(m,cell?'pv':plastic?'asa':'hardware');
}

const pod=/^(Pod_|PodPort_|Hood_|Gasket_Pod|Keys_|Lugs_|CapFix_|Sensor_|Wires_|ADXL|LIS2)/;
const panel=/^Solar_P105(Board|Cells|Skin|Junction|Rail)/;
const solarDisconnect=/^(Lead_|Solar_Lead)/;

export function pose(name,view,detail){
  const v=new T.Vector3();
  const side=name.endsWith('M8')?1:-1;
  if(view==='vibration'){
    if(!pod.test(name)&&!name.startsWith('Bracket_'))return null;
    if(detail&&!/^(Sensor_|Wires_|Keys_|ADXL|LIS2)/.test(name))return null;
  }
  if(view==='solar'&&detail){
    if(solarDisconnect.test(name))return null;
    if(/^Solar_P105Bolt/.test(name))v.z=side*38;
    if(panel.test(name)){
      const angle=25*Math.PI/180;
      v.set(119*Math.cos(angle),-119*Math.sin(angle),0);
    }
  }
  if(view!=='exploded')return v;
  // Two columns: keep the radar intact, and keep the A2 with its plate.
  if(/^(Lead_|Solar_Lead|Tail_|Jumper_|RadarWire_)/.test(name))return null;
  if(name.startsWith('Solar_')){
    if(/^Solar_Shoe/.test(name))v.z=side*19;
    else if(/^Solar_(Stop|Anchor)/.test(name))v.z=side*64;
    else if(name==='Solar_Carrier')v.y=112;
    else if(name.startsWith('Solar_Key'))v.set(0,148,name.at(-2)==='0'?-43:43);
    else if(name.startsWith('Solar_Keeper'))v.set(-48,311,name.endsWith('0')?-16:16);
    else if(name==='Solar_Feet')v.y=259;
    else if(/^Solar_Support/.test(name))v.y=189;
    else if(name==='Solar_BeamBolts')v.y=344;
    else if(name==='Solar_P105Adapter')v.y=286;
    else{
      if(/^Solar_P105Bolt/.test(name))v.z=side*143;
      if(/^Solar_P105Rail/.test(name))v.z=side*78;
      v.y=460;
    }
    return v.add(new T.Vector3(214,0,-134));
  }
  if(name.startsWith('Bracket_')||pod.test(name))v.x=-160;
  if(/^Pin_|^Lock_/.test(name))v.set(-80,-78,0);
  if(/^Entry_/.test(name))v.y=-55;
  if(/^Radar_/.test(name))v.y=name==='Radar_Nut'?-62:name==='Radar_FaceSeal'?92:125;
  if(/^(USB_|Cap_|MainPort_)/.test(name))v.z=70;
  if(/^(WiFi_|LoRa_)/.test(name))v.z=name.endsWith('Whip')?-129:-68;
  if(/^Board_/.test(name))v.y=178;
  if(/^Battery_/.test(name))v.y=name==='Battery_base'?233:name==='Battery_frame'?316:272;
  if(name==='Front_Tree')v.x=68;
  if(name==='Gasket_Closed')v.y=380;
  if(/^Lid_(Clamps|Corners)/.test(name))v.y=-100;
  else if(name.startsWith('Lid_Clip')){
    const end=name.endsWith('3'),direction=name.at(-2)==='0'?1:-1;
    v.set(end?0:direction*45,495,end?-direction*45:0);
  }
  else if(/^(Lid_|Inlay_)/.test(name))v.y=495;
  return v.add(new T.Vector3(-180,70,112));
}
