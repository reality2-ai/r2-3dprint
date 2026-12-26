import * as T from 'three';

// Unit downhill direction in panel-local coordinates; updated with each tilt.
export const runoff={value:new T.Vector2(1,0)};
export const birdPoop={value:1};

// Each tilt is a different mesh in world coordinates. Recover distances from
// the panel centre in mm so the mark crosses the cell seams on the clear skin.
export function panelCoordinates(g, direction, angle){
  if(g.attributes.panelMM)return;
  const turn=direction==='left'?-1:direction==='right'?1:0;
  const a=T.MathUtils.degToRad(angle);
  const along=turn?new T.Vector3(1,0,0):new T.Vector3(Math.cos(a),-Math.sin(a),0);
  const across=turn?new T.Vector3(0,-turn*Math.sin(a),-Math.cos(a)):new T.Vector3(0,0,-1);
  const pos=g.attributes.position, v=new T.Vector3();
  const uv=new T.BufferAttribute(new Float32Array(pos.count*2),2);
  g.computeBoundingBox();
  const centre=g.boundingBox.getCenter(new T.Vector3());
  for(let i=0;i<pos.count;i++){
    v.fromBufferAttribute(pos,i).sub(centre).multiplyScalar(1000);
    uv.setXY(i,v.dot(along),v.dot(across));
  }
  g.setAttribute('panelMM',uv);
}

// Keep the splash origin fixed on the panel, rotating its thin run downhill.
// Break up the drying rim and thin run with
// the same fine grit as the rest of the field finish. Soften distant specks.
export const splash = `
  float deposit=0.;
  vec2 offset=vPanelMM+vec2(74.,34.);
  vec2 mark=vec2(dot(offset,uRunoff),dot(offset,vec2(-uRunoff.y,uRunoff.x)));
  float aa=max(.085,.45*length(fwidth(mark)));
  if(uField>0. && uBirdPoop>0. && w.y>.6 && max(abs(mark.x),abs(mark.y))<28.){
    vec2 noise=vec2(texture2D(uGrime,mark/12.).r,texture2D(uGrime,mark/12.+.37).r)-.5;
    float grit=texture2D(uGrime,mark/3.5).r-.5;
    vec2 p=mark+2.7*noise+.85*grit;
    float t=atan(p.y,p.x);
    float r=length(p*vec2(.89,1.12));
    float edge=r-7.1-.92*sin(3.*t+.2)-.8*cos(7.*t)-.55*sin(11.*t);
    float drip=length(vec2(p.x-clamp(p.x,3.,17.),p.y-1.4+.15*p.x));
    edge=min(edge,drip-max(.54,2.25-.115*p.x));
    edge=min(edge,length(p-vec2(17.8,-1.3))-1.25);
    edge=min(edge,length((p-vec2(-3.2,5.7))*vec2(1.2,.64))-2.15);
    float spots=min(length(mark-vec2(-9.,-6.2))-1.1,length(mark-vec2(5.9,9.8))-1.35);
    spots=min(spots,min(length(mark-vec2(11.6,5.8))-.72,length(mark-vec2(-4.,-11.3))-.78));
    spots=min(spots,min(length(mark-vec2(21.,-1.8))-.56,length(mark-vec2(-12.,-8.8))-.55));
    edge=min(edge,spots+.65*grit);
    float wash=1.-smoothstep(-aa,1.5+aa,edge);
    deposit=1.-smoothstep(-aa,aa,edge);
    float core=length((p-vec2(-.4,-.6))*vec2(.78,1.23))+1.7*grit;
    float dark=1.-smoothstep(1.65-aa,2.9+aa,core);
    vec3 chalk=vec3(.86,.84,.72)*(.91+.42*grit+.26*noise.y);
    vec3 stain=mix(chalk,vec3(.095,.084,.049)*(.95+grit),dark);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.38,.36,.29),.34*wash);
    diffuseColor.rgb=mix(diffuseColor.rgb,stain,.96*deposit);
  }
`;
