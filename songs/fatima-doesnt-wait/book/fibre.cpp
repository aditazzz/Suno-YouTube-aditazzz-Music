#include <cstdint>
#include <cmath>
#include <algorithm>
static inline uint8_t clamp(int n){return (uint8_t)std::clamp(n,0,255);}
// Same 2048 point paper screen, sampled in the coordinates of the principal sheet.
// Bilinear phase comes from signed 16:16 increments, not the frame number.
static inline int fibre(const signed char *b,unsigned X,unsigned Y) {
 unsigned x=(X>>16)&2047,y=(Y>>16)&2047,u=(X>>8)&255,v=(Y>>8)&255;
 unsigned i=y*2048,j=((y+1)&2047)*2048,x1=(x+1)&2047;
 int d=b[i+x]*(256-u)+b[i+x1]*u;
 int e=b[j+x]*(256-u)+b[j+x1]*u;
 return (d*(256-int(v))+e*int(v)+32768)>>16;
}
extern "C" void impress(unsigned char*rgb,const unsigned char*base,const unsigned char*soft,const signed char*grain,int w,int h,const int*geo,int night){
 const float r=1.f/w;
 for(int y=0;y<h;++y){
  unsigned char *out=rgb+4*y*w;
  unsigned gx=geo[0]+unsigned(y)*geo[4],gy=geo[1]+unsigned(y)*geo[5];
  float yy=(y*r-.208f);yy=yy*yy*1.75f;
  for(int x=0;x<w;++x,gx+=geo[2],gy+=geo[3]){
   int i=(x+y*w)*4;
   float xx=x*r-.465f;float d=xx*xx+yy;
   int light=std::min(53,int(105.f*d+145.f*d*d))-5;
   int edge=std::min(178,std::max(0,int((d-.187f)*900.f)));
   const auto p=base+i;
   int tone=p[1];int tooth=fibre(grain,gx,gy);
   int k=(x>0 && y>0 && x<w-1 && y<h-1)? ((int(p[4*w+5])-int(p[1-4*w-4]))>>4):0;
   int dust=(tooth*(161+(255-tone)/3))>>7;
   int isgold=p[0]>p[2]+68 && p[1]>112 && p[1]>p[2]+38;
   if(isgold)dust+=tooth*2;
   for(int c=0;c<3;++c){
    const int s=p[c]+((edge*(int(soft[i+c])-p[c]))>>8);
    int weight=night? ((s+80)>>1):((s+62)*(8+c))>>3;
    int b=s+dust+k-((light*weight)>>8);
    out[x*4+c]=clamp(b);
   }
   out[x*4+3]=255;
  }
 }
}
