import * as T from 'three';

// Contact shadows in screen space. Work in view-space millimetres so the effect
// follows the real part sizes as the camera zooms between the device and the PCB.
export function shading(renderer) {
  const target=new T.WebGLRenderTarget(1,1,{
    samples:4,type:T.HalfFloatType,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType),
  });
  const uniforms={
    contactShadows:{value:true},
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
      uniform bool contactShadows;
      uniform sampler2D colour,depth;
      uniform mat4 invP;
      uniform float projectionY;
      uniform vec2 pixel;
      vec3 at(vec2 p){
        vec4 q=invP*vec4(p*2.-1.,texture2D(depth,p).x*2.-1.,1.);
        return q.xyz/q.w;
      }
      void main(){
        vec3 rgb=texture2D(colour,st).rgb;
        vec3 p=at(st);
        vec3 n=normalize(cross(dFdx(p),dFdy(p)));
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
  return (scene,camera,contactShadows)=>{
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
    renderer.setRenderTarget(null);renderer.render(screen,camera);
  };
}
