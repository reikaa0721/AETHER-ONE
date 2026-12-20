#include <cmath>
#include <algorithm>
using namespace std;
using B=unsigned char;
inline float sat(float a){return clamp(a,0.f,1.f);}
inline B col(float a){return clamp(a,0.f,255.f);}
inline float sm(float a){a=sat(a);return a*a*(3-2*a);}
extern "C" void composite(B *img,B *over,int n){
for(int j=0;j<n;j++,over+=4,img+=3){
 int a=over[3];if(!a)continue;
 for(int k=0;k<3;k++)img[k]=(over[k]*a+img[k]*(255-a)+127)/255;
}}
extern "C" void world(B *out,B *day,B *night,B *cloud,int w,int h,float cx,float cy,float r,float lon,float lat,float sx,float sy,float sz,float exposure){
auto read=[](B *map,float x,float y,int n=1){
 int u=int(x),v=clamp(int(y),0,4094);float a=x-u,b=sat(y-v);
 B *p=map+n*(v*8192+(u&8191)),*q=map+n*(v*8192+((u+1)&8191));
 return ((1-a)*p[0]+a*q[0])*(1-b)+b*((1-a)*p[8192*n]+a*q[8192*n]);
};
float at=clamp(0.015f*r,5.f,32.f),scale=1/sqrt(sx*sx+sy*sy+sz*sz);
sx*=scale;sy*=scale;sz*=scale;
for(int j=0;j<h;j++)for(int i=0;i<w;i++,out+=3){
 float x=(i-cx)/r,y=(cy-j)/r,d=sqrt(x*x+y*y),height=(d-1)*r;
 if(height>at*15) continue;
 float z=sqrt(max(0.f,1-d*d)),sun=x*sx+y*sy+z*sz,limb=(x*sx+y*sy)/max(.01f,d);
 float near=sm((limb+.09f)*4),glow=(.014f+near*.66f+1.6f*pow(sat(limb),12.f))*exposure;
 float air=glow*(exp(-abs(height)/at*.85f)*.83f+.14f*exp(-abs(height)/at*.19f));
 float rim=glow*exp(-abs(height)/at*4);
 float color[3]={float(out[0]),float(out[1]),float(out[2])};
 if(d<=1){
 float u=8192+1303.797f*(atan2(x,z*cos(lat)-y*sin(lat))+lon+3.14159265f);
 float v=2048-1303.797f*asin(clamp(y*cos(lat)+z*sin(lat),-1.f,1.f));
 float l=read(cloud,u,v)/255, shadow=read(cloud,u-3*sx,v+3*sy)/255;
 float c=sat(l*1.46f),sunlight=sm((sun+.08f)*5.3f)*sqrt(sat(sun+.05f))*exposure;
 float spec=pow(sat(2*sun*z-sz),48.f)*sunlight;
 float k=sat((read(day+2,u,v,3)-read(day,u,v,3))/32);
 float ice=sm(sun*7+.5f);
 float haze=pow(1-z,3.f)*ice*exposure;
 float city=max(0.f,read(night,u,v,3)-9.f)*(1-ice)*(.97f-c*.69f);
 for(int a=0;a<3;a++){
 float base=read(day+a,u,v,3);
 float surface=base*(.68f-k*.37f)+(a==2?35:a==1?10:1)*k;
 float ocean=spec*k*(a==0?183:218);
 float sky=(a==0?19:a==1?83:168)*(.19f*sunlight+haze);
 float lit=(surface*sunlight+ocean)*(1-shadow*.64f)*(1-c)+c*(214+60*(l-shadow))*sunlight;
 color[a]=lit+sky+city*(a==0?1.45f:a==1?.93f:.49f)+(a==0?1:a==1?3:7)+(.017f*base+6*c);
 }}
 for(int a=0;a<3;a++){
 float f=color[a]+air*(a==0?24:a==1?108:215)+rim*(a==0?148:a==1?154:145);
 out[a]=col(f<216?f:216+39*(1-exp(-(f-216)/39)));
 }
}}
