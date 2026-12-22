import assert from 'node:assert/strict';
import fs from 'node:fs';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { addScrewless,matches,finish,pose,solarSettings } from './parts.js';

// Run from this directory after installing the parent preview dependencies.
const data=fs.readFileSync('../../../view/MarikoNode-73.glb');
const model=(await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')).scene;
assert(process.argv[2],'Pass the packaged bridge HTML to check the fitted H2S mount.');
const html=fs.readFileSync(process.argv[2],'utf8');
const assets=JSON.parse(html.split('const assets=',2)[1].split(';</script>',1)[0]);
const clips=Buffer.from(assets.screwless,'base64');
const original=model.children.slice();
addScrewless(model,(await new GLTFLoader().parseAsync(clips.buffer.slice(clips.byteOffset,clips.byteOffset+clips.byteLength),'')).scene);
assert.deepEqual(model.children.filter(p=>matches(p,'screwed')),original);
const fitted=model.children.filter(p=>matches(p,'screwless')).map(p=>p.name);
assert.equal(new Set(fitted).size,fitted.length);
for(const name of ['Body_Shell','Front_Tree','Lid_Cover','Gasket_Closed','Bracket_Plate',
  'Board_R16','Pod_Sleeve','Solar_LeadAway','Solar_P105Board','Solar_P105Adapter','Solar_CradleStop',
  'Solar_CradlePin0','Solar_CradlePin1','Solar_Support0','Solar_Support1']){
  assert(fitted.includes(name),name);
}
assert.equal(fitted.filter(n=>n.startsWith('Board_Screw')).length,4);
for(const name of fitted)assert.doesNotMatch(name,/^(Lid_(Clamps|Corners)|Inlay_|Solar_(Stop|Anchor|Feet|P105Bolt|BeamBolts|Carrier|Key|Keeper|Shoe|P105Rail))/);
for(const [prefix,count] of [['Solar_AntennaBrace',1],['Lid_Clip',8],['Solar_CradlePin',2]]){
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
for(const mount of ['screwless','screwed']){
  const cableParts=[];
  model.traverse(part=>{
    if(!matches(part,mount)||!part.isMesh||!/^(Lead_|Solar_Lead)/.test(part.name))return;
    cableParts.push(part.name);
    assert.equal(pose(part.name,'solar',true),null,part.name);
  });
  assert.deepEqual(cableParts.sort(),[
    'Lead_CoreGND','Lead_CorePV','Lead_GND','Lead_Jacket','Lead_PV','Solar_LeadAway'
  ]);
  for(const name of ['Solar_LeadAway','Lead_Jacket']){
    const points=model.children.find(p=>p.name===name&&matches(p,mount)).geometry.attributes.position;
    let rim=0;
    for(let i=0;i<points.count;i++){
      if(Math.abs(points.getY(i))>1e-7)continue;
      const radius=Math.hypot(points.getX(i)*1000-15,points.getZ(i)*1000+57);
      assert(Math.abs(radius-1.6)<.001,name);
      rim++;
    }
    assert(rim>=16,name);
  }
}
// Both presentation scenes need the complete fitted B16, without the
// alternative B14 shell, battery holder, blanks or uninstalled cable paths.
for(const name of [
  'Bracket_Plate','Bracket_Strip0','Bracket_Strip1','Pin_Retainer',
  'Solar_Carrier','Solar_P105Adapter','Solar_P105Board','Solar_Support0','Solar_Support1',
  'Body_Shell','Lid_Cover','Pod_Sleeve','Sensor_PCB','ADXL355_Lid','LIS2DW12_Package',
  'Radar_Lens','Board_R16','Board_J10','Board_J18','Battery_base','Battery_frame',
  'WiFi_Whip','LoRa_Whip','USB_Body','MainPort_Socket','Jumper_Cable','Hood_Cap','Gasket_Pod','Sensor_Features','PodPort_A3Jack','Jumper_A3Plug'
]){
  assert(model.getObjectByName(name),name);
}
assert(!model.getObjectByName('PodPort_Jacket'));
assert(!model.getObjectByName('Pod_Back'));
assert.equal(model.children.filter(p=>p.name.startsWith('Battery_Cell')).length,3);
for(const part of model.children)assert.doesNotMatch(part.name,/B14|^(Insert|Blank|RadioBlank)_/);
console.log(count,'parts,',triangles,'triangles. All fitted vertices and positions match.');

// Pass the packaged HTML to check every fitted solar setting and the
// slide-out axis on both shells, including a return to the original meshes.
{
  assert(Buffer.from(assets.model,'base64').equals(data));
  const alt=Uint8Array.from(Buffer.from(assets.tilt,'base64'));
  const extra=(await new GLTFLoader().parseAsync(alt.buffer,'')).scene;
  const apply=solarSettings(model.children,extra);
  const originals=model.children.map(p=>p.geometry);
  for(const direction of ['left','away','right','tall'])for(const angle of [15,25,45]){
    apply(direction,angle);
    const slide=pose('Solar_P105Board','solar',true,direction,angle);
    assert(Math.abs(slide.length()-119)<1e-6);
    assert.equal(slide.y===0,['left','right'].includes(direction));
    const out=pose('Solar_P105Board','solar',true,direction,angle,'screwless');
    assert(out.clone().add(slide).length()<1e-6 && out.x<0);
    assert.equal(pose('Solar_CradleStop','solar',true,direction,angle,'screwless'),null);
    const turn=direction==='left'?-1:direction==='right'?1:0;
    const pitch=angle*Math.PI/180;
    for(const mount of ['screwless','screwed']){
      const active=model.children.filter(p=>matches(p,mount));
      const heights=turn?[125,145,155]:direction==='tall'?[140.5,165,218.64]:[119,135,185];
      const datum=mount==='screwless'?heights[[15,25,45].indexOf(angle)]:127+90*Math.sin(pitch)+(angle===45?8:0);
      const envelope=active.find(p=>p.name==='Solar_P105Board').geometry.attributes.position;
      for(let i=0;i<envelope.count;i++){
        const across=turn?-turn*envelope.getZ(i):envelope.getX(i);
        const z=(envelope.getY(i)*1000-datum)*Math.cos(pitch)+across*1000*Math.sin(pitch);
        assert(z>21.99&&z<25.61,'Panel seat '+direction+angle);
      }
      const rails=active.filter(p=>p.name.startsWith('Solar_P105Rail'));
      assert.equal(rails.length,mount==='screwless'?0:2);
      for(const rail of rails)assert.deepEqual(pose(rail.name,'solar',true,direction,angle),slide);
      const changed=active.filter(p=>p.geometry!==originals[model.children.indexOf(p)]);
      const originalPose=(direction==='away'||(direction==='tall'&&mount==='screwed'))&&angle===25;
      const expected=originalPose?0:mount==='screwless'?11:14;
      assert.equal(changed.length,expected);
    }
  }
  apply('away',25);
  model.children.forEach((p,i)=>assert.equal(p.geometry,originals[i]));
  console.log('All 12 clipped and 9 bolted positions passed.');
}
