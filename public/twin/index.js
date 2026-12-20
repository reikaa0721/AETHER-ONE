/**
 * Meridian / Interactive station model. Native WebGL 2.
 * Geometry groups match export.py and the film’s ring, mast and power wings.
 * Geometry and the illumination profile are shared with hub.py.
 */
const VERT = `#version 300 es
layout(location=0) in vec3 p;
layout(location=1) in vec3 n;
layout(location=2) in vec3 params;
layout(location=3) in float group;
uniform mat4 VP, shadowVP;
uniform float explode;
out vec3 position, normal, uvw, ls, original;
flat out int part;
vec3 delta(int i) {
  if (i==2) return vec3(0,2.48,0);
  if (i==3) return vec3(0,-2.48,0);
  if (i==4) return vec3(0,-3.32,0);
  if (i==6) return vec3(0,2.12,0);
  if (i==7) return vec3(0,-2.12,0);
  if (i==9) return vec3(2.98,-.86,0);
  if (i==10) return vec3(-2.98,-.86,0);
  return vec3(0);
}
void main() {
  part = int(group+.5);
  original = p;
  position = p + delta(part)*explode;
  normal=n;
  uvw=params;
  gl_Position=VP*vec4(position,1.);
  ls=(shadowVP*vec4(position+n*.009,1.)).xyz*.5+.5;
}`;

