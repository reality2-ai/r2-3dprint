import * as T from 'three';

const V=T.Vector3, clamp=T.MathUtils.clamp;
const charcoal=0x212326, ivory=0xe5d8bc;
const solid=(color,roughness=.85)=>new T.MeshStandardMaterial({color,roughness});
const velvet=new T.MeshStandardMaterial({vertexColors:true,roughness:.91,side:T.DoubleSide});

// Cross-sections are [station, lateral centre, height/depth centre, two radii].
// Interpolate the profiles smoothly, including the stop between forehead and nose.
function surface(parent,axis,profile,coat,hair=0){
  const geometry=new T.BufferGeometry(),positions=[],indices=[],tints=[];
  const rings=(profile.length-1)*5,segments=axis==='z'?64:48;
  const curves=[1,2,3,4].map(k=>new T.CatmullRomCurve3(profile.map(row=>new V(row[0],row[k],0)),false,'catmullrom',.42));
  for(let j=0;j<=rings;j++){
    const row=curves.map(c=>c.getPoint(j/rings));
    const h=row[0].x,[x,y,rx,ry]=row.map(v=>v.y);
    for(let i=0;i<segments;i++){
      const angle=i*Math.PI*2/segments;
      const a=x+Math.cos(angle)*Math.max(.1,rx),b=y+Math.sin(angle)*Math.max(.1,ry);
      const p=axis==='z'?new V(a,b,h):new V(a,h,b);
      if(coat===face){
        const x=Math.abs(p.x);
        const bump=(width,height,y)=>Math.exp(-(((x-46)/width)**2+((p.y-y)/height)**2));
        const front=clamp((p.z-13)/45,0,1);
        // Round the brow ridge and cheeks around the recessed eye.
        p.z+=front*(11*bump(24,13,36)+6*bump(19,14,2)-5*bump(12,8,20));
      }
      positions.push(...p.toArray());
      const color=new T.Color(typeof coat==='function'?coat(p):coat);
      tints.push(...color.toArray());
      if(!j)continue;
      const k=(j-1)*segments+i,l=(j-1)*segments+(i+1)%segments;
      if(axis==='z')indices.push(k,l,k+segments,l,l+segments,k+segments);
      else indices.push(k,k+segments,l,l,k+segments,l+segments);
    }
  }
  for(let i=1;i<segments-1;i++){
    const last=rings*segments;
    if(axis==='z')indices.push(0,i+1,i,last,last+i,last+i+1);
    else indices.push(0,i,i+1,last,last+i+1,last+i);
  }
  geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  geometry.setAttribute('color',new T.Float32BufferAttribute(tints,3));
  geometry.setIndex(indices);geometry.computeVertexNormals();
  const mesh=new T.Mesh(geometry,velvet);
  mesh.castShadow=mesh.receiveShadow=true;parent.add(mesh);
  if(hair)feather(parent,geometry,hair);
}

// Tapered, overlapping locks follow the surface. The wind comes from +Z.
// A seeded pattern keeps the coat stable when the camera changes.
function feather(parent,geometry,length){
  const {position,normal,color}=geometry.attributes;
  let seed=1947;
  const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const pos=[],norm=[],rgb=[];
  const read=(attr,i)=>new V().fromBufferAttribute(attr,i);
  for(let i=0;i<position.count;i++){
    const p=read(position,i),n=read(normal,i),c=read(color,i);
    const size=typeof length==='function'?length(p):length;
    if(size<1)continue;
    const flow=new V(n.x*.55+random()*.84-.42,-1,-.49-random()*.87).projectOnPlane(n).normalize();
    const cross=new V().crossVectors(flow,n).normalize();
    for(let j=0;j<4;j++){
      const l=size*(.44+.69*random()),w=Math.max(1.2,l*(.039+.053*random()));
      const root=p.clone().addScaledVector(cross,(random()-.5)*6).addScaledVector(flow,-random()*5).addScaledVector(n,-1.4);
      const end=root.clone().addScaledVector(flow,l).addScaledVector(n,l*(.14+.27*random())+2).addScaledVector(cross,l*(random()-.5)*.37);
      const tone=.6+.52*random();
      for(const [q,d,b] of [[root,-w,.8],[root,w,.8],[end,0,1.05]]){
        pos.push(q.x+cross.x*d,q.y+cross.y*d,q.z+cross.z*d);
        norm.push(n.x,n.y,n.z);
        rgb.push(c.x*tone*b,c.y*tone*b,c.z*tone*b);
      }
    }
  }
  const fur=new T.BufferGeometry();
  for(const [name,data] of [['position',pos],['normal',norm],['color',rgb]])fur.setAttribute(name,new T.Float32BufferAttribute(data,3));

  const locks=new T.Mesh(fur,velvet);
  locks.receiveShadow=true;parent.add(locks);
}

