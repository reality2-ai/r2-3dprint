import assert from 'node:assert/strict';
import fs from 'node:fs';
import { Vector3 } from 'three';
import { runoff } from './gull.js';
import { bowPanel } from '../../../tree-solar/flex.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { accents, applyFinish, isAccent } from './finishes.js';
import { finish,pose,solarSettings } from './parts.js';

// Run from this directory after installing the parent preview dependencies.
assert(process.argv[2],'Pass the packaged bridge HTML to check the fitted H2S mount.');
const html=fs.readFileSync(process.argv[2],'utf8');
const assets=JSON.parse(html.split('const assets=',2)[1].split(';</script>',1)[0]);
assert(!assets.screwless && !html.includes('data-case='));
const data=Uint8Array.from(Buffer.from(assets.model,'base64'));
const model=(await new GLTFLoader().parseAsync(data.buffer,'')).scene;
const fitted=model.children.map(p=>p.name);
assert.equal(new Set(fitted).size,fitted.length);
assert(!fitted.includes('Solar_CableTies'));
for(const name of ['Body_Shell','Front_Tree','Lid_Cover','Gasket_Closed','Bracket_Plate',
  'Board_R16','Pod_Sleeve','Solar_LeadAway','Solar_P105Board','Solar_P105Adapter',
  'Solar_CradlePin0','Solar_CradlePin1','Solar_Support0','Solar_Support1']){
  assert(fitted.includes(name),name);
}
assert.equal(fitted.filter(n=>n.startsWith('Board_Screw')).length,4);
for(const name of fitted)assert.doesNotMatch(name,/^(Lid_(Clamps|Corners)|Inlay_|Solar_(CradleStop|Stop|Anchor|Feet|P105Bolt|BeamBolts|Carrier|Key|Keeper|Shoe|P105Rail))/);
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
    if(name==='Solar_P105Cells')assert.equal(pose(name,view,false),null);
    else assert.deepEqual(pose(name,view,false).toArray(),[0,0,0],name);
  }
  for(const detail of [true,false])for(const view of ['solar','vibration','radar','exploded']){
    const shift=pose(name,view,detail);
    assert(!shift||shift.toArray().every(Number.isFinite),name);
  }
});
// The small pod and the main housing share a finish. Check actual
// materials after loading, including meshes that shared a CAD colour.
const material=name=>model.getObjectByName(name).material;
for(const [reference,others] of [
  ['Entry_Washer',['MainPort_Seal','Gasket_Pod','Gasket_Closed','Radar_FaceSeal']],
  ['Body_Shell',['Pod_Sleeve','Hood_Cap','Lid_Cover','Solar_Support0','Solar_P105Adapter']],
  ['Front_Tree',['Lid_Clip00','Solar_AntennaBrace','Solar_CradlePin0']],
  ['Jumper_Cable',['Lead_Jacket','LoRa_Tail','WiFi_Tail','RadarWire_J6_1']]
]){
  for(const name of others)assert(material(reference).color.equals(material(name).color),name);
}
// No electrical parts, case plastic or steel hardware should follow the swatches.
assert.deepEqual(Object.keys(accents),['Blue','Grey','Black','Brown','Green']);
assert.deepEqual(fitted.filter(isAccent).sort(),[
  'Front_Tree','Solar_AntennaBrace','Solar_CradlePin0','Solar_CradlePin1',
  ...[0,1].flatMap(side=>[0,1,2,3].map(i=>'Lid_Clip'+side+i)),
].sort());
for(const name of ['Tree','Clip0','Brace','Pin0','Pin1','TestPin'])assert(isAccent(name),name);
for(const name of ['Lid','Frame','B16Case','Pin_Retainer','Mount_Lock_SplitPin'])assert(!isAccent(name),name);
const seal=material('Entry_Washer');
assert.equal(seal.color.getHex(),0x282b2d);
for(const name of ['GlandWasher','B16Port13','Pod_Gasket_Pod','TestBack_Gasket_Pod']){
  const sample=material('Front_Tree').clone();
  applyFinish(name,sample);
  assert(seal.color.equals(sample.color) && sample.roughness===seal.roughness,name);
}
assert(material('Body_Shell').color.r>.85);
assert(material('Front_Tree').color.b>.45 && material('Front_Tree').color.r<.05);
assert.equal(material('Jumper_Cable').color.getHex(),0x393d41);
assert.equal(material('Solar_LeadAway').color.getHex(),0xa94f1f);
for(const name of ['Solar_P105Board','Solar_P105Skin']){
  assert.equal(material(name).color.getHex(),0x292c2f);
  assert.equal(material(name).metalness,0);
  assert.equal(material(name).transparent,false);
}
assert(material('Solar_P105Skin').bumpMap);
assert(material('Jumper_MainPortGrip').color.b < material('Jumper_Cable').color.b);
for(const name of ['Bracket_Plate','Bracket_Strip0','Bracket_Nut00','Bracket_M10x40','Pin_Retainer'])
  assert(material(name).metalness>.8,name);
