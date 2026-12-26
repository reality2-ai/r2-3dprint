import * as T from 'three';

// Shared visual finish: rounded depressions at 2 mm nearest-neighbour pitch.
// This is a material effect, independent of printable geometry.
export const voltaicCable=0xa94f1f;
let bump;
function dimples(){
  if(bump)return bump;
  const width=128,height=222,bytes=new Uint8Array(width*height*4);
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    let shade=221;
    for(const row of [Math.floor(y/111),Math.floor(y/111)+1]){
      const offset=row%2?64:0;
      const cx=Math.round((x+.5-offset)/128)*128+offset;
      const r=Math.hypot(x+.5-cx,y+.5-row*111)/50;
      if(r<1)shade=Math.min(shade,r<.5?85+68*r:119+204*(r-.5));
    }
    const i=(y*width+x)*4;
    bytes[i]=bytes[i+1]=bytes[i+2]=Math.round(shade);bytes[i+3]=255;
  }
  bump=new T.DataTexture(bytes,width,height);
  bump.flipY=true;bump.generateMipmaps=true;
  bump.minFilter=T.LinearMipmapLinearFilter;bump.magFilter=T.LinearFilter;
  bump.wrapS=bump.wrapT=T.RepeatWrapping;bump.anisotropy=8;bump.needsUpdate=true;
  return bump;
}
export function voltaicMaterial(textured=false,options={}){
  const m=new T.MeshStandardMaterial({color:0x292c2f,roughness:.38,metalness:0,envMapIntensity:.65,...options});
  if(textured){m.bumpMap=dimples();m.bumpScale=.3;}
  return m;
}
export function voltaicUV(geometry,coordinates){
  const uv=new T.BufferAttribute(new Float32Array(coordinates.count*2),2);
  for(let i=0;i<coordinates.count;i++)uv.setXY(i,coordinates.getX(i)/2,coordinates.getY(i)/(2*Math.sqrt(3)));
  geometry.setAttribute('uv',uv);
}