const SURFACE = `#version 300 es
precision highp float;
precision highp sampler2DShadow;
flat in int part;
in vec3 original;
uniform vec3 selected;
uniform float time;
in vec3 position,normal,uvw,ls;
out vec4 frag;
uniform vec3 light,eye;
uniform sampler2DShadow shadows;
float hash(vec2 p){
    vec3 x=fract(p.xyx*vec3(.1031,.1030,.0973));
    x+=dot(x,x.yzx+33.33);
    return fract((x.x+x.y)*x.z);
}
float grid(vec2 p,float width){
    vec2 fw=max(fwidth(p),vec2(.0001));
    vec2 d=.5-abs(fract(p)-.5);
    vec2 a=smoothstep(vec2(width)-fw*.5,vec2(width)+fw*.5,d);
    a=mix(a,vec2(1.-width*2.),smoothstep(.38,.90,fw));
    return min(a.x,a.y);
}
void main(){
    int m=int(uvw.x+.5);
    vec3 N=normalize(normal),V=normalize(eye-position),R=reflect(-V,N);
    vec2 uv=uvw.yz;
    vec3 base=vec3(.041,.048,.066);
    vec3 glow=vec3(0.);
    float gloss=.44;
    float env=.95;
    if(m==1){
        base=vec3(.26,.29,.36);
        gloss=.85;
    } else if(m==2){
        base=vec3(.61,.66,.74);
        gloss=.34;
        env=.66;
    } else if(m==9){
        vec2 tile=vec2(uv.x*17.18873/length(original.xz),uv.y*5.);
        float a=hash(floor(tile));
        base=vec3(.59,.65,.72)*(.7+.19*grid(tile,.009)+.11*a);
        gloss=.24+.45*a;
        env=.9;
    } else if(m==10){
        base=vec3(.32,.38,.46);
        glow=vec3(.13,.19,.25);
        float trace=abs(fract((position.y*sign(position.x)-time*4.)/13.)-.5);
        glow+=vec3(.36,.68,1.)*2.*(1.-smoothstep(.01,.13,trace));
    } else if(m==3){
        base=vec3(.7,.23,.053);
        glow=vec3(.057,.01,0.);
        gloss=.57;
    } else if(m==4||m==5){
        base=vec3(.015,.035,.052);
        gloss=1.;
        env=1.3;
        vec2 st=uv*vec2(12.,17.5)+vec2(.3,.52);
        float h=hash(floor(st));
        float pane=grid(st,.176);
        float inset=grid(st,.08);
        vec2 detail=fract(st);
        base*=mix(3.4,1.,inset);
        float shade=mix(.51,1.,detail.y)+.09*smoothstep(.2,.3,detail.x);
        glow=mix(vec3(1.,.465,.14),vec3(.6,.78,1.),smoothstep(.57,.76,h))*step(.19,h)*h*h*pane*1.55*shade;
        if(m==4)glow=vec3(0.);
    } else if(m==6){
        glow=vec3(.71,1.,1.6)*3.;
    } else if(m==7){
        glow=vec3(1.,.42,.086)*2.;
    } else if(m==8){
        vec2 cell=uv*vec2(6.,4.);
        float h=hash(floor(cell));
        float seam=grid(cell,.019);
        float gap=grid(cell*5.,.028);
        float grain=.41*h+.59*gap;
        base=mix(vec3(.23,.25,.29),vec3(.018,.071,.25)*grain,seam);
        env=.57;
        gloss=.19+.07*h;
    }
    float occlusion=texture(shadows,vec3(ls.xy,ls.z-.00024));
    if(max(abs(ls.x-.5),abs(ls.y-.5))>=.50)occlusion=1.;
    float key=max(0.,dot(N,light));
    float bounce=.065+.14*max(0.,-N.y);
    float fres=pow(max(0.,1.-abs(dot(N,V))),3.);
    float reflection=max(dot(R,light),0.);
    vec3 blue=vec3(.335,.58,1.);
    vec3 sun=vec3(1.,.966,.942);
    vec3 col=base*(sun*occlusion*key*.85+blue*bounce);
    col+=gloss*sun*occlusion*((m==8?2.2:6.)*pow(reflection,m==8?125.:70.)+pow(reflection,12.)*.3);
    col+=env*(.016+fres*.29)*blue*(.15+smoothstep(.03,.16,-R.y));
    col+=env*pow(max(0.,dot(R,normalize(vec3(.9,.08,-.7)))),23.)*blue*.28;
    col+=glow;
    vec3 membership=part<=3?vec3(0,0,1):part>=9?vec3(0,1,0):vec3(1,0,0);
    float highlight=dot(membership,selected);
    float dim=dot(vec3(1.),selected)-highlight;
    col*=1.-.74*dim;
    col+=blue*fres*.19*highlight;
    col+=base*vec3(.08,.12,.18);
    col+=sun*pow(max(0.,dot(R,normalize(vec3(-.7,.5,-.33)))),9.)*.17;
    col=clamp((col*(2.54*col+.03))/(col*(2.43*col+.59)+.14),0.,1.);
    frag=vec4(pow(col,vec3(.4545)),1.);
}
`;
const v3 = {
  sub: (a,b) => a.map((v,i)=>v-b[i]),
  add: (a,b) => a.map((v,i)=>v+b[i]),
  mul: (a,n) => a.map(v=>v*n),
  dot: (a,b) => a.reduce((s,v,i)=>s+v*b[i],0),
  unit(a) { return this.mul(a,1/Math.hypot(...a)) },
  cross: ([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d]
}
const {sin,cos,max,min,exp,PI} = Math
const clamp=(v,lo,hi)=>max(lo,min(hi,v))
const mix=(a,b,t)=>a+t*(b-a)
const shift=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t))
function projection(eye,target,xscale,yscale,near,far,ortho=false,roll=0) {
  const z=v3.unit(v3.sub(eye,target))
  let x=v3.unit(v3.cross([0,1,0],z))
  x=v3.add(v3.mul(x,cos(roll)),v3.mul(v3.cross(z,x),sin(roll)))
  let y=v3.cross(z,x)
  x=v3.mul(x,xscale)
  y=v3.mul(y,yscale)
  const zz=v3.mul(z,-(ortho?2:far+near)/(far-near))
  const zw=ortho?[0,0,0]:v3.mul(z,-1)
  return new Float32Array([
    x[0],y[0],zz[0],zw[0],
    x[1],y[1],zz[1],zw[1],
    x[2],y[2],zz[2],zw[2],
    -v3.dot(x,eye),-v3.dot(y,eye),-v3.dot(zz,eye)-(ortho?far+near:2*near*far)/(far-near),
    (ortho?1:0)-v3.dot(zw,eye)
  ])
}

