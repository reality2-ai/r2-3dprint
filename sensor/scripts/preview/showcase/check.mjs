import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { addScrewless,matches,finish,pose } from './parts.js';

// Run from this directory after installing the parent preview dependencies.
const data=fs.readFileSync('../../../view/MarikoNode-73.glb');
const model=(await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')).scene;
const clips=fs.readFileSync('../../../keyed/Keyed-B16.glb');
const original=model.children.slice();
addScrewless(model,(await new GLTFLoader().parseAsync(clips.buffer.slice(clips.byteOffset,clips.byteOffset+clips.byteLength),'')).scene);
assert.deepEqual(model.children.filter(p=>matches(p,'screwed')),original);
const fitted=model.children.filter(p=>matches(p,'screwless')).map(p=>p.name);
assert.equal(new Set(fitted).size,fitted.length);
for(const name of ['Body_Shell','Front_Tree','Lid_Cover','Gasket_Closed','Bracket_Plate',
  'Board_R16','Pod_Sleeve','Solar_LeadAway','Solar_P105Board','Solar_P105Adapter','Solar_Carrier',
  'Solar_P105RailRF','Solar_P105RailM8','Solar_ShoeRadio','Solar_ShoeM8','Solar_Support0','Solar_Support1']){
  assert(fitted.includes(name),name);
}
assert.equal(fitted.filter(n=>n.startsWith('Board_Screw')).length,4);
for(const name of fitted)assert.doesNotMatch(name,/^(Lid_(Clamps|Corners)|Inlay_|Solar_(Stop|Anchor|Feet|P105Bolt|BeamBolts))/);
for(const [prefix,count] of [['Lid_Clip',8],['Solar_Key',4],['Solar_Keeper',2]]){
  const names=fitted.filter(name=>name.startsWith(prefix));
  assert.equal(names.length,count,prefix);
  for(const name of names){
    assert.equal(pose(name,'solar',true).length(),0,name);
    assert(pose(name,'exploded',false).length()>0,name);
    assert.equal(pose(name,'vibration',false),null,name);
  }
}
let count=0,triangles=0;
model.traverse(part=>{
  if(!part.isMesh)return;
  const name=part.name;
  count++;
  const faces=part.geometry.index?part.geometry.toNonIndexed():part.geometry;
  const vertices=faces.attributes.position.array.slice();
  triangles+=vertices.length/9;
  finish(part);
  const after=part.geometry.index?part.geometry.toNonIndexed():part.geometry;
  assert.deepEqual(after.attributes.position.array,vertices,name);
  for(const view of ['assembly','installation']){
    assert.deepEqual(pose(name,view,false).toArray(),[0,0,0],name);
  }
  for(const detail of [true,false])for(const view of ['solar','vibration','radar','exploded']){
    const shift=pose(name,view,detail);
    assert(!shift||shift.toArray().every(Number.isFinite),name);
  }
});
assert.deepEqual(pose('Solar_P105RailRF','solar',true),pose('Solar_P105Board','solar',true));
assert.equal(pose('Solar_P105Adapter','solar',true).length(),0);
// The panel lead meets the internal jacket at the floor. No intermediate
// coupler or loose lead should remain when the panel is slid out.
const cableParts=[];
model.traverse(part=>{
  if(!part.isMesh||!/^(Lead_|Solar_Lead)/.test(part.name))return;
  cableParts.push(part.name);
  assert.equal(pose(part.name,'solar',true),null,part.name);
});
assert.deepEqual(cableParts.sort(),[
  'Lead_CoreGND','Lead_CorePV','Lead_GND','Lead_Jacket','Lead_PV','Solar_LeadAway'
]);
for(const name of ['Solar_LeadAway','Lead_Jacket']){
  const points=model.getObjectByName(name).geometry.attributes.position;
  let rim=0;
  for(let i=0;i<points.count;i++){
    if(Math.abs(points.getY(i))>1e-7)continue;
    const radius=Math.hypot(points.getX(i)*1000-15,points.getZ(i)*1000+57);
    assert(Math.abs(radius-1.6)<.001,name);
    rim++;
  }
  assert(rim>=16,name);
}
// Both presentation scenes need the complete fitted B16, without the
// alternative B14 shell, battery holder, blanks or uninstalled cable paths.
for(const name of [
  'Bracket_Plate','Bracket_Strip0','Bracket_Strip1','Pin_Retainer',
  'Solar_Carrier','Solar_P105Adapter','Solar_P105Board','Solar_Support0','Solar_Support1',
  'Body_Shell','Lid_Cover','Pod_Sleeve','Sensor_PCB','ADXL355_Lid','LIS2DW12_Package',
  'Radar_Lens','Board_R16','Board_J10','Board_J18','Battery_base','Battery_frame',
  'WiFi_Whip','LoRa_Whip','USB_Body','MainPort_Socket','Jumper_Cable'
]){
  assert(model.getObjectByName(name),name);
}
assert.equal(model.children.filter(p=>p.name.startsWith('Battery_Cell')).length,3);
for(const part of model.children)assert.doesNotMatch(part.name,/B14|^(Insert|Blank|RadioBlank)_/);
console.log(count,'parts,',triangles,'triangles. All fitted vertices and positions match.');