function oval(parent,mat,x,y,z,w,h,d){
  const obj=new T.Mesh(new T.SphereGeometry(1,24,16),mat);
  obj.position.set(x,y,z);obj.scale.set(w,h,d);
  obj.castShadow=obj.receiveShadow=true;parent.add(obj);return obj;
}

function line(parent,mat,width,...pts){
  const curve=new T.CatmullRomCurve3(pts.map(p=>new V(...p)));
  const obj=new T.Mesh(new T.TubeGeometry(curve,pts.length*4,width,8,false),mat);
  parent.add(obj);return obj;
}

// Broken patches of dry clay and dark ticking through the pale bib and blaze.
function dusty(p,amount){
  const {x,y,z}=p;
  const grain=Math.sin(x*.47+y*.21)*Math.sin(y*.67+z*.18);
  const patch=.49+.26*Math.sin(.08*x+.055*y)+.24*Math.cos(z*.094+y*.042)+grain*.23;
  const t=clamp(amount*patch,0,.87);
  return new T.Color(ivory).lerp(new T.Color(0x79512f),t).multiplyScalar(.96+grain*.22);
}
function coat(p){
  const {x,y,z}=p;
  const edge=13*Math.sin(.085*y+.027*z)+7*Math.sin(.18*x+y*.15);
  if((y>320+edge&&z>244-Math.max(0,y-352)*.48+edge) || (y>461+edge&&y<576+edge&&z>62))
    return dusty(p,.84);
  return new T.Color(charcoal).lerp(new T.Color(0x564233),.16+.14*Math.sin(x*.125+z*.043));
}
function face(p){
  const {x,y,z}=p;
  const blaze=Math.abs(x-3-3*Math.sin(y*.071))<11+.27*Math.max(0,y-24)+Math.max(0,z-49)*.35;
  if((blaze&&y>0&&z>-8)||z>93+.22*y+5*Math.sin(.17*x)||y< -48){
    if(z>95&&y< -10&&Math.sin(x*1.04+y*.51)*Math.sin(z*.85-y*.27)>.84)return 0x705a46;
    return dusty(p,.63);
  }
  if(z>39&&Math.abs(y-38)<7&&Math.abs(Math.abs(x)-49)<11)return 0x785338;
  if(Math.abs(x)>40&&y<0&&z>26&&y< -17+.21*(z-41))return 0x895d39;
  return charcoal;
}

