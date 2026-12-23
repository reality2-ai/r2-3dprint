import * as T from 'three';
import { paving } from './paving.js';
import { ute } from './ute.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

// Lighting and scenery are separate from the mechanical assembly. Coordinates in mm.
export function setting(scene,renderer,plate) {
  const room = new RoomEnvironment();
  const pmrem = new T.PMREMGenerator(renderer);
  const studioEnv = pmrem.fromScene(room,0.025,0.1,100).texture;
  room.dispose();
  const bg=document.createElement('canvas');
  bg.width=1600; bg.height=1200;
  const ctx=bg.getContext('2d');
  const grad=ctx.createRadialGradient(990,500,20,990,500,1110);
  grad.addColorStop(0,'#ffffff');grad.addColorStop(.65,'#eef3f1');grad.addColorStop(1,'#d7e3df');
  ctx.fillStyle=grad;ctx.fillRect(0,0,bg.width,bg.height);
  const backdrop = new T.CanvasTexture(bg);
  backdrop.colorSpace=T.SRGBColorSpace;
  const key = new T.DirectionalLight(0xfff3dc);
  const rim = new T.DirectionalLight(0xd6edff);
  const sky = new T.HemisphereLight(0xe5f4ff,0xe4daca);
  const site=new T.Group();
  scene.add(key,key.target,rim,sky,site);
  key.castShadow=true;
  key.shadow.mapSize.set(2048,2048);
  key.shadow.bias=-.00012;
  key.shadow.normalBias=.15;
  key.shadow.radius=2;
  rim.position.set(-440,360,-650);
  // Derive the physical contact plane from the actual rear face of the fitted steel plate.
  const bounds=new T.Box3().setFromObject(plate);
  const wall=bounds.min.x;
  const front=bounds.max.x;
  const load = new T.TextureLoader();
  let lake, ready, vehicle;
  async function build(){
    const [stone,normal,skyMap]=await Promise.all(['diff','nor_gl','lakeside'].map(k=>load.loadAsync(assets[k])));
    for(const t of [stone,normal]){
      t.wrapS=t.wrapT=T.RepeatWrapping;
      t.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),8);
    }
    stone.colorSpace=skyMap.colorSpace=T.SRGBColorSpace;
    skyMap.mapping=T.EquirectangularReflectionMapping;
    const env=document.createElement('canvas');
    env.width=1024;env.height=512;
    env.getContext('2d').drawImage(skyMap.image,0,0,env.width,env.height);
    lake=new T.CanvasTexture(env);
    lake.colorSpace=T.SRGBColorSpace;lake.mapping=T.EquirectangularReflectionMapping;
    // Separate the background and the smaller prefiltered reflection probe.
    // A panorama outside the bridge follows the camera, not the sensor.
    skyMap.mapping=T.UVMapping;
    skyMap.wrapS=T.RepeatWrapping;
    const width=10600, centre=wall-width/2, length=132000, waterLevel=-4950;
    const water=new T.Mesh(new T.SphereGeometry(33500,40,26),new T.ShaderMaterial({
      side:T.BackSide,depthWrite:false,
      uniforms:{pano:{value:skyMap},midline:{value:centre},level:{value:waterLevel}},
      vertexShader:`
        varying vec3 direction;
        void main(){direction=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position.z=gl_Position.w;}
      `,
      fragmentShader:`
        uniform sampler2D pano;
        uniform float midline,level;
        float hash(vec2 p){
          vec3 v=fract(p.xyx*vec3(.1031,.1030,.0973));
          v+=dot(v,v.yzx+33.33);
          return fract((v.x+v.y)*v.z);
        }
        float noiseAt(vec2 p){
          vec2 a=floor(p),t=fract(p);
          t=t*t*(3.-2.*t);
          return mix(mix(hash(a),hash(a+vec2(1,0)),t.x),
                     mix(hash(a+vec2(0,1)),hash(a+1.),t.x),t.y)-.5;
        }
        varying vec3 direction;
        void main(){
          vec3 v=normalize(direction);
          float u=.591+atan(v.x,-v.z)*.086+.068;
          float y=asin(v.y);
          vec2 uv=vec2(u,.5+y*.235);
          vec3 c=textureLod(pano,uv,1.55).rgb;
          c*=mix(vec3(.27,.49,.50),vec3(1.08,1.04,1.),smoothstep(-.18,.06,y));
          // Intersect the view ray with the river in world space. Shadows
          // and the broken reflection stay attached to the deck when orbiting.
          if(v.y<-.025){
            vec3 p=cameraPosition+v*((level-cameraPosition.y)/v.y);
            vec2 q=vec2(p.x-midline,p.z);
            // Cross ripples at three wavelengths, fading the short waves in the distance.
            vec2 flow=q/vec2(177.,480.);
            float swell=noiseAt(flow*.34);
            float chop=noiseAt(flow+2.*swell);
            float ripple=noiseAt(flow*vec2(2.8,2.1)+chop)*(1.-smoothstep(.18,.74,fwidth(flow.x)));
            vec2 waves=vec2(chop+ripple*.64,swell+ripple);
            vec2 r=q+waves*240.;
            float fromPier=length(max(abs(vec2(abs(r.x)-3200.,mod(r.y,12000.)-6000.))-vec2(810.,485.),0.));
            vec2 mirrored=r+(-level-320.)*v.xz/max(-v.y,.12)+waves*1850.;
            float deck=1.-smoothstep(4560.,6020.,abs(mirrored.x));
            float shade=1.-smoothstep(4820.,5740.,abs(q.x-level*.68));
            float fresnel=pow(1.+v.y,3.);
            vec3 river=mix(vec3(.040,.132,.148),vec3(.16,.29,.36),fresnel);
            river+=c*.32+(.15+fresnel*.13)*vec3(.5,.85,1.)*(waves.x+.43*waves.y);
            river+=.55*smoothstep(.44,.71,chop+ripple*.75);
            river*=1.-shade*.48;
            river=mix(river,vec3(.025,.055,.06)+waves.y*.046,deck*.57);
            river*=.5+.5*smoothstep(0.,780.,fromPier);
            river+=.12*(1.-smoothstep(0.,155.,fromPier));
            c=mix(c,river,smoothstep(.035,.18,-v.y));
          }
          gl_FragColor=vec4(c,1.);
        }
      `,toneMapped:false
    }));
    water.frustumCulled=false;water.renderOrder=100;
    site.add(water);
    const concrete=paving('concrete',0xb9ada0,stone);
    const steel=new T.MeshStandardMaterial({color:0xc9c9c5,metalness:.5,roughness:.48,normalMap:normal,normalScale:new T.Vector2(.22,.22)});
    steel.onBeforeCompile=shader=>{
      shader.uniforms.zincPattern={value:stone};
      shader.fragmentShader='uniform sampler2D zincPattern;\n'+shader.fragmentShader.replace('#include <color_fragment>',
        `#include <color_fragment>
          float speck=texture2D(zincPattern,vNormalMapUv).r;
          diffuseColor.rgb*=.58+speck;
          diffuseColor.rgb*=.92+.25*texture2D(zincPattern,vNormalMapUv*5.).r;`);
    };
    const zinc=new T.MeshStandardMaterial({color:0xd5d3c7,metalness:.85,roughness:.28});
    function object(geo,material,x,y,z){
      const obj=new T.Mesh(geo,material); obj.position.set(x,y,z);
      obj.castShadow=true;obj.receiveShadow=true;site.add(obj);return obj;
    }
    function bar(x,y,z,w,h,l,r=2,mat=steel){
      // Keep triangles local for the close camera, especially on the kerb.
      const geometry=l===length ? new T.BoxGeometry(w,h,l,1,1,44)
        :r?new RoundedBoxGeometry(w,h,l,1,r):new T.BoxGeometry(w,h,l);
      if(mat===steel){
        const {uv,position:v,normal:n}=geometry.attributes;
        for(let i=0;i<v.count;i++){
          const a=Math.abs(n.getX(i))>.55;
          const horizontal=Math.abs(n.getY(i))>.55;
          const span=210;
          uv.setXY(i,((a||horizontal)?v.getZ(i):v.getX(i))/span+.32,(horizontal?v.getX(i):v.getY(i))/span+.635);
        }
      }
      return object(geometry,mat,x,y,z);
    }
    // The original kerb stays flush with the bracket. The deck runs in Z
    // with a footpath behind each railing and an asphalt carriageway between.
    const road=paving('road',0x36383a,stone);
    const soffit=paving('concrete',0x797872,stone);
    const pavement=paving('concrete',0xaaa8a0,stone);
    const stripe=paving('stripe',0xdad5bf,stone);
    const joint=new T.MeshStandardMaterial({color:0x343839});
    bar(centre,-166,0,width-405,212,length,12,concrete);
    bar(centre,-30,0,8000,60,length,0,road);
    // Wide outside lines, broken centre line and expansion joints.
    for(let i=-5;i<=5;i++)bar(centre,2,12000*i,105,4,3000,0,stripe);
    for(const s of [-1,1]){
      bar(centre+s*3650,2,0,110,4,length,0,stripe);
      bar(centre+s*4500,3,0,1000,126,length,7,pavement);
      bar(centre+s*4060,5,0,120,130,length,6,concrete);
      bar(centre+s*5150,19,0,300,176,length,6,concrete);
      for(const h of [194,1070])bar(centre+s*5175,h,0,42,36,length);
      // Repeat one section of galvanised railing along both sides.
      const repeat=(geo,mat,y,spacing,offset=0,x=5175)=>{
        const n=Math.floor((length/2-300)/spacing);
        const run=new T.InstancedMesh(geo,mat,2*n+1);
        const matrix=new T.Matrix4();
        for(let i=-n;i<=n;i++)run.setMatrixAt(i+n,matrix.makeTranslation(centre+s*x,y,185+i*spacing+offset));
        run.castShadow=run.receiveShadow=true;
        site.add(run);
      };
      for(let i=-4;i<=5;i++)if(i)repeat(new T.BoxGeometry(20,860,20),steel,620,1550,155*i);
      repeat(new RoundedBoxGeometry(60,962,60,1,2),steel,590,1550);
      repeat(new T.BoxGeometry(145,14,165),steel,114,1550);
      for(const dz of [-61,61])repeat(new T.CylinderGeometry(11,11,12,6),zinc,127,1550,dz,5222);
      repeat(new T.BoxGeometry(1000,3,10),joint,66,3100,0,4500);
    }
    // Loose gravel is concentrated in the gutters, outside the tyre paths.
    const gravel=new T.InstancedMesh(new T.IcosahedronGeometry(1),joint,1350);
    let seed=17;
    const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    for(let i=0;i<gravel.count;i++){
      const size=4+random()**3*24;
      const matrix=new T.Matrix4().makeScale(size,size*.53,size*1.22);
      matrix.setPosition(centre+(i%2?1:-1)*(3985-350*random()**3),3,36000*random()-18000);
      gravel.setMatrixAt(i,matrix);
      gravel.setColorAt(i,new T.Color().setScalar(.4+random()*4));
    }
    site.add(gravel);
    // Longitudinal concrete girders sit on bearing pads on the pier caps.
    for(let x=-4500;x<=4500;x+=2250){
      bar(centre+x,-358,0,746,172,length,13,soffit);
      bar(centre+x,-655,0,285,452,length,10,soffit);
      bar(centre+x,-954,0,555,188,length,18,soffit);
    }
    for(let z=-54000;z<=54000;z+=12000){
      bar(centre,4,z,7998,8,45,0,joint);
      for(let x=-4500;x<=4500;x+=2250)bar(centre+x,-1093,z,504,90,520,4,joint);
      bar(centre,-1478,z,10080,680,1080,36,concrete);
      for(const s of [-1,1]){
        const x=centre+s*3200;
        bar(x,-3370,z,1650,3160,990,225,concrete);
        bar(x,-1910,z,2010,246,1030,55,soffit);
        bar(x,waterLevel+76,z,1680,152,1020,218,soffit);
      }
    }
    // Looking toward +Z, +X is the driver's left. Leave the sensor in clear view.
    vehicle=ute();
    vehicle.position.set(centre+1830,0,-5730);
    site.add(vehicle);
    // Outermost pairs of Ø8.6 anchor holes on the 210 × 70 plate.
    for(const z of [-90,90])for(const y of [bounds.min.y+10,bounds.max.y-10]){
      for(const [r,depth,offset,sides] of [[8,1.6,.8,40],[7.4,5,4.1,6],[4,3,8,32]]){
        object(new T.CylinderGeometry(r,r,depth,sides),zinc,front+offset,y,z).rotation.z=-Math.PI/2;
      }
    }
  }
  return {
    get vehicle(){return site.visible?vehicle:null},
    loadBridge:()=>ready??=build(),
    light(bridge,exploded,centre){
      site.visible=bridge;
      scene.background=bridge?null:backdrop;
      scene.environment=bridge?lake:studioEnv;
      scene.backgroundBlurriness=bridge?.024:0;
      scene.backgroundIntensity=bridge?1.05:1;
      scene.environmentIntensity=bridge?.79:.46;
      scene.backgroundRotation.y=scene.environmentRotation.y=bridge?-2.23:0;
      scene.fog=bridge?new T.FogExp2(0xa2bdc1,.0000115):null;
      key.intensity=bridge?3.15:2.05;
      sky.intensity=bridge?.59:.42;rim.intensity=bridge?.28:1.5;
      // Keep the full bridge in the shadow map at every zoom level.
      key.shadow.normalBias=bridge?5:.15;
      key.shadow.bias=bridge?-.00032:-.00012;
      const half=bridge?18700:exploded?630:310;
      const cam=key.shadow.camera;
      Object.assign(cam,{left:-half,right:half,top:half,bottom:-half,near:100,far:bridge?58000:4500});
      cam.updateProjectionMatrix();
      if(bridge)key.target.position.set(-4100,-750,0);
      else key.target.position.copy(centre);
      key.position.set(990,1450,bridge?560:920).multiplyScalar(bridge?16:1).add(key.target.position);
      renderer.toneMappingExposure=1.08;
    }
  };
}
