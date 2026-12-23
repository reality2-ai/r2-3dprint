import * as T from 'three';
import { wheelSize } from './ute.js';

// Contact shadows in screen space. Work in view-space millimetres so the effect
// follows the real part sizes as the camera zooms between the device and the PCB.
export function shading(renderer) {
  const target=new T.WebGLRenderTarget(1,1,{
    samples:4,type:T.HalfFloatType,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType),
  });
  const uniforms={
    contactShadows:{value:true},
    rolling:{value:false},wheel:{value:wheelSize},
    toUte:{value:new T.Matrix4()},toClip:{value:new T.Matrix4()},
    colour:{value:target.texture},depth:{value:target.depthTexture},
    invP:{value:new T.Matrix4()},projectionY:{value:0},pixel:{value:new T.Vector2()},
  };
  const material=new T.ShaderMaterial({
    uniforms,depthWrite:false,depthTest:false,
    vertexShader:`
      varying vec2 st;
      void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}
    `,
    fragmentShader:`
      varying vec2 st;
      uniform bool contactShadows,rolling;
      uniform mat4 toUte,toClip;
      uniform vec4 wheel;
      uniform sampler2D colour,depth;
      uniform mat4 invP;
      uniform float projectionY;
      uniform vec2 pixel;
      vec3 at(vec2 p){
        vec4 q=invP*vec4(p*2.-1.,texture2D(depth,p).x*2.-1.,1.);
        return q.xyz/q.w;
      }
      // A short exposure on the moving wheels only. Reconstruct the visible
      // surface from depth so the railing in front stays in sharp focus.
      vec3 exposure(vec3 p,vec3 rgb){
        vec3 q=(toUte*vec4(p,1.)).xyz;
        float z=q.z-sign(q.z)*wheel.z;
        float r=length(vec2(q.y-wheel.y,z));
        if(abs(abs(q.x)-wheel.x)>156.||r>wheel.w+2.||q.y<1.)return rgb;
        // Follow the hub like a panning shot. Smear along the tangent
        // about +X, easing off at the stationary contact patch.
        vec3 travel=vec3(0.,-z,q.y-wheel.y)*(.115*smoothstep(5.,245.,q.y));
        vec4 end=toClip*vec4(q+travel,1.);
        vec2 delta=end.xy/end.w*.5+.5-st;
        delta/=max(1.,length(delta/pixel)/21.);
        float total=1.;
        for(int i=-8;i<=8;i++){
          if(i==0)continue;
          vec2 uv=st+delta*(float(i)/16.);
          float weight=1.-smoothstep(45.,160.,abs(at(uv).z-p.z));
          rgb+=texture2D(colour,uv).rgb*weight;
          total+=weight;
        }
        return rgb/total;
      }
      void main(){
        vec3 rgb=texture2D(colour,st).rgb;
        vec3 p=at(st);
        vec3 n=normalize(cross(dFdx(p),dFdy(p)));
        if(rolling)rgb=exposure(p,rgb);
        if(contactShadows&&-p.z<4000.){
          float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));
          float angle=noise*6.283;
          vec2 d=vec2(cos(angle),sin(angle));
          float ao=0.;
          float radius=min(74.,projectionY*18./max(1.,-p.z));
          for(int i=0;i<18;i++){
            float f=(float(i)+.5)/18.;
            vec3 dp=at(st+pixel*d*(1.7+radius*f*f))-p;
            float l=length(dp);
            ao+=max(0.,dot(n,dp)/max(.01,l)-.09)/(1.+l*l*.005);
            d=mat2(-.737,.675,-.675,-.737)*d;
          }
          rgb*=exp(-ao*.19);
        }
        gl_FragColor=vec4(rgb,1.);
        #include <tonemapping_fragment>
        if(-p.z>54000.)gl_FragColor.rgb=rgb;
        #include <colorspace_fragment>
      }
    `
  });
  const screen=new T.Mesh(new T.PlaneGeometry(2,2),material);
  screen.frustumCulled=false;
  const size=new T.Vector2();
  return (scene,camera,contactShadows,vehicle)=>{
    if(!renderer.extensions.has('EXT_color_buffer_float')){
      renderer.render(scene,camera);return;
    }
    uniforms.contactShadows.value=contactShadows;
    renderer.getDrawingBufferSize(size);
    target.setSize(size.x,size.y);
    uniforms.pixel.value.set(1/size.x,1/size.y);
    uniforms.projectionY.value=camera.projectionMatrix.elements[5]*size.y*.5;
    uniforms.invP.value.copy(camera.projectionMatrixInverse);
    renderer.setRenderTarget(target);renderer.render(scene,camera);
    uniforms.rolling.value=!!vehicle;
    if(vehicle){
      uniforms.toUte.value.copy(vehicle.matrixWorld).invert().multiply(camera.matrixWorld);
      uniforms.toClip.value.copy(uniforms.toUte.value).invert().premultiply(camera.projectionMatrix);
    }
    renderer.setRenderTarget(null);renderer.render(screen,camera);
  };
}