export function sheepdog(){
  const dog=new T.Group(),head=new T.Group();
  const lip=solid(0x1a1212),nose=solid(0x18161a,.38),eye=solid(0x29170c,.19);
  // The dog sits behind the left wheel tub with its weight over its haunches.
  surface(dog,'y',[
    [14,0,-100,31,59],[39,0,-100,124,171],[110,0,-80,157,220],[201,0,-36,141,228],
    [278,0,41,122,210],[365,0,96,131,189],[433,0,117,122,165],
    [517,0,149,104,130],[589,0,194,89,102],[661,0,225,70,73],[698,0,232,19,21]
  ],coat,p=>p.y>355?30+9*Math.sin(.019*p.y):16);
  for(const s of [-1,1]){
    surface(dog,'y',[[15,s*70,210,24,45],[51,s*73,205,28,34],[169,s*77,201,25,33],
      [255,s*83,168,38,54],[327,s*82,157,54,73],[404,s*80,141,42,62],[441,s*76,126,14,19]],
      p=>p.y<208+s*23?dusty(p,.97):charcoal,9);
    oval(dog,solid(0xb99e79),s*71,23,246,39,27,63);
    oval(dog,solid(charcoal),s*107,126,-66,61,121,150);
  }
  // Look down towards the B16 with a curious tilt. The pose stays fixed as the viewer orbits.
  dog.position.set(388,936,-2010);dog.rotation.y=.18;
  dog.add(head);head.position.set(0,677,266);head.rotation.set(.16,.26,-.23,'YXZ');
  surface(head,'z',[
    [-111,0,-7,4,7],[-92,0,-5,59,61],[-51,0,-1,85,84],[-8,0,1,96,91],
    [23,0,1,91,83],[48,0,-1,76,64],[65,0,-5,60,44],[81,0,-12,52,36],
    [103,0,-14,47,32],[135,0,-14,42,29],[157,0,-15,32,22],[169,0,-12,15,13]
  ],face,p=>p.z<39?16:p.z<62?6:3);
  // Relaxed pant. The upper lip covers the canines and the tongue drapes
  // over the lower incisors. Shade its crease directly on the surface.
  surface(head,'z',[[32,0,-31,37,20],[61,0,-44,47,20],[88,0,-51,36,20],
    [110,0,-58,31,22],[132,0,-64,30,13],[149,0,-73,17,6]],0x1b0d10);
  surface(head,'z',[[30,0,-46,47,18],[64,0,-58,46,21],[99,0,-77,36,15],
    [131,0,-92,33,13],[150,0,-93,24,9],[156,0,-91,4,2]],p=>p.y< -74?dusty(p,.55):0x281e19,5);
  surface(head,'z',[[74,0,-58,28,11],[119,0,-64,31,12],[143,1,-68,28,11],
    [159,5,-78,29,14],[170,8,-97,28,16],[177,12,-116,24,12],[183,14,-124,16,8],[187,15,-125,1,1]],
    p=>{
      const centre=clamp((-p.y-68)*.24,0,14);
      const crease=Math.exp(-(((p.x-centre)/2.8)**2+((p.y+91)/24)**2));
      return new T.Color(0x76323c).lerp(new T.Color(0xbe5967),clamp((p.z-100)/76,0,1))
        .multiplyScalar(1-.24*crease);
    });
  oval(head,nose,0,-2,163,31,20,22);
  for(const s of [-1,1]){
    oval(head,lip,16*s,1,180,8,5,4).rotation.z=s*.3;
    surface(head,'z',[[55,s*41,-30,2,2],[72,s*44,-31,5,5],[94,s*36,-36,6,6],
      [114,s*31,-38,6,6],[135,s*24,-38,6,5],[150,s*14,-37,6,4],[157,0,-35,3,2]],0x1a1212);
    // Brow, almond-shaped eyes and small reflected highlights.
    const socket=oval(head,lip,s*44,19,62,16,9,7);
    socket.rotation.y=s*.55;socket.rotation.z=s*.23;
    oval(head,eye,s*44,19,66,11,9,7);
    oval(head,nose,s*44,19,70,6,6.5,4);
    oval(head,solid(0xfbf3da),s*44+2,22,73,1.9,1.8,1.6);
    line(head,lip,2.1,[s*33,17,69],[s*43,26,68],[s*54,27,62],[s*59,23,56]);
    // One semi-prick ear and one softer folded tip, both swept aft.
    const fold=s>0;
    surface(head,'y',[
      [37,s*60,-37,37,31],[71,s*75,-46,40,29],[104,s*85,-60,33,22],
      [126,s*92,-74,24,15],[fold?131:144,s*99,-87,14,8],[fold?134:153,s*104,-94,1,1]
    ],p=>p.z> -43&&p.y>69&&Math.abs(p.x)<91?0x65453d:charcoal,10);
    if(fold)surface(head,'z',[[-86,100,123,12,10],[-66,98,124,21,16],[-42,105,112,17,13],[-21,116,92,5,4]],charcoal,8);
  }
  return dog;
}
