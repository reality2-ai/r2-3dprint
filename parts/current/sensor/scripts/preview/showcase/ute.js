import * as T from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { sheepdog } from './sheepdog.js';
import { grime } from './surface.js';

// Local millimetres. The loaded hub sits 17 mm below the free tyre radius.
const scale=.925,axle=1540,hub=363,track=801,radius=380;
export const wheelSize=new T.Vector4(track,hub,axle,radius);

// One dirt field across the separate body panels.
function used(material,kind,origin){
  material.customProgramCacheKey=()=>kind;
  material.onBeforeCompile=shader=>{
    shader.uniforms.grime=grime;
    shader.uniforms.origin={value:origin};
    shader.uniforms.uteScale={value:scale};
    const vars='varying vec3 pUte;\n';
    shader.vertexShader=vars+'uniform vec3 origin; uniform float uteScale;\n'+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\npUte=(modelMatrix*vec4(position,1.)).xyz-origin; pUte/=uteScale;');
    shader.fragmentShader=vars+'uniform sampler2D grime;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec3 p=pUte;
      vec2 uv=vec2(p.z+.65*p.x,p.y+.37*p.x-.31*p.z);
      vec3 dust=texture2D(grime,uv/1980.).rgb;
      float blotch=texture2D(grime,uv.yx/680.).r;
      float streak=texture2D(grime,vec2(p.z+.61*p.x,p.y*.11)/490.).r;
      float grit=texture2D(grime,uv/625.).g;
      ${kind==='glass'?`
        // The wipers clear overlapping arcs in the road film on the screen.
        float h=(p.y-1190.)*1.55;
        float sweep=min(length(vec2(p.x-426.,h)),length(vec2(p.x+290.,h)));
        float film=p.z>400.?smoothstep(798.,840.,sweep):.25;
        diffuseColor.rgb+=vec3(.13,.095,.065)*film*dust.r;
        float edge=smoothstep(1205.,1360.,p.y)*(1.-smoothstep(1665.,1750.,p.y));
        float seats=1.-smoothstep(.5,1.4,length(vec2((abs(p.x)-397.)/207.,(p.y-1290.)/273.)));
        diffuseColor.rgb*=.44+.70*edge-.24*seats;
        diffuseColor.rgb+=vec3(.035,.048,.054)*smoothstep(1490.,1660.,p.y+45.*p.x/880.);

      `:`
        // Travel is +Z. Mud cakes the trailing lips and flaps, then fans
        // up and back across the bodywork, thinning with distance.
        vec2 behind=vec2(${axle}.,-${axle}.)-p.z;
        vec2 trail=max(behind-440.,0.);
        vec2 plume=smoothstep(vec2(85.),vec2(435.),behind)*exp(-trail/520.);
        float spray=max(plume.x,plume.y)*smoothstep(460.,795.,abs(p.x));
        float run=plume.x>plume.y?trail.x:trail.y;
        float rise=235.*(1.-exp(-run/470.));
        float dirtLine=735.+rise+300.*(dust.r-.5)+320.*(blotch-.5)+135.*(streak-.5);
        float splash=1.-smoothstep(dirtLine-230.,dirtLine+185.,p.y);
        float speck=smoothstep(.56,.82,grit)*smoothstep(.38,.68,blotch);
        float silt=.19*(1.-smoothstep(320.,650.,p.y));
        float mud=silt+spray*splash*(.76+.37*blotch+.23*streak)
                  +sqrt(spray)*speck*(1.-smoothstep(620.,1160.,p.y));
        vec3 earth=mix(vec3(.076,.045,.025),vec3(.32,.212,.115),dust.r);
        float haze=.04+.13*blotch+.09*streak+.045*grit;
        ${kind==='paint'?`
          diffuseColor.rgb*=.80+.23*dust.r+.10*streak;
          diffuseColor.rgb=mix(diffuseColor.rgb,earth,haze);
        `:kind==='bumper'?`
          // Chipped plating, horizontal scuffs and rain trails under the fixings.
          vec2 face=vec2(p.x,p.y+.68*(2695.-p.z));
          vec3 spots=texture2D(grime,face/1320.).rgb;
          float pits=texture2D(grime,face/365.).r;
          float chip=smoothstep(.69,.84,pits*.64+spots.r*.36+.12*spots.g);
          float foot=1.-smoothstep(537.,637.,p.y+53.*(blotch-.5));
          float rust=exp(-abs(abs(p.x)-322.)/19.)*step(p.y,631.);
          float scrape=texture2D(grime,vec2(p.x*.12,p.y)/380.).r;
          float nick=smoothstep(.72,.87,scrape+.12*grit)*smoothstep(.35,.66,blotch);
          mud=clamp(.08+foot*(.17+.61*blotch)+.46*speck+.15*streak,.0,.88);
          diffuseColor.rgb*=.61+.5*spots.r+.3*grit;
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.12,.051,.022),
            min(1.,chip*(.33+.68*foot)+rust*(.25+.46*blotch)));
          diffuseColor.rgb+=nick*vec3(.53,.51,.46);
        `:kind==='tyre'||kind==='tread'?`
          float radius=length(vec2(abs(p.z)-${axle}.,p.y-${hub}.));
          float cake=smoothstep(.35,.74,blotch+.21*(dust.r-.5));
          // Contact faces scrub clean. Dry clay remains down in the voids.
          float channel=1.-smoothstep(354.,379.,radius);
          mud=(.035+.55*cake+.085*grit)*(.13+.87*channel);
          ${kind==='tyre'?`
            // The bulging sidewall picks up splash, with a darker bead.
            float sidewall=smoothstep(239.,313.,radius)*(1.-smoothstep(331.,356.,radius));
            mud*=.23+.51*sidewall;
          `:''}
          diffuseColor.rgb*=.78+.37*grit;
        `:`
          // Turning tyres and rims carry a film around their full circumference.
          float radius=length(vec2(abs(p.z)-${axle}.,p.y-${hub}.));
          mud=mix(.57*mud,.20+.23*blotch,1.-smoothstep(373.,394.,radius));
          diffuseColor.rgb+=.045*grit*vec3(.86,.68,.51);
        `}
        diffuseColor.rgb=mix(diffuseColor.rgb,earth,clamp(mud,0.,.95));
      `}
    `);
    if(kind!=='glass')shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>',
      '#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+.65*mud+.18*blotch,.08,1.);');
  };
}

// Four rows of offset mud-terrain blocks. Wrap their footprints around
// the carcass and carry the outer lugs down onto the rounded shoulders.
// Share the mesh across each axle, with a different tread phase at the front.
function farmTread(){
  const vertices=[],indices=[],count=32,pitch=2*Math.PI/count;
  function lug(hand,angle,outline,shoulder){
    const base=vertices.length/3,n=outline.length;
    const cx=shoulder?90:29;
    // The root runs into the rubber and the top edge is worn round.
    for(const [size,r] of [[1.06,351],[1,radius-4],[.89,radius]]){
      for(const [u,v] of outline){
        const x=cx+size*(u-cx),a=angle+size*v/radius;
        const roll=Math.max(0,x-103);
        const depth=r-.044*roll*roll;
        vertices.push(hand*x,depth*Math.cos(a),depth*Math.sin(a));
      }
    }
    for(let i=0;i<2*n;i++){
      const a=base+i,b=a+(i%n===n-1 ? 1-n : 1);
      indices.push(a,b,a+n,b,b+n,a+n);
    }
    const top=base+2*n;
    for(const face of T.ShapeUtils.triangulateShape(outline.map(([x,y])=>new T.Vector2(x,y)),[]))
      indices.push(...face.map(j=>top+j));
  }
  for(let i=0;i<count;i++)for(const hand of [-1,1]){
    const a=(i+(hand===1 ? .48 : 0))*pitch;
    const long=(i%2===0)===(hand===1);
    // Broad shoulders with alternating notches and bent centre bars.
    const end=long?131:123;
    lug(hand,a,[[66,-23],[98,-28],[end,-20],[end,21],[107,25],[95,16],[88,26],[65,23]],true);
    lug(hand,a+.23*pitch,[[6,-13],[31,-28],[52,-27],[54,-5],[43,0],[54,5],[51,20],[29,20],[7,31]],false);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  geo.setIndex(indices);
  // Split the edges before computing normals so each lug has crisp flanks.
  return geo.toNonIndexed();
}

// Deform the rubber in axle coordinates, after rotating the tread into
// position. Move the roots with the blocks so the grooves stay open.
function loaded(geometry){
  const v=geometry.attributes.position;
  for(let i=0;i<v.count;i++){
    const x=v.getX(i),y=v.getY(i),z=v.getZ(i);
    if(y>=0)continue;
    const r=Math.hypot(y,z);
    const squash=Math.max(0,-radius*y/r-hub);
    const flex=T.MathUtils.smoothstep(r,230,350);
    const bulge=10*Math.exp(-(z*z/23000+((r-309)/40)**2));
    v.setXYZ(i,x*(1+bulge/130),y+flex*squash,z);
  }
  geometry.computeVertexNormals();
  return geometry;
}

// A fictional front plate with a grubby bottom edge and two screw heads.
function frontPlate(){
  const canvas=document.createElement('canvas');
  canvas.width=720;canvas.height=240;
  const ctx=canvas.getContext('2d');
  const enamel=ctx.createLinearGradient(0,0,0,240);
  enamel.addColorStop(0,'#e0ddd0');enamel.addColorStop(.7,'#e7e4da');enamel.addColorStop(1,'#b7a588');
  ctx.fillStyle=enamel;ctx.fillRect(0,0,720,240);
  ctx.strokeStyle='#605e52';ctx.lineWidth=5;ctx.strokeRect(6,6,708,228);
  ctx.fillStyle='#1a1b19';ctx.font='bold 204px sans-serif';ctx.textAlign='center';
  for(const [i,c] of [...'CRUMPY'].entries())ctx.fillText(c,85+110*i,194,108);
  for(const x of [166,554]){
    ctx.beginPath();ctx.arc(x,24,7,0,Math.PI*2);ctx.fill();
  }
  const map=new T.CanvasTexture(canvas);
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
  return new T.MeshStandardMaterial({map,roughness:.59});
}

// Shallow, skewed creases in the near door and tray. Displace the skin
// itself so highlights follow the dents when the camera moves.
function dent(y,z){
  function crease(cy,cz,width,height,tilt,depth){
    const u=(z-cz)/width,v=(y-cy-tilt*(z-cz))/height;
    const r=u*u+v*v;
    return depth*(1-.65*r)*Math.exp(-r);
  }
  return crease(917,392,165,49,-.21,21)+crease(874,513,78,35,.05,8)
        +crease(880,-792,101,122,.36,28)+crease(982,-1950,156,54,.14,17);
}

// Illustrative NZ single-cab ute. Local +Z points along the left-hand lane.
export function ute(){
  const truck=new T.Group();
  const finish=(color,metalness=.08,roughness=.6)=>new T.MeshStandardMaterial({color,metalness,roughness,side:T.DoubleSide});
  const paint=finish(0xad271b,.17,.37), trim=finish(0x191e22), rubber=finish(0x17191a,0,.91);
  const glass=finish(0x33434b,.45,.15), alloy=finish(0xaab0af,.77,.34), dark=finish(0x353b40,.48,.4);
  const light=finish(0xdfe5e2,.38,.18), red=finish(0xa3161d,.28,.28),amber=finish(0xe58020);
  used(paint,'paint',truck.position);
  used(glass,'glass',truck.position);
  for(const mat of [trim,rubber,alloy,dark])used(mat,'trim',truck.position);
  function mesh(geometry,mat,x=0,y=0,z=0){
    const obj=new T.Mesh(geometry,mat);
    obj.position.set(x,y,z);
    obj.castShadow=obj.receiveShadow=true;
    truck.add(obj);return obj;
  }
  function box(mat,x,y,z,w,h,d,r=0){
    return mesh(r?new RoundedBoxGeometry(w,h,d,2,r):new T.BoxGeometry(w,h,d),mat,x,y,z);
  }
  function pipe(mat,r,...points){
    const path=new T.CatmullRomCurve3(points.map(p=>new T.Vector3(...p)),false,'catmullrom',.22);
    return mesh(new T.TubeGeometry(path,points.length*4,r,9,false),mat);
  }
  // Smooth, crowned panels between longitudinal sections, including
  // the curved windscreen, bonnet shoulders and the swept wheel arches.
  function skin(mat,rows){
    const geo=new T.BufferGeometry(),n=rows[0].length,triangles=[];
    for(let i=1;i<rows.length;i++)for(let j=1;j<n;j++){
      const a=(i-1)*n+j-1;
      triangles.push(a,a+n,a+1,a+1,a+n,a+n+1);
    }
    geo.setAttribute('position',new T.Float32BufferAttribute(rows.flat(2),3));
    geo.setIndex(triangles);geo.computeVertexNormals();
    return mesh(geo,mat);
  }
  const range=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n));
  const sides=[-1,1],lugCount=5;
  const carcass=finish(0x131516,0,.91),blocks=finish(0x282729,0,.84);
  used(carcass,'tyre',truck.position);
  used(blocks,'tread',truck.position);
  const profile=[[207,115],[229,125],[246,128],[269,130],[278,129],[281,126],
    [284,130],[304,130],[327,126],[346,119],[356,109],[360,94],[361,0]];
  const tyre=loaded(new T.LatheGeometry([...profile,...profile.slice(0,-1).reverse().map(([r,x])=>[r,-x])]
    .map(([r,x])=>new T.Vector2(r,x)),112).rotateZ(Math.PI/2));
  const tread=farmTread(),front=loaded(tread.clone().rotateX(.07));
  loaded(tread);
  const bead=[[243,4,128],[313,3,127]].map(([r,d,x])=>
    loaded(new T.TorusGeometry(r,d,10,80).rotateY(Math.PI/2).translate(x,0,0)));
  box(trim,0,509,0,1280,480,4840,100);
  box(trim,0,888,1104,1580,354,2744,110);
  for(const side of sides){
    for(const z of [-axle,axle]){
      const disk=(mat,r,w,x)=>{mesh(new T.CylinderGeometry(r,r,w,48),mat,side*x,hub,z).rotation.z=Math.PI/2};
      const ring=(mat,r,d,x)=>{mesh(new T.TorusGeometry(r,d,10,48),mat,side*x,hub,z).rotation.y=Math.PI/2};
      mesh(tyre,carcass,side*track,hub,z);
      mesh(z>0?front:tread,blocks,side*track,hub,z);
      for(const band of bead)mesh(band,carcass,side*track,hub,z).scale.x=side;
      disk(trim,228,251,track);disk(alloy,207,265,track);
      ring(alloy,207,15,936);ring(dark,147,12,938);disk(dark,73,303,track);
      for(let i=0;i<lugCount;i++){
        const a=2*Math.PI*i/lugCount;
        mesh(new T.CylinderGeometry(15,15,18,6),dark,side*942,hub+Math.cos(a)*103,z+Math.sin(a)*103).rotation.z=Math.PI/2;
      }
      box(rubber,side*830,339,z-453,232,272,36).rotation.x=-.09;
      const arch=range(40,t=>Math.PI*t);
      skin(trim,arch.map(a=>[409,440,481].map((r,i)=>[side*[934,974,944][i],402+r*Math.sin(a),z+r*Math.cos(a)])));
      skin(rubber,arch.map(a=>[708,937].map(x=>[side*x,402+409*Math.sin(a),z+409*Math.cos(a)])));
    }
    for(const [start,end] of [[-2630,-370],[-324,2495]]){
      skin(paint,range(230,t=>{
        const z=start+(end-start)*t,dist=Math.abs(Math.abs(z)-axle);
        const low=402+Math.sqrt(Math.max(0,443**2-dist**2));
        const top=z<0?1250:1250-194*(z/2500)**3;
        const x=912+40*Math.exp(-(dist**2)/246000)-89*Math.max(0,(Math.abs(z)-2260)/370)**2;
        const panel=range(side>0?32:2,u=>[
          2*(1-u)-5*Math.sin(Math.PI*u),T.MathUtils.lerp(low+60,top-143,u)
        ]);
        return [[-57,low],[-11,low+19],...panel,[6,top-96],[2,top-67],[-26,top-14],[-70,top],[-150,top]]
          .map(([dx,y])=>[side*(x+dx)-(side>0?dent(y,z):0),y,z]);
      }));
    }
  }
  // Tray, liner, wheel tubs and brushed sports bar.
  box(trim,0,869,-1490,1690,106,2240,42);
  for(let i=-7;i<=7;i++)box(dark,i*98,929,-1490,44,14,2170);
  for(const s of sides){
    box(trim,s*785,1080,-1490,105,352,2210,34);
    box(trim,s*707,963,-1580,251,235,864,90);
    box(dark,s*849,1251,-1490,124,26,2250,12);
    box(red,s*813,905,-2614,139,475,88,36);
    box(light,s*813,902,-2660,128,76,9);
  }
  box(paint,0,842,-2581,1602,802,145,54);
  box(trim,0,1149,-2659,264,61,19,9);
  box(alloy,0,462,-2620,1828,133,172,39);
  // Single cab and long, pressed-steel wellside, inspired by the early
  // red Hilux. The windscreen and roof both have a slight crown.
  box(paint,0,1124,463,1741,231,1464,51);
  box(paint,0,1478,-267,1580,550,93,43);
  skin(glass,range(14,v=>range(24,u=>{
    const a=2*u-1;
    return [a*(850-112*v),1219+526*v+19*v*(1-a*a),1230-521*v-71*a*a+23*Math.sin(Math.PI*v)];
  })));
  skin(paint,range(14,v=>range(24,u=>{
    const a=2*u-1;
    return [754*a,1764+40*(1-a*a)+16*Math.sin(Math.PI*v)-32*a**8,-300+1035*v-62*a*a*v];
  })));
  for(const s of sides){
    const A=[s*860,1232,1162],B=[s*740,1745,640],C=[s*739,1740,-245],D=[s*868,1234,-252];
    skin(glass,range(8,v=>range(14,u=>{
      const z=-200*(1-u)+(1166-523*v)*u;
      return [s*(860-117*v+6*Math.sin(v*Math.PI)),1231+505*v,z];
    })));
    skin(paint,[[D,[s*868,1234,-60]],[C,[s*740,1740,-88]]]);
    pipe(trim,37,A,B,C,D);
    pipe(paint,41,A,[s*792,1551,842],B,[s*714,1759,-124],C,D);
    pipe(trim,16,[s*865,1224,765],[s*743,1737,622]);
    pipe(trim,19,A,D);
    pipe(trim,19,[s*850,1183,761],[s*1038,1271,743],[s*1040,1369,741]);
    box(trim,s*1040,1382,726,163,185,69,28);
    box(alloy,s*1040,1382,692,139,161,9,4);
    pipe(trim,10,[s*94,1255,1213],[s*337,1263,1199],[s*741,1261,1159]);
    // Door seams, bright handles and the period rub strip.
    for(const z of [-82,1167])pipe(trim,6,[s*897,z<0?431:830,z],[s*925,915,z],[s*902,1221,z]);
    box(trim,s*924,1146,117,19,66,188,9);
    box(alloy,s*942,1150,117,31,35,172,13);
    for(const [z,len] of [[-645,800],[382,1253],[2222,320]]){
      box(trim,s*925,732,z,12,47,len);
      box(alloy,s*934,740,z,9,11,len);
    }
    // Tie rail and hooks on the outside of the tray.
    pipe(dark,12,[s*907,1180,-393],[s*951,1180,-431],[s*955,1180,-2460],[s*896,1180,-2548]);
    for(let i=0;i<5;i++)pipe(dark,12,[s*950,1180,-466-479*i],[s*958,1100,-466-479*i],[s*977,1112,-466-479*i]);
  }
  box(glass,0,1496,-316,1358,397,15,6);
  for(const s of sides){
    pipe(trim,12,[s*772,1278,1123],[s*488,1268,1168],[s*92,1261,1198]);
    box(amber,s*905,960,2200,17,55,107,7);
  }
  // Steel headboard with an open mesh guard.
  for(const s of sides)box(dark,s*791,1500,-420,43,580,43);
  for(const y of [1300,1500,1775])box(dark,0,y,-420,1620,29,34);
  for(let i=-4;i<=4;i++)box(dark,i*165,1531,-420,16,450,16);
  // Shallow pressed reflector, bulb and rubber gasket behind a curved
  // fluted lens. Keep the glass out of the depth and shadow maps.
  const reflector=finish(0xd2d1c6,.92,.17);
  reflector.envMapIntensity=1.32;
  const lens=new T.MeshStandardMaterial({
    color:0xc0d4d7,roughness:.105,metalness:.26,transparent:true,opacity:.28,
    depthWrite:false,envMapIntensity:1.75,side:T.DoubleSide,forceSinglePass:true
  });
  const signal=lens.clone();
  signal.color.setHex(0xf78115);
  signal.opacity=.71;
  signal.roughness=.21;
  const amberBacking=finish(0x944013,.55,.3);
  function indicator(x,y,z,width,height){
    const cover=skin(signal,range(64,t=>range(8,s=>{
      const crown=3*Math.sin(s*Math.PI)*Math.sin(t*Math.PI);
      return [x+width*(t-.5),y+height*(s-.5),z+crown+.88*Math.cos(t*32*Math.PI)];
    })));
    cover.castShadow=cover.receiveShadow=false;
  }
  function headlamp(x){
    const y=885;
    box(trim,x,y,2603,288,239,22,14);
    const surround=(mat,w,h,z,r)=>{
      // The back of the headlamp is above the grille. Only the rim
      // projects forward to the glass.
      const rows=range(80,t=>{
        const a=2*Math.PI*t;
        const u=Math.cos(a),v=Math.sin(a),q=(u**12+v**12)**(-1/12);
        return r.map(([offset,depth])=>[x+u*q*(w+offset),y+v*q*(h+offset),z+depth]);
      });
      skin(mat,rows);
    };
    surround(alloy,130,106,2658,[[10,-49],[10,-7],[7,-1],[3,0],[-6,-3],[-10,-9]]);
    surround(trim,119,95,2656,[[5,-9],[5,0],[-2,1],[-5,-4]]);
    skin(reflector,range(80,t=>{
      const a=2*Math.PI*t,u=Math.cos(a),v=Math.sin(a);
      return range(8,s=>{
        const r=.12+.88*s,q=1+r*r*((u**10+v**10)**(-.1)-1);
        return [x+u*q*r*117,y+v*q*r*94,2616+38*r*r+1.35*Math.cos(20*a)*r];
      });
    }));
    const bulb=mesh(new T.SphereGeometry(22,20,12),dark,x,y,2628);
    bulb.scale.set(1,.88,.85);
    mesh(new T.SphereGeometry(14,16,10),reflector,x,y,2638);
    const cover=skin(lens,range(96,t=>range(16,s=>{
      const u=2*t-1,v=2*s-1;
      const crown=9*(1-u*u)*(1-v*v);
      const flutes=(1.1+.45*v)*Math.cos(t*32*Math.PI)+.36*Math.cos(s*8*Math.PI);
      return [x+118*u,y+94*v,2657+crown+flutes];
    })));
    cover.castShadow=cover.receiveShadow=false;
  }
  // A squared bonnet and rectangular headlights above a narrow bumper.
  skin(paint,range(20,v=>range(32,u=>{
    const a=2*u-1;
    return [a*(871-63*v*v),1259-140*v*v-22*v-27*a*a+11*Math.exp(-(((Math.abs(a)-.79)*12)**2)),1153+1417*v-57*a*a*v];
  })));
  box(paint,0,794,2387,1746,575,364,88);
  box(trim,0,871,2565,1666,348,76,36);
  for(let i=0;i<5;i++)box(dark,0,737+i*66,2605,1070,25,24,6);
  box(trim,0,868,2620,402,109,20);
  // Rolled steel bar with a buckled lower lip and a shallow parking dent.
  const steel=finish(0x999b95,.68,.39);
  used(steel,'bumper',truck.position);
  const channel=[[700,2517],[701,2651],[697,2674],[689,2685],[678,2690],
    ...range(18,t=>[674-111*t,2691+5*Math.sin(Math.PI*t)]),
    [552,2690],[540,2680],[535,2660],[535,2520]];
  skin(steel,range(154,t=>{
    const x=1800*t-900;
    return channel.map(([y,z])=>{
      const near=Math.exp(-(((x-429)/117)**2+((y-586-.18*(x-429))/47)**2));
      const bent=Math.exp(-(((x+769)/135)**2+((y-554)/60)**2));
      return [x,y+15*bent+4*near,z-29*near-24*bent-10*(x/900)**6];
    });
  }));
  box(trim,0,600,2699,392,147,14);
  for(const s of sides){
    headlamp(s*687);
    box(amberBacking,s*850,879,2584,66,190,104,13);
    indicator(s*850,879,2638,58,179);
    box(trim,s*898,619,2558,104,178,295,26);
    box(trim,s*636,616,2694,222,79,20,10);
    box(amberBacking,s*636,616,2703,201,62,14,7);
    indicator(s*636,616,2712,195,57);
    for(const dx of [-87,87])mesh(new T.CylinderGeometry(5,5,6,10),dark,s*636+dx,616,2715).rotation.x=Math.PI/2;
    for(const x of [322,793]){
      mesh(new T.CylinderGeometry(20,20,12,20),dark,s*x,631,2694).rotation.x=Math.PI/2;
      mesh(new T.CylinderGeometry(14,14,15,6),steel,s*x,631,2700).rotation.x=Math.PI/2;
    }
    box(light,0,602,s>0?2708:-2664,359,124,14,7);
  }
  mesh(new T.PlaneGeometry(353,118),frontPlate(),0,602,2716);
  // Soft tyre contact and occlusion beneath the chassis supplement the sun shadow.
  const shadow=new T.ShaderMaterial({
    transparent:true,depthWrite:false,
    vertexShader:`varying vec2 st;
      void main(){st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec2 st;
      void main(){
        vec2 p=abs((st-.5)*vec2(2950.,6120.));
        float d=length(max((p-vec2(684.,2130.))/vec2(613.,850.),0.));
        float wheel=length((p-vec2(${track}.,${axle}.))/vec2(300.,385.));
        gl_FragColor=vec4(.009,.007,.005,.66*(1.-smoothstep(.03,1.,d))+.30*(1.-smoothstep(.18,1.,wheel)));
      }`
  });
  const contact=mesh(new T.PlaneGeometry(2950,6120),shadow,0,3,0);
  contact.rotation.x=-Math.PI/2;
  contact.castShadow=contact.receiveShadow=false;
  truck.add(sheepdog());
  truck.scale.setScalar(scale);
  return truck;
}