// Fit against moving oblique solar wings in screen space. Perspective makes
// the sunward and dark-side margins quite different at the same world radius.
function centerStation(m,amount,separation,zoom){
  let l=0,r=0,b=0,t=0
  const fit=(x,y,z)=>{
    const row=i=>m[i]*x+m[i+4]*y+m[i+8]*z+m[i+12]
    const w=max(.5,row(3)), u=row(0)/w,v=row(1)/w
    l=min(l,u);r=max(r,u);b=min(b,v);t=max(t,v)
  }
  for(const side of [-1,1]){
    for(const tip of [-1,1])
      for(const edge of [8.25,16])
        fit(side*(edge+2.98*separation),-2.13-.86*separation+4.86*tip,-1.67*tip)
    fit(0,(7.5+2.48*separation)*side,0)
    for(let i=0;i<12;i++)fit(7.92*cos(i*PI/6),(.58+2.12*separation)*side,7.92*sin(i*PI/6))
  }
  const scale=mix(1,min(1,1.84*zoom/max(.01,r-l,t-b)),amount)
  for(const i of [0,4,8,12]){
    m[i]=(m[i]-m[i+3]*(r+l)*.5*amount)*scale
    m[i+1]=(m[i+1]-m[i+3]*(t+b)*.5*amount)*scale
  }
}

function pipeline(gl,bytes,mobile) {
  const shader=(kind,source)=>{
    const id=gl.createShader(kind)
    gl.shaderSource(id,source)
    gl.compileShader(id)
    if(!gl.getShaderParameter(id,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(id))
    return id
  }
  const vertex=shader(gl.VERTEX_SHADER,VERT)
  function program(source) {
    const id=gl.createProgram(),frag=shader(gl.FRAGMENT_SHADER,source)
    gl.attachShader(id,vertex)
    gl.attachShader(id,frag)
    gl.linkProgram(id)
    gl.deleteShader(frag)
    if(!gl.getProgramParameter(id,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(id))
    const p={id}
    for(const n of ['VP','shadowVP','eye','light','selected','explode','time'])p[n]=gl.getUniformLocation(id,n)
    return p
  }
  const lit=program(SURFACE)
  const depth=program('#version 300 es\nprecision highp float;\nvoid main(){}')
  gl.deleteShader(vertex)
  const [nv,ni]=new Uint32Array(bytes,0,2)
  const points=gl.createBuffer(),tris=gl.createBuffer()
  gl.bindBuffer(gl.ARRAY_BUFFER,points)
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(bytes,8,nv*10),gl.STATIC_DRAW)
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,tris)
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(bytes,8+nv*40,ni),gl.STATIC_DRAW)
  for(let i=0;i<4;i++){
    gl.enableVertexAttribArray(i)
    gl.vertexAttribPointer(i,i===3?1:3,gl.FLOAT,false,40,i*12)
  }
  const size=min(gl.getParameter(gl.MAX_TEXTURE_SIZE),mobile?1024:2048)
  const shadow=gl.createTexture()
  gl.bindTexture(gl.TEXTURE_2D,shadow)
  gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,size,size)
  for(const [name,value] of [
    [gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],
    [gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
    [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]
  ])gl.texParameteri(gl.TEXTURE_2D,name,value)
  const fb=gl.createFramebuffer()
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shadow,0)
  gl.drawBuffers([gl.NONE])
  gl.readBuffer(gl.NONE)
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Shadow target unavailable')
  gl.bindFramebuffer(gl.FRAMEBUFFER,null)
  const sun=v3.unit([-.89,.49,.48])
  const shadowMatrix=projection(v3.mul(sun,32),[0,0,0],1/20,1/20,1,65,true)
  gl.enable(gl.DEPTH_TEST)
  gl.useProgram(lit.id)
  gl.uniform3fv(lit.light,sun)
  gl.uniformMatrix4fv(lit.shadowVP,false,shadowMatrix)
  gl.useProgram(depth.id)
  gl.uniformMatrix4fv(depth.VP,false,shadowMatrix)
  let shadowState=-1
  return {
    draw(camera,eye,separation,highlight,seconds) {
      // Movement of the viewpoint never invalidates object-space shadow maps.
      if(separation!==shadowState){
        gl.bindFramebuffer(gl.FRAMEBUFFER,fb)
        gl.disable(gl.CULL_FACE)
        gl.viewport(0,0,size,size)
        gl.clear(gl.DEPTH_BUFFER_BIT)
        gl.useProgram(depth.id)
        gl.uniform1f(depth.explode,separation)
        gl.drawElements(gl.TRIANGLES,ni,gl.UNSIGNED_INT,0)
        shadowState=separation
        gl.bindFramebuffer(gl.FRAMEBUFFER,null)
      }
      gl.enable(gl.CULL_FACE)
      gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight)
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
      gl.useProgram(lit.id)
      gl.uniform1f(lit.explode,separation)
      gl.uniform1f(lit.time,seconds)
      gl.uniform3fv(lit.selected,highlight)
      gl.uniform3fv(lit.eye,eye)
      gl.uniformMatrix4fv(lit.VP,false,camera)
      gl.drawElements(gl.TRIANGLES,ni,gl.UNSIGNED_INT,0)
    },
    dispose(){
      gl.deleteTexture(shadow)
      gl.deleteFramebuffer(fb)
      gl.deleteBuffer(points)
      gl.deleteBuffer(tris)
      gl.deleteProgram(lit.id)
      gl.deleteProgram(depth.id)
    }
  }
}

