import * as T from 'three';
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
  let lake, ready;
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
    const water=new T.Mesh(new T.SphereGeometry(33500,40,26),new T.ShaderMaterial({
      side:T.BackSide,depthWrite:false,
      uniforms:{pano:{value:skyMap}},
      vertexShader:`
        varying vec3 direction;
        void main(){direction=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);}
      `,
      fragmentShader:`
        uniform sampler2D pano;
        varying vec3 direction;
        void main(){
          vec3 v=normalize(direction);
          float u=.591+atan(v.x,-v.z)*.086+.068;
          float y=asin(v.y);
          vec2 uv=vec2(u,.5+y*.235);
          vec3 c=textureLod(pano,uv,1.55).rgb;
          c*=mix(vec3(.27,.49,.50),vec3(1.08,1.04,1.),smoothstep(-.18,.06,y));
          gl_FragColor=vec4(c,1.);
        }
      `,toneMapped:false
    }));
    water.frustumCulled=false;water.renderOrder=100;
    site.add(water);
    const concrete=new T.MeshStandardMaterial({map:stone,normalMap:normal,roughness:.91,color:0xfff1dd});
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
      const geometry=new RoundedBoxGeometry(w,h,l,1,r);
      if(mat===concrete||mat===steel){
        const {uv,position:v,normal:n}=geometry.attributes;
        for(let i=0;i<v.count;i++){
          const a=Math.abs(n.getX(i))>.55;
          const horizontal=Math.abs(n.getY(i))>.55;
          const span=mat===steel?210:1010;
          uv.setXY(i,((a||horizontal)?v.getZ(i):v.getX(i))/span+.32,(horizontal?v.getX(i):v.getY(i))/span+.635);
        }
      }
      return object(geometry,mat,x,y,z);
    }
    bar(wall-150,19,0,300,176,48000,6,concrete);
    bar(wall-620,-165,0,260,508,48000,8,concrete).receiveShadow=false;
    for(let z=-25200;z<21800;z+=10700)bar(wall-800,-2670,z,1180,4600,725,42,concrete);
    for(let h of [194,1070])bar(wall-125,h,0,42,36,48000);
    for(let i=-115;i<=115;i++){
      const z=185+155*i;
      if(i%10) bar(wall-125,620,z,20,860,20);
      else{
        bar(wall-125,590,z,60,962,60);
        bar(wall-125,114,z,145,14,165);
        for(let dz of [-61,61])object(new T.CylinderGeometry(11,11,12,6),zinc,wall-78,127,z+dz);
      }
    }
    // Outermost pairs of Ø8.6 anchor holes on the 208 × 72 plate.
    for(const z of [-90,90])for(const y of [bounds.min.y+11,bounds.max.y-11]){
      for(const [r,depth,offset,sides] of [[8,1.6,.8,40],[7.4,5,4.1,6],[4,3,8,32]]){
        object(new T.CylinderGeometry(r,r,depth,sides),zinc,front+offset,y,z).rotation.z=-Math.PI/2;
      }
    }
  }
  return {
    loadBridge:()=>ready??=build(),
    light(bridge,exploded,centre){
      site.visible=bridge;
      scene.background=bridge?null:backdrop;
      scene.environment=bridge?lake:studioEnv;
      scene.backgroundBlurriness=bridge?.024:0;
      scene.backgroundIntensity=bridge?1.05:1;
      scene.environmentIntensity=bridge?.79:.46;
      scene.backgroundRotation.y=scene.environmentRotation.y=bridge?-2.23:0;
      scene.fog=bridge?new T.FogExp2(0xd1dfde,.000069):null;
      key.intensity=bridge?3.15:2.05;
      sky.intensity=bridge?.59:.42;rim.intensity=bridge?.28:1.5;
      const half=exploded?630:bridge?665:310;
      const cam=key.shadow.camera;
      Object.assign(cam,{left:-half,right:half,top:half,bottom:-half,near:100,far:4500});
      cam.updateProjectionMatrix();
      key.target.position.copy(centre);
      key.position.set(990,1450,bridge?560:920).add(centre);
      renderer.toneMappingExposure=1.08;
    }
  };
}
