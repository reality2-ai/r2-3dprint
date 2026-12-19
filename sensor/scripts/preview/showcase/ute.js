import * as T from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { sheepdog } from './sheepdog.js';
import { grime } from './surface.js';

// One dirt field across the separate body panels, in local millimetres.
const scale=.925,axle=1540;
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
        `:`
          // Turning tyres and rims carry a film around their full circumference.
          float radius=length(vec2(abs(p.z)-${axle}.,p.y-380.));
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
  box(trim,0,509,0,1390,480,4840,100);
  box(trim,0,888,1104,1580,354,2744,110);
  for(const side of sides){
    for(const z of [-axle,axle]){
      const disk=(mat,r,w,x)=>{mesh(new T.CylinderGeometry(r,r,w,48),mat,side*x,380,z).rotation.z=Math.PI/2};
      const ring=(mat,r,d,x)=>{mesh(new T.TorusGeometry(r,d,10,48),mat,side*x,380,z).rotation.y=Math.PI/2};
      disk(rubber,375,238,801);ring(rubber,338,38,890);ring(rubber,310,17,911);
      disk(trim,228,251,801);disk(alloy,207,265,801);
      ring(alloy,207,15,936);ring(dark,147,12,938);disk(dark,73,303,801);
      for(let i=0;i<lugCount;i++){
        const a=2*Math.PI*i/lugCount;
        mesh(new T.CylinderGeometry(15,15,18,6),dark,side*942,380+Math.cos(a)*103,z+Math.sin(a)*103).rotation.z=Math.PI/2;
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
  // A squared bonnet and rectangular headlights above a narrow bumper.
  skin(paint,range(20,v=>range(32,u=>{
    const a=2*u-1;
    return [a*(871-63*v*v),1259-140*v*v-22*v-27*a*a+11*Math.exp(-(((Math.abs(a)-.79)*12)**2)),1153+1417*v-57*a*a*v];
  })));
  box(paint,0,794,2387,1746,575,364,88);
  box(trim,0,871,2565,1666,348,76,36);
  for(let i=0;i<5;i++)box(dark,0,737+i*66,2605,1070,25,24,6);
  box(trim,0,868,2620,402,109,20);
  box(alloy,0,619,2604,1846,163,174,34);
  box(trim,0,600,2695,392,147,14);
  for(const s of sides){
    box(alloy,s*687,885,2609,282,235,37,16);
    box(light,s*687,885,2630,238,195,18,9);
    box(amber,s*843,879,2584,66,190,92,18);
    box(trim,s*898,619,2558,104,178,295,26);
    box(amber,s*636,616,2691,203,67,18,8);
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
        float wheel=length((p-vec2(801.,1540.))/vec2(300.,385.));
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