async function model(signal){
  const r=await fetch(new URL('meridian.dat',import.meta.url),{signal})
  if(!r.ok) throw Error('Mesh HTTP '+r.status)
  const bytes=await r.arrayBuffer()
  const magic=new Uint8Array(bytes,0,2)
  if(magic[0]===31 && magic[1]===139){
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
    return new Response(stream).arrayBuffer()
  }
  return bytes
}

export function mount(container) {
  const abort=new AbortController(), signal=abort.signal
  const listen=(node,type,f,opt={})=>node.addEventListener(type,f,{...opt,signal})
  const reduced=matchMedia('(prefers-reduced-motion: reduce)')
  const mobile=matchMedia('(pointer: coarse)').matches
  const layer=document.createElement('div'),canvas=document.createElement('canvas')
  const still=new Image(),marker=document.createElement('span')
  layer.style.cssText='position:relative;width:100%;height:100%;overflow:hidden;isolation:isolate'
  still.style.cssText='display:block;position:absolute;width:100%;height:100%;inset:0;object-fit:contain;user-select:none;pointer-events:none'
  still.src=new URL('offline.webp',import.meta.url)
  still.alt=''
  canvas.style.cssText='display:block;position:absolute;width:100%;height:100%;inset:0;cursor:grab;touch-action:pan-y;user-select:none'
  canvas.tabIndex=0
  canvas.setAttribute('aria-label','Meridian orbital station. Drag or use arrow keys to rotate. Plus and minus to zoom. Home to reset.')
  marker.style.cssText='position:absolute;left:0;top:0;box-sizing:border-box;width:20px;height:20px;border:1px solid #c5e7ff;box-shadow:0 0 14px #8bc8ff,inset 0 0 12px #5c96c4;border-radius:50%;background:radial-gradient(white 0 18%,transparent 22%);opacity:0;pointer-events:none'
  layer.append(still,canvas,marker)
  container.append(layer)
  let gpu, gl, buffer
  let width=0,height=0,aspect=1,visible=false
  let index=0,open=false,zoom=1,azimuth=1.06,elevation=.50,roll=.074
  let axis=azimuth,pitch=elevation,tilt=roll,separation=0
  let framing=1
  let aim=[0,-.68,0],highlight=[0,0,0],distance=42
  let seconds=0,prev=0,frameId=0,userActive=false,first=true
  const points=new Map()
  function invalidate(){
    if(!frameId && gpu && visible && width && height && !document.hidden && !signal.aborted){
      frameId=requestAnimationFrame(draw)
    }
  }
  function resize(){
    width=layer.clientWidth
    height=layer.clientHeight
    if(!width||!height)return
    aspect=width/height
    const dpr=min(window.devicePixelRatio||1,2,Math.sqrt((mobile?1.2e6:2e6)/(width*height)))
    canvas.width=Math.round(width*dpr)
    canvas.height=Math.round(height*dpr)
    invalidate()
  }
  function draw(now){
    frameId=0
    if(!visible || !gpu || !height || !width)return
    // Reduce idle power consumption without adding latency to pointer interaction.
    if(!userActive && !points.size && now-prev<29 && !first && !reduced.matches){invalidate();return}
    const dt=min(.1,(now-prev)/1000)
    seconds+=reduced.matches?0:dt
    prev=now
    if(!reduced.matches && !userActive && !points.size && !index)azimuth+=dt*.044
    const lerp=first||reduced.matches?1:1-exp(-dt*5.8)
    const glide=points.size && !reduced.matches?1-exp(-dt*25):lerp
    axis=mix(axis,azimuth,glide)
    pitch=mix(pitch,elevation,glide)
    tilt=mix(tilt,roll,lerp)
    separation=mix(separation,Number(open),lerp)
    if(Math.abs(separation-Number(open))<.002)separation=Number(open)
    highlight=shift(highlight,[+(index===1),+(index===2),+(index===3)],lerp)
    const targets=[[0,-.68,0],[2.9,.14,4.93],[11.46+separation*2.98,-1.82-separation*.86,0],[0,4.25+separation*2.48,0]]
    aim=shift(aim,targets[index],lerp)
    const focal=2.42
    const goal=[
      max(29.7+separation*6.5,(43.3+separation*9.1)/aspect),
      max(13,18/aspect),
      max(18,16/aspect),
      max(13,10/aspect)
    ][index]
    distance=mix(distance,goal/zoom,glide)
    const eye=v3.add(aim,v3.mul([cos(axis)*cos(pitch),sin(pitch),sin(axis)*cos(pitch)],distance))
    const m=projection(eye,aim,focal/aspect,focal,.1,420,false,tilt)
    framing=mix(framing,index===0 && zoom===1?1:0,lerp)
    if(framing>.001)centerStation(m,framing,separation,zoom)
    gpu.draw(m,eye,separation,highlight,seconds)
    const point=[[0,0,0],[3.95,0,6.85],[12.85+separation*2.98,-.21-.86*separation,-.65],[0,5.47+separation*2.48,.79]][index]
    const clip=i=>point[0]*m[i]+point[1]*m[i+4]+point[2]*m[i+8]+m[i+12]
    const x=width*.5*(1+clip(0)/clip(3))
    const y=height*.5*(1-clip(1)/clip(3))
    marker.style.transform='translate('+ (x-10)+'px,'+(y-10)+'px)'
    marker.style.opacity=index && !userActive && clip(3)>0 ?highlight[index-1]**3:0
    if(first){still.style.display='none';first=false}
    if(!reduced.matches && (!userActive || points.size || Math.abs(axis-azimuth)>.001 ||
      Math.abs(pitch-elevation)>.001 || Math.abs(distance-goal/zoom)>.002 || separation!==Number(open) ||
      Math.abs(framing-Number(index===0&&zoom===1))>.001 || Math.hypot(...v3.sub(aim,targets[index]))>.002))invalidate()
  }
  function focus(i){
    if(!Number.isInteger(i)||i<0||i>3)return
    index=i
    const angle=[1.06,1.08,1.92,1.18][i]
    azimuth=angle+2*PI*Math.round((axis-angle)/(2*PI))
    elevation=[.50,.29,-.17,.21][i]
    roll=[.074,-.19,-.24,.05][i]
    userActive=false
    zoom=1
    invalidate()
  }
  function reset(){open=false;focus(0)}
  function explode(b){open=!!b;invalidate()}
  function nudge(dx,dy,ratio=1){
    azimuth+=dx
    elevation=clamp(elevation+dy,-1.46,1.46)
    zoom=clamp(zoom*ratio,.68,index?2.45:2.92)
    userActive=true
    invalidate()
  }
  function position(e){
    return [e.clientX,e.clientY]
  }
  listen(canvas,'pointerdown',e=>{
    if(e.button!==0)return
    canvas.setPointerCapture(e.pointerId)
    canvas.style.cursor='grabbing'
    points.set(e.pointerId,position(e))
  })
  const release=e=>{
    points.delete(e.pointerId)
    canvas.style.cursor=points.size?'grabbing':'grab'
  }
  for(const ev of ['pointerup','pointercancel','lostpointercapture']) listen(canvas,ev,release)
  listen(canvas,'pointermove',e=>{
    const p=points.get(e.pointerId),next=position(e)
    if(!p)return
    const other=[...points.values()].find(q=>q!==p)
    if(other){
      const dist=q=>max(15,Math.hypot(...v3.sub(other,q)))
      nudge(0,0,dist(next)/dist(p))
    } else nudge((next[0]-p[0])*.007,(next[1]-p[1])*.006)
    points.set(e.pointerId,next)
  })
  listen(canvas,'wheel',e=>{
    if(!e.ctrlKey && !e.metaKey){
      if(document.activeElement!==canvas)return
      if((zoom<=.68 && e.deltaY>0)||(zoom>=(index?2.45:2.92) && e.deltaY<0)){
        canvas.blur()
        return
      }
    }
    e.preventDefault()
    nudge(0,0,exp(-e.deltaY*(e.ctrlKey ? .009 : .0014)))
  },{passive:false})
  listen(canvas,'keydown',e=>{
    const commands={ArrowLeft:[-.15,0],ArrowRight:[.15,0],ArrowUp:[0,.12],ArrowDown:[0,-.12],
      '+':[0,0,1.12],'=':[0,0,1.12],'-':[0,0,.89]}
    if(e.key==='Home')reset()
    else if(commands[e.key])nudge(...commands[e.key])
    else return
    e.preventDefault()
  })
  listen(canvas,'dblclick',reset)
  listen(reduced,'change',invalidate)
  listen(document,'visibilitychange',invalidate)
  const ro=new ResizeObserver(resize)
  const io=new IntersectionObserver(entries=>{
    visible=entries.at(-1).isIntersecting
    invalidate()
  })
  ro.observe(layer)
  io.observe(layer)
  resize()
  function fallback(error){
    if(signal.aborted)return
    if(error)console.warn('Meridian, reference view',error)
    first=true
    gpu=null
    still.style.display=''
    marker.style.opacity=0
    canvas.style.visibility='hidden'
  }
  function init(){
    gpu=pipeline(gl,buffer,mobile)
    canvas.style.visibility=''
    invalidate()
  }
  listen(canvas,'webglcontextlost',e=>{e.preventDefault();fallback()})
  listen(canvas,'webglcontextrestored',()=>{try{if(buffer)init()}catch(e){fallback(e)}})
  const ready=(async()=>{
    try {
      gl=canvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'low-power'})
      if(!gl)throw Error('WebGL 2 unavailable')
      buffer=await model(signal)
      if(signal.aborted)return false
      init()
      return true
    }catch(e){fallback(e);return false}
  })()
  function destroy(){
    abort.abort()
    ro.disconnect()
    io.disconnect()
    cancelAnimationFrame(frameId)
    gpu?.dispose()
    layer.remove()
    buffer=null
  }
  return {ready,focus,explode,reset,destroy}
}
