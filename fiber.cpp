#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
using byte=uint8_t;
constexpr float tau=6.283185307f;
inline float sq(float x){return x*x;}
inline float sat(float x){return std::min(1.f,std::max(0.f,x));}
inline float ease(float x){x=sat(x);return x*x*(3-2*x);}
inline float lobe(float x){float q=1/(1+x*x);return q*q;}
inline unsigned hash(unsigned x){ x^=x>>16;x*=0x85ebca6b;x^=x>>13;x*=0xc2b2ae35;x^=x>>16;return x;}
inline float randf(unsigned x){return hash(x)*2.3283064e-10f;}
inline byte tone(float x){return (byte)(255.f*x/std::sqrt(x*x+1.f));}

extern "C" void fibers(byte *rgb, byte *depth,int n,float p){
    std::vector<float> Z(n);
    float play=.5f*p+.5f*ease(p);
    float rot=5.1f*play;
    float zoom=1.11f-.36f*ease(p*1.25f-.14f);
    for(int j=0;j<n;j++){
        float v=(j+.5f)/n-.5f;
        float size=(1.f+.90f*v)*zoom;
        float y=v/size;
        float spread=(1.f-ease(1.36f*p+.12f-.8f*v));
        float phase=rot+4.3f*y;
        float lightY=.14f-.68f*p;
        float key= .43f+2.88f*lobe((v-lightY)*3.0f);
        float sweep=lobe((v-(1.29f-1.46f*p))*11.f);
        float rim=.39f+1.68f*lobe((v+.32f-.55f*p)*5.f);
        float rad=.118f+.157f*spread*spread;
        float scale=size*n;
        float focus=.146f+.15f*spread*spread+.009f*std::cos(p*tau);
        std::fill(Z.begin(),Z.end(),-1.f);
        byte* row=rgb+3*n*j;
        byte* dep=depth+j*n;
        for(int i=0;i<n;i++){
            float u=(i+.5f)/n-.5f;
            float glow=lobe((u+.13f)*4.1f)*lobe((v+.1f)*2.2f);
            row[i*3]=4+glow*18;
            row[i*3+1]=6+glow*30;
            row[i*3+2]=10+glow*44;
            dep[i]=255;
        }
        for(int a=0;a<=8;a++){
            float phi=phase+a*tau/8;
            float dx=std::sin(phi),dz=std::cos(phi);
            float R=a==8?0.f:rad;
            float coreR=a==8?.072f:.0443f;
            float ax=dx*R,az=dz*R;
            float back=(a==8?.57f:.35f+.65f*ease(dz*1.67f+.66f));
            for(int b=0;b<=10;b++){
                float tw=b*tau/10+1.14f*a-11.5f*y-rot*.46f;
                float bx=std::sin(tw),bz=std::cos(tw);
                float BR=b==10?0.f:coreR*.76f;
                float x=ax+bx*BR,z=az+bz*BR;
                float smallR=coreR*(b==10?.55f:.237f);
                float center=.5f*n+x*scale;
                float width=smallR*scale*std::sqrt(1.f+sq(R*4.3f*dz-11.5f*BR*bz));
                int left=std::max(0,int(center-width+.5f)),right=std::min(n,int(center+width+.5f));
                float ao=back*(b==10?.48f:.45f+.55f*ease((bx*dx+bz*dz)*.62f+.5f+spread));
                float brightness=(.5f+randf(a*200+b)*.77f)*ao;
                float inv=1.f/width;
                float angle=.94f*a-.15f*b;
                float shift=std::sin(4.f*y+angle*.04f+a*1.14f)*.35f;
                float gloss=.74f+.33f*std::sin(21.f*y+tw);
                float tilt=R*4.3f*dz-11.5f*BR*bz;
                float tracer=(b==2 || b==7)? sweep:0;
                for(int i=left;i<right;i++){
                    float nx=((i+.5f)-center)*inv;
                    float nz=std::sqrt(std::max(.0f,1.f-nx*nx));
                    float height=z+smallR*nz;
                    if(height<Z[i])continue;
                    Z[i]=height;
                    float groove=(nx*(1.f+.23f*nx*nx)+shift)*7.f;
                    float wire=std::floor(groove);
                    float f=groove-wire;
                    float micro=1.f-4.f*sq(f-.5f);
                    float noise=.62f+.52f*randf(int(wire)+b*47+a*881);
                    float aa=sat((width-4.f)*.058f*nz);
                    float carbon=1+aa*(noise*(.5f+.75f*micro)-1.f);
                    float hn=nx+(f-.5f)*.14f*aa;
                    float normal=hn+.11f*bx+.1f*dx;
                    float softbox=lobe((normal+.36f+.35f*tilt)*5.3f);
                    float softedge=lobe((normal+.56f+.35f*tilt)*22.f);
                    float fresnel=lobe((normal-.80f)*7.2f)+1.15f*lobe((normal+.91f)*14.f);
                    brightness*=.56f+.44f*ease((height-.03f)*12.f);
                    float base=brightness*carbon*(.061f+.075f*nz+.02f*bz);
                    float gleam=brightness*carbon*gloss*(softbox+.46f*softedge)*key;
                    float cold=brightness*carbon*fresnel*rim;
                    float flash=(2.1f+4.2f*tracer)*sweep*brightness*carbon*(.5f+.48f*dz)*(.18f+softbox+.4f*fresnel);
                    float shine=gleam+flash;
                    row[i*3]=tone(base*.81f+shine*.96f+cold*.52f);
                    row[i*3+1]=tone(base+shine*1.04f+cold*.78f);
                    row[i*3+2]=tone(base*1.33f+shine*1.17f+cold*1.16f);
                    dep[i]=byte(sat(std::abs(height-focus+v*.31f)*2.75f)*255);
                }
            }
        }
    }
}
struct Img{
    const byte *buf; int n;
    float sample(float x,float y,int c)const{
        float fx=std::clamp(x*n-.5f,0.f,n-1.001f),fy=std::clamp(y*n-.5f,0.f,n-1.001f);
        int i=int(fx),j=int(fy);
        float u=fx-i,v=fy-j;
        const byte *q=buf+3*(n*j+i)+c;
        return (q[0]*(1-u)+q[3]*u)*(1-v)+(q[n*3]*(1-u)+q[n*3+3]*u)*v;
    }
};
extern "C" void lens(byte*a,byte*b,byte*c,byte*d,byte*e,byte*f,byte*dep,int n,byte*out,int w,int h,float p){
    Img levels[]={{a,n},{b,n/2},{c,n/4},{d,n/8},{e,n/16},{f,n/32}};
    float ang=.41f-.32f*p;
    float co=std::cos(ang)/1.32f,si=std::sin(ang)/1.32f;
    float x0=.71f-.053f*p;
    for(int j=0;j<h;j++){
        float y=(j+.5f)/h-.5f;
        for(int i=0;i<w;i++){
            float x=(i+.5f-w*x0)/h;
            float u=.5f+x*co-y*si,v=.5f+x*si+y*co;
            float alpha=ease((.474f-std::abs(u-.5f))*7.f)*ease((.47f-std::abs(v-.5f))*8.f);
            float glow=lobe((x+.24f)*2.65f)*lobe((y+.14f)*3.2f);
            float noise=randf(j*w+i)-.5f;
            float bg[]={3.4f+glow*10.f,5.5f+16.f*glow,9.5f+26.f*glow};
            byte *dst=out+3*(w*j+i);
            if(alpha<=0){for(int k=0;k<3;k++)dst[k]=byte(bg[k]+noise);continue;}
            float blurry=dep[int(v*n)*n+int(u*n)]/255.f;
            float lod=std::min(4.99f,.24f+5.14f*blurry);
            int m=int(lod);
            float q=lod-m;
            for(int k=0;k<3;k++){
                float color=levels[m].sample(u,v,k)*(1-q)+levels[m+1].sample(u,v,k)*q;
                dst[k]=byte(bg[k]*(1-alpha)+alpha*color+noise*1.1f);
            }
        }
    }
}
