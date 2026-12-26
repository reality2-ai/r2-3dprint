import * as T from 'three';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

import { applyFinish, shadePodRecesses } from './finishes.js';
import { voltaicMaterial,voltaicUV,voltaicCable } from './voltaic.js';
import { panelCoordinates,runoff } from './gull.js';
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
  const n=part.name,panel=/^Solar_P105(Board|Skin)$/.test(n);
  const m=part.material=panel?voltaicMaterial(n.endsWith('Skin')):part.material.clone();
  if(!panel)m.color.convertSRGBToLinear();
  m.flatShading=false;
  const surface=applyFinish(n,m);
  const cell=n==='Solar_P105Cells';
  if(n==='Solar_LeadAway')m.color.setHex(voltaicCable);
  if(/^Radar_(Housing|Lens|Nut)$/.test(n)){
    // Black moulded exterior, with a smoother finish on the dome.
    m.color.set(0x151618);
    m.roughness=n==='Radar_Lens'?.36:.57;
    m.metalness=0;
  }else if(!surface && /Whip|Jumper|^Lead_|^USB_/.test(n)){
    m.roughness=.49;m.metalness=.05;
  }
  if(n.startsWith('Board_Parts'))m.flatShading=true;
  else smooth(part);
  shadePodRecesses(part);
  part.castShadow=part.receiveShadow=true;
  if(!m.flatShading)weather(m,cell?'pv':n==='Solar_P105Skin'?'skin':n==='Body_Shell'?'case':surface||'hardware');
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
    runoff.value.set(direction==='away'?1:0,direction==='left'?-1:direction==='right'?1:0);
    for(const [part,value] of selected){
      if(value.isMesh){
        // Smooth each mesh once, on first use, with the same crease rules
        // as the full B16. Keep the original weathered material on the part.
        smooth(value);
        selected.set(part,value.geometry);
        part.geometry=value.geometry;
      }else part.geometry=value;
      if(/^Solar_P105(Cells|Skin)$/.test(part.name))panelCoordinates(part.geometry,direction,angle);
      if(part.name==='Solar_P105Skin')voltaicUV(part.geometry,part.geometry.attributes.panelMM);
    }
  };
}

const pod=/^(Pod_|PodPort_|Hood_|Gasket_Pod|Keys_|Lugs_|CapFix_|Sensor_|Wires_|ADXL|LIS2)/;
const panel=/^Solar_P105(Board|Cells|Skin|Junction)/;
const solarDisconnect=/^(Lead_|Solar_Lead)/;

export function pose(name,view,detail,direction='away',angle=25){
  if(name==='Solar_P105Cells')return null; // opaque dimpled laminate covers the cell grid
  const turn=direction==='left'?-1:direction==='right'?1:0;
  const pitch=T.MathUtils.degToRad(angle);
  const v=new T.Vector3();
  if(view==='vibration'){
    if(!pod.test(name)&&!name.startsWith('Bracket_')&&!name.startsWith('Jumper_A3'))return null;
    if(detail&&!/^(Sensor_|PodPort_|ADXL|LIS2)/.test(name))return null;
  }
  if(view==='solar'&&detail){
    if(solarDisconnect.test(name))return null;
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
