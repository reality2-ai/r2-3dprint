import * as T from 'three';
import { splash,runoff,birdPoop } from './gull.js';

// A repeatable noise atlas: low-frequency deposits, fine grit, and rain tracks.
// The field layer is a material effect. The same CAD surfaces render in both scenes.
export const field={value:0};
function atlas(){
  const n=512, bytes=new Uint8Array(n*n*4);
  let seed=73;
  const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  const band=new Float32Array(n*n);
  const ease=t=>t*t*(3-2*t);
  for(const span of [64,32,16,8,4,2,1]){
    const m=n/span;
    const a=Float32Array.from({length:m*m},random);
    for(let j=0;j<n;j++){
      const y=Math.floor(j/span),v=ease(j/span-y),r=y*m,s=((y+1)%m)*m;
      for(let i=0;i<n;i++){
        const x=Math.floor(i/span),u=ease(i/span-x),q=(x+1)%m;
        band[j*n+i]+=T.MathUtils.lerp(T.MathUtils.lerp(a[r+x],a[r+q],u),T.MathUtils.lerp(a[s+x],a[s+q],u),v);
      }
    }
  }
  for(let i=0;i<n*n;i++){
    bytes[i*4]=T.MathUtils.clamp(128+(band[i]-3.5)*62,0,255);
    bytes[i*4+1]=random()*255;bytes[i*4+2]=random()*255;bytes[i*4+3]=255;
  }
  const tex=new T.DataTexture(bytes,n,n);
  tex.generateMipmaps=true;tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;
  tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.needsUpdate=true;
  return tex;
}
export const grime={value:atlas()};
export function weather(m,kind){
  m.customProgramCacheKey=()=>kind;
  m.onBeforeCompile=shader=>{
    shader.uniforms.uField=field;
    shader.uniforms.uGrime=grime;
    const panel=kind==='pv'||kind==='skin';
    if(panel){shader.uniforms.uRunoff=runoff;shader.uniforms.uBirdPoop=birdPoop;}
    const vars='varying vec3 vCAD; varying vec3 vSide;\n'+(panel?'varying vec2 vPanelMM;\n':'');
    shader.vertexShader=vars+(panel?'attribute vec2 panelMM;\n':'')+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nvCAD=position*1000.;vSide=normal;'+(panel?'vPanelMM=panelMM;':''));
    shader.fragmentShader=vars+'uniform float uField; uniform sampler2D uGrime;\n'+(panel?'uniform vec2 uRunoff; uniform float uBirdPoop;\n':'')+shader.fragmentShader
    .replace('#include <color_fragment>',`#include <color_fragment>
      // The dark laminate needs only a light water stain; retain the enclosure's weathering.
      float weatherAmount=uField*${panel?'.25':'1.'};
      vec3 w=normalize(vSide);
      float top=max(w.y,0.);
      vec2 coord=abs(w.y)>.66?vCAD.xz:vec2(abs(w.x)>abs(w.z)?vCAD.z:vCAD.x,vCAD.y);
      vec3 dirt=texture2D(uGrime,coord/115.).rgb;
      float coarse=texture2D(uGrime,coord/310.).r;
      float rain=texture2D(uGrime,coord*vec2(.037,.0026)).r;
      float tracks=smoothstep(.57,.85,rain)*(.2+.8*dirt.r)*(1.-abs(w.y));
      float grain=dirt.g-.5;
      float flecks=smoothstep(.795,.98,dirt.b)*smoothstep(.35,.8,dirt.r);
      float dust=(.014+.12*top)*smoothstep(.34,.79,coarse*.58+dirt.r*.42);
      // Small, isolated flecks and darker wash lines on vertical surfaces.
      float grit=smoothstep(.71,.92,texture2D(uGrime,coord/37.).r);
      float patina=weatherAmount*(dust+.125*tracks+(.24+.36*top)*flecks+grit*(.19+.14*top));
      ${kind==='pv'?`
        float u=abs(fract(vCAD.z/1.08)-.5);
        float finger=1.-smoothstep(.015,.015+fwidth(vCAD.z),u);
        float bus=1.-smoothstep(.19,.19+fwidth(vCAD.z),abs(abs(vCAD.z)-31.));
        diffuseColor.rgb+=vec3(.09,.11,.12)*(.34*finger+bus);
        patina*=.63;
      `:kind==='asa'||kind==='case'?`
        float layer=vCAD.y*5.;
        diffuseColor.rgb*=1.+.082*sin(6.283185*layer)*(1.-smoothstep(.08,.62,fwidth(layer)));
      `:''}
      ${kind==='case'?`
        // CAD Y is height in mm. Keep the clean Studio finish and let
        // only the field enclosure pick up rim streaks and low splash.
        float h=vCAD.y;
        float low=1.-smoothstep(1.,22.,h+10.*(coarse-.5));
        float rim=exp(-abs(h-63.)*.19);
        float streak=smoothstep(.49,.70,rain)*(.45+.55*coarse);
        float splash=smoothstep(.46,.67,texture2D(uGrime,coord/56.).r);
        float soil=low*(.12+.42*splash+.20*grit+.23*dirt.r)
                  +rim*(.14+.34*dirt.r)+streak*(.12+.23*smoothstep(16.,62.,h));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.18,.125,.072),
                             uField*min(soil,.68)*(1.-abs(w.y)));
      `:''}
      diffuseColor.rgb*=1.+.08*grain+weatherAmount*(.28*(coarse-.5)+.23*grain-.31*tracks);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.37,.31,.205),patina);
      ${panel?splash:''}
    `)
    .replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
      ${panel?'metalnessFactor*=1.-deposit;':''}
    `)
    .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
      roughnessFactor=clamp(roughnessFactor+.07*grain+weatherAmount*(.19*dirt.r+.17*tracks),.09,1.);
      ${panel?'roughnessFactor=mix(roughnessFactor,.82,deposit);':''}
    `);
  };
}
