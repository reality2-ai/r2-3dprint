import * as T from 'three';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

import { weather } from './surface.js';
function smooth(part){
  if(part.geometry.attributes.normal)return;
  // Crease detection bins coordinates at 0.01 units. Work in mm, then
  // restore every fitted vertex in metres.
  const g=part.geometry.toNonIndexed(),original=g.attributes.position.clone();
  g.scale(1000,1000,1000);
  toCreasedNormals(g,26*Math.PI/180);
  g.setAttribute('position',original);
  part.geometry=g;
}

export function finish(part){
  const n=part.name,m=part.material=part.material.clone();
  m.color.convertSRGBToLinear();
  m.flatShading=false;
  const metal=/^(Bracket_|Pin_|Lock_|Lugs_|CapFix_|Lid_(Clamps|Corners)|Solar_(P105Bolt|Stop|Anchor|BeamBolts|Feet)|.*RPSMA|Board_Screw|Board_J18Screw)/.test(n);
  const plastic=/^(Front_Tree|Body_Shell|Lid_Cover|Lid_Clip|Solar_(AntennaBrace|Cradle|Shoe|Support|Carrier|P105Rail|P105Adapter)|Pod_Sleeve|Hood_Cap)/.test(n);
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
    if(!pod.test(n))m.color.set(n==='Front_Tree'?0x08634c:n==='Solar_AntennaBrace'?0xe59724:0xefece1);
    m.roughness=.55;m.metalness=.03;
  }else if(/Whip|Jumper|^Lead_|^USB_|^Solar_Lead/.test(n)){
    m.roughness=.49;m.metalness=.05;
  }
  if(n.startsWith('Board_Parts'))m.flatShading=true;
  else smooth(part);
  part.castShadow=part.receiveShadow=true;
  if(!m.flatShading)weather(m,cell?'pv':plastic?'asa':'hardware');
}

// Alternate parts are already in fitted CAD coordinates. Keep finishes
// and the scene graph, swapping only the affected geometry on demand.
export function solarSettings(parts,alternates){
  const lookup=new Map();
  for(const part of parts){
    if(!part.name.startsWith('Solar_'))continue;
    lookup.set(part.name,part);
  }
  const states=new Map([['away25',new Map()]]);
  for(const mesh of alternates.children){
    const split=mesh.name.indexOf('_'),key=mesh.name.slice(0,split);
    const part=lookup.get(mesh.name.slice(split+1));
    if(!part)throw new Error('Missing solar component '+mesh.name);
    if(!states.has(key))states.set(key,new Map());
    states.get('away25').set(part,part.geometry);
    states.get(key).set(part,mesh);
  }
  return (direction,angle)=>{
    const key=direction+angle, selected=states.get(key);
    if(!selected||selected.size!==states.get('away25').size)throw new Error('Incomplete solar setting '+key);
    for(const [part,value] of selected){
      if(value.isMesh){
        // Smooth each mesh once, on first use, with the same crease rules
        // as the full B16. Keep the original weathered material on the part.
        smooth(value);
        selected.set(part,value.geometry);
        part.geometry=value.geometry;
      }else part.geometry=value;
    }
  };
}

const pod=/^(Pod_|PodPort_|Hood_|Gasket_Pod|Keys_|Lugs_|CapFix_|Sensor_|Wires_|ADXL|LIS2)/;
const panel=/^Solar_P105(Board|Cells|Skin|Junction)/;
const solarDisconnect=/^(Lead_|Solar_Lead)/;

export function pose(name,view,detail,direction='away',angle=25){
  const turn=direction==='left'?-1:direction==='right'?1:0;
  const pitch=T.MathUtils.degToRad(angle);
  const v=new T.Vector3();
  if(view==='vibration'){
    if(!pod.test(name)&&!name.startsWith('Bracket_')&&!name.startsWith('Jumper_A3'))return null;
    if(detail&&!/^(Sensor_|PodPort_|ADXL|LIS2)/.test(name))return null;
  }
  if(view==='solar'&&detail){
    if(solarDisconnect.test(name))return null;
    if(name==='Solar_CradleStop')return null;
    if(panel.test(name)){
      if(turn)v.x=119;
      else v.set(119*Math.cos(pitch),-119*Math.sin(pitch),0);
      // The clipped panel enters from the high end, towards the logo.
      v.negate();
    }
  }
  if(view!=='exploded')return v;
  // Two columns: keep the radar intact, and keep the A3 with its plate.
  if(/^(Lead_|Solar_Lead|Tail_|Jumper_|RadarWire_)/.test(name))return null;
  if(name.startsWith('Solar_')){
    if(name==='Solar_AntennaBrace')v.z=-75;
    else if(name.startsWith('Solar_CradlePin'))v.set(-117,286,0);
    else if(name==='Solar_CradleStop')v.set(-70,386,0);
    else if(/^Solar_Support/.test(name)){
      v.set(0,84,name.endsWith('0')?-36:36);
    }
    else if(name==='Solar_P105Adapter')v.y=286;
    else{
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
