import * as T from 'three';
import { grime } from './surface.js';

// Project the finish in millimetres across the whole structure. Independent
// scales and offsets avoid copying a row of shutter marks onto every span.
export function paving(kind,color,stone){
  const mat=new T.MeshStandardMaterial({color,roughness:.94});
  mat.customProgramCacheKey=()=>kind;
  mat.onBeforeCompile=shader=>{
    shader.uniforms.grain=grime;
    shader.uniforms.aggregate={value:stone};
    const coords='varying vec3 point, faceDir; varying float lateral;\n';
    shader.vertexShader=coords+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      point=(modelMatrix*vec4(position,1.)).xyz;
      faceDir=normal;lateral=position.x;`);
    shader.fragmentShader=coords+'uniform sampler2D grain,aggregate;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      vec3 side=abs(normalize(faceDir));
      vec2 uv=side.y>.7?point.xz:vec2(side.x>side.z?point.z:point.x,point.y);
      vec2 rotated=mat2(.8,.6,-.6,.8)*uv;
      float cloud=texture2D(grain,rotated/19370.).r-.5;
      float fleck=texture2D(grain,uv/2311.).r-.5;
      vec3 grit=texture2D(grain,rotated/754.).rgb-.5;
      ${kind==='road'?`
        float x=abs(lateral);
        float track=abs(abs(x-1830.+cloud*338.+fleck*91.)-790.);
        float wear=exp(-track*track/123000.);
        vec3 chip=texture2D(grain,uv/10740.).rgb;
        float coarse=texture2D(grain,uv/34200.).r-.5;
        float fines=texture2D(grain,uv/vec2(1530.,9830.)).r;
        float edge=smoothstep(3230.,4030.,x+fleck*290.);
        float spots=smoothstep(.54,.86,chip.b);
        diffuseColor.rgb*=.98+.47*cloud+.31*fleck+.16*grit.r+.63*(chip.g-.5)+.26*coarse;
        diffuseColor.rgb*=1.-.16*wear*(.34+fines+cloud)-.31*edge;
        diffuseColor.rgb+=vec3(.022,.014,.007)*(1.-wear)*fines;
        // Fresh tar along a few short, irregular repairs to the older chipseal.
        vec2 offset=vec2(lateral,point.z)+vec2(fleck,cloud)*152.;
        float repair=min(max(abs(offset.x+1410.)-536.,abs(offset.y-2254.)-1040.),
                         max(abs(offset.x-2900.)-452.,abs(offset.y-7030.)-1180.));
        diffuseColor.rgb*=.52+.48*smoothstep(-36.,25.,repair);
        float seam=abs(lateral-210.-cloud*168.-fleck*53.);
        diffuseColor.rgb*=.63+.37*smoothstep(4.,33.,seam+grit.b*19.);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.18,.121,.071),
          edge*clamp(.47+.57*cloud+.27*spots+.45*fleck,0.,.86));
      `:kind==='stripe'?`
        float chip=texture2D(grain,rotated/5600.).g;
        float chalk=smoothstep(.14,.57,chip*.45+.31+fleck*.66+cloud*.36-abs(lateral)*.003);
        diffuseColor.rgb=mix(vec3(.062),diffuseColor.rgb, (.28+.65*chalk)*chalk);
      `:`
        // Keep the photographic pores and remove the broad repeated bands.
        vec2 st=(uv+vec2(cloud*90.,fleck*14.))/1150.;
        vec3 pores=texture2D(aggregate,st).rgb;
        vec3 broad=texture2D(aggregate,st,3.8).rgb;
        float stain=texture2D(grain,uv/vec2(1800.,8200.)+cloud*.04).r-.5;
        diffuseColor.rgb*=1.+clamp((pores-broad)*2.2,-.67,.56)+cloud*.36+fleck*.28+grit.r*.38+grit.b*.43;
        diffuseColor.rgb*=1.+stain*.48*(1.-side.y);
        diffuseColor.rgb*=mix(.5,1.,smoothstep(-4860.,-4510.,point.y+fleck*240.));
      `}
    `);
  };
  return mat;
}
