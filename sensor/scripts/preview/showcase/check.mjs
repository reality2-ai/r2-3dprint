import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { finish,pose } from './parts.js';

// Run from this directory after installing the parent preview dependencies.
const data=fs.readFileSync('../../../view/MarikoNode-73.glb');
const model=(await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')).scene;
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
  for(const view of ['assembly','bridge']){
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
for(const name of ['Bracket_Plate','Solar_P105Board','Body_Shell','Pod_Sleeve','Radar_Lens','Board_R16']){
  assert(model.getObjectByName(name),name);
}
console.log(count,'parts,',triangles,'triangles. All fitted vertices and positions match.');