assert.equal(pose('Solar_P105Adapter','solar',true).length(),0);
// The panel lead meets the internal jacket at the floor. No intermediate
// coupler or loose lead should remain when the panel is slid out.
{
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
    const points=model.children.find(p=>p.name===name).geometry.attributes.position;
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
  'Solar_P105Adapter','Solar_P105Board','Solar_Support0','Solar_Support1',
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
// slide-out axis, including a return to the original meshes.
{
  const alt=Uint8Array.from(Buffer.from(assets.tilt,'base64'));
  const extra=(await new GLTFLoader().parseAsync(alt.buffer,'')).scene;
  const apply=solarSettings(model.children,extra);
  const originals=model.children.map(p=>p.geometry);
  const panelReference=new Map();
  for(const direction of ['left','away','right'])for(const angle of [15,25,45]){
    apply(direction,angle);
    const slide=pose('Solar_P105Board','solar',true,direction,angle);
    assert(Math.abs(slide.length()-119)<1e-6);
    assert.equal(slide.y===0,['left','right'].includes(direction));
    assert(slide.x<0);

    const turn=direction==='left'?-1:direction==='right'?1:0;
    const pitch=angle*Math.PI/180;
    {
      const active=model.children;
      const heights=turn?[125,145,155]:[119,135,185];
      const datum=heights[[15,25,45].indexOf(angle)];
      const envelope=active.find(p=>p.name==='Solar_P105Board').geometry.attributes.position;
      for(let i=0;i<envelope.count;i++){
        const across=turn?-turn*envelope.getZ(i):envelope.getX(i);
        const z=(envelope.getY(i)*1000-datum)*Math.cos(pitch)+across*1000*Math.sin(pitch);
        assert(z>6.99&&z<10.61,'Panel seat '+direction+angle);
      }
      // The bowed pose follows the local normal, even at the two side tilts.
      for(const name of ['Board','Skin','Cells','Junction']){
        const g=active.find(p=>p.name==='Solar_P105'+name).geometry;
        const xyz=g.attributes.position, flat=xyz.array.slice();
        if(name==='Cells'||name==='Skin'){
          // The field mark must stay in the same place on the panel for every tilt.
          const uv=g.attributes.panelMM;
          assert.equal(uv.count,xyz.count);
          if(name==='Skin'){
            // Recover a face's local-to-world tangent map from the actual mesh.
            // The streak must point along gravity projected onto that face.
            let downhillChecked=false;
            for(let i=0;i<xyz.count;i+=3){
              const origin=new Vector3().fromBufferAttribute(xyz,i);
              const a=new Vector3().fromBufferAttribute(xyz,i+1).sub(origin);
              const b=new Vector3().fromBufferAttribute(xyz,i+2).sub(origin);
              const normal=a.clone().cross(b).normalize();
              if(normal.y<.6)continue;
              const ax=uv.getX(i+1)-uv.getX(i),ay=uv.getY(i+1)-uv.getY(i);
              const bx=uv.getX(i+2)-uv.getX(i),by=uv.getY(i+2)-uv.getY(i);
              const det=ax*by-ay*bx;
              if(Math.abs(det)<1)continue;
              const {x,y}=runoff.value;
              const streak=a.multiplyScalar((x*by-y*bx)/det).addScaledVector(b,(ax*y-ay*x)/det).normalize();
              const gravity=new Vector3(0,-1,0);
              gravity.addScaledVector(normal,-gravity.dot(normal)).normalize();
              assert(streak.dot(gravity)>.99999,'Downhill gull streak '+direction+angle);
              downhillChecked=true;
              break;
            }
            assert(downhillChecked,'Panel face for runoff check');
            const texture=g.attributes.uv;
            for(let i=0;i<uv.count;i++){
              assert(Math.abs(texture.getX(i)-uv.getX(i)/2)<.0001);
              assert(Math.abs(texture.getY(i)-uv.getY(i)/(2*Math.sqrt(3)))<.0001);
            }
          }
          if(!panelReference.has(name))panelReference.set(name,uv.array.slice());
          const ref=panelReference.get(name);
          assert.equal(uv.array.length,ref.length);
          assert(uv.array.every((v,i)=>Math.abs(v-ref[i])<.001),name+' panel coordinates');
        }
        assert.equal(g.attributes._bow.count,xyz.count);
        bowPanel(g,1);
        let rise=0;
        for(let i=0;i<xyz.count;i++){
          const across=turn ? -turn*(xyz.getZ(i)-flat[3*i+2]) : xyz.getX(i)-flat[3*i];
          rise=Math.max(rise,1000*((xyz.getY(i)-flat[3*i+1])*Math.cos(pitch)+across*Math.sin(pitch)));
        }
        assert(Math.abs(rise-4.6)<.01, name+' rise '+rise);
        bowPanel(g,0);
        assert.deepEqual(xyz.array,flat);
      }
      const rails=active.filter(p=>p.name.startsWith('Solar_P105Rail'));
      assert.equal(rails.length,0);
      for(const rail of rails)assert.deepEqual(pose(rail.name,'solar',true,direction,angle),slide);
      const changed=active.filter(p=>p.geometry!==originals[model.children.indexOf(p)]);
      const originalPose=direction==='away'&&angle===25;
      const expected=originalPose?0:10;
      assert.equal(changed.length,expected);
    }
  }
  apply('away',25);
  assert.deepEqual(runoff.value.toArray(),[1,0],'Restore original runoff direction');
  model.children.forEach((p,i)=>assert.equal(p.geometry,originals[i]));
  console.log('All 9 clipped positions passed.');
}
