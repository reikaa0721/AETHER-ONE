// The climber stays over the same longitude. The sun crosses its sky once per day.
export async function globe(host){
 const canvas=document.createElement('canvas')
 const gl=canvas.getContext('webgl',{alpha:false,antialias:false})
 if(!gl)throw Error('WebGL unavailable')
 const program=gl.createProgram()
 function shader(type,source){
  const s=gl.createShader(type)
  gl.shaderSource(s,source);gl.compileShader(s)
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
  gl.attachShader(program,s)
 }
 shader(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}')
 shader(gl.FRAGMENT_SHADER,`
 precision highp float;
 uniform vec2 size;
 uniform float hour,alt;
 uniform sampler2D land,lights,cloud;
 void main(){
  vec2 pos=gl_FragCoord.xy;
  vec2 center=size.x>size.y*1.25?vec2(.62,.55):vec2(.51,.72);
  float radius=size.y*1.42/(1.+alt/6378.);
  vec2 p=(pos-center*size)/radius;
  float r=length(p);
  float a=(hour-4.)*.2617994;
  vec3 sun=normalize(vec3(-sin(a),.35,cos(a)));
  vec3 n=vec3(p,sqrt(max(0.,1.-r*r)));
  float d=dot(n,sun);
  float seed=fract(sin(dot(floor(pos),vec2(12.9898,78.233)))*43758.5453);
  vec3 color=vec3(.004,.011,.026)+.55*step(.99945,seed);
  if(r<1.){
   vec2 uv=vec2(.906+atan(n.x,n.z)/6.283185,.5-asin(n.y)/3.141593);
   vec3 surface=texture2D(land,uv).rgb;
   float c=min(1.,texture2D(cloud,uv-vec2(hour*.0003,0.)).r*1.48);
   float sea=smoothstep(.03,.18,surface.b-surface.r);
   vec3 base=mix(surface*.78,vec3(.012,.09,.225),sea);
   base+=sea*pow(max(0.,2.*n.z*d-sun.z),46.)*vec3(.76,.8,.84);
   float light=smoothstep(-.12,.14,d);
   color=vec3(.007,.018,.044)+mix(base,vec3(.97),c)*light*sqrt(max(.08,d));
   color+=vec3(1.6,.96,.48)*max(0.,texture2D(lights,uv).r-.025)*(1.-light)*(1.-c*.7);
   color+=vec3(.05,.31,.67)*light*(.09+pow(1.-n.z,2.));
  }
  float glow=exp(-abs(r-1.)*52.);
  color+=(vec3(.08,.44,.99)*glow+.53*pow(glow,4.))*smoothstep(-.3,.63,d);
  gl_FragColor=vec4(color,1.);
 }`)
 gl.linkProgram(program)
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
 gl.useProgram(program)
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW)
 const loc=gl.getAttribLocation(program,'p')
 gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0)
 const uniform=name=>gl.getUniformLocation(program,name)
 await Promise.all(['daymap','nightmap','clouds'].map(async(name,i)=>{
  const img=new Image();img.src='/art/'+name+'.webp';await img.decode()
  gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture())
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img)
  gl.generateMipmap(gl.TEXTURE_2D)
  gl.uniform1i(uniform(['land','lights','cloud'][i]),i)
 }))
 host.insertBefore(canvas,host.lastElementChild)
 canvas.onwebglcontextlost=()=>canvas.remove()
 const hour=uniform('hour'),alt=uniform('alt'),size=uniform('size')
 let t=0,h=0
 function render(time=t,height=h){
  t=time;h=height
  if(!host.clientWidth)return
  const scale=Math.min(devicePixelRatio,1600/host.clientWidth,2)
  const w=Math.round(host.clientWidth*scale),y=Math.round(host.clientHeight*scale)
  if(canvas.width!==w||canvas.height!==y){canvas.width=w;canvas.height=y;gl.viewport(0,0,w,y)}
  gl.uniform2f(size,w,y);gl.uniform1f(hour,t);gl.uniform1f(alt,h)
  gl.drawArrays(gl.TRIANGLES,0,3)
 }
 new ResizeObserver(()=>render()).observe(host)
 return render
}
