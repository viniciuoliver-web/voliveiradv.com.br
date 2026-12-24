// Galeria de colunas brancas com sol lateral (path tracing simples). Uso: ./galeria W H SPP saida.ppm
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nor(V a){return mul(a,1/sqrtf(dot(a,a)));}
typedef struct{V a,b;}B;
static B bx[64];static int nb=0;
static void box(float x0,float x1,float y0,float y1,float z0,float z1){bx[nb].a=v(x0,y0,z0);bx[nb++].b=v(x1,y1,z1);}
static float hit(V o,V d,V*n,float tm){float best=tm;V i=v(1/d.x,1/d.y,1/d.z);
 for(int k=0;k<nb;k++){float x1=(bx[k].a.x-o.x)*i.x,x2=(bx[k].b.x-o.x)*i.x,y1=(bx[k].a.y-o.y)*i.y,y2=(bx[k].b.y-o.y)*i.y,z1=(bx[k].a.z-o.z)*i.z,z2=(bx[k].b.z-o.z)*i.z;
  float tx=fminf(x1,x2),ty=fminf(y1,y2),tz=fminf(z1,z2),t0=fmaxf(tx,fmaxf(ty,tz)),t1=fminf(fmaxf(x1,x2),fminf(fmaxf(y1,y2),fmaxf(z1,z2)));
  if(t0<t1&&t0>1e-4f&&t0<best){best=t0;if(n)*n=t0==tx?v(d.x>0?-1:1,0,0):t0==ty?v(0,d.y>0?-1:1,0):v(0,0,d.z>0?-1:1);}}
 return best;}
static inline float rnd(uint32_t*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return(*s>>8)*(1.f/16777216);}
int main(int c,char**g){int W=atoi(g[1]),H=atoi(g[2]),S=atoi(g[3]);
 box(-20,90,-1,0,-40,60);                 // piso
 box(-20,60,4.3f,5.1f,-2.6f,2.75f);       // laje
 box(-20,60,0,4.3f,-3.0f,-2.6f);          // parede
 for(int k=0;k<26;k++)box(-3.2f+k*2.15f,-2.68f+k*2.15f,0,4.3f,1.95f,2.47f); // colunas
 box(-20,60,0,.16f,1.75f,2.75f);          // degrau sob as colunas
 V sun=nor(v(-.42f,.60f,.80f));V cam=v(0,1.62f,-.70f),f=nor(v(1,.075f,-.13f)),r=nor(v(-f.z,0,f.x)),u=v(r.y*f.z-r.z*f.y,r.z*f.x-r.x*f.z,r.x*f.y-r.y*f.x);
 float*im=malloc(W*H*12);float fv=.74f;
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){uint32_t s=(y*W+x)*2654435761u|1;for(int k=0;k<8;k++)rnd(&s);V A=v(0,0,0);
  for(int q=0;q<S;q++){float px=((x+rnd(&s))/W*2-1)*fv,py=(1-(y+rnd(&s))/H*2)*fv*H/W;V d=nor(add(f,add(mul(r,px),mul(u,py)))),o=cam;V T=v(1,1,1);
   for(int b=0;b<6;b++){V n;float t=hit(o,d,&n,1e9f);
    if(t>1e8f){float h=fmaxf(d.y,0);V sk=v(.86f-.20f*h,.90f-.15f*h,.955f-.07f*h);A=add(A,v(T.x*sk.x,T.y*sk.y,T.z*sk.z));break;}
    V p=add(add(o,mul(d,t)),mul(n,1e-3f));float al=n.y>.5f?.70f:.80f;T=v(T.x*al,T.y*al,T.z*al*1.005f);
    V l=nor(add(sun,mul(v(rnd(&s)-.5f,rnd(&s)-.5f,rnd(&s)-.5f),.035f)));float nl=dot(n,l);
    if(nl>0&&hit(p,l,0,1e9f)>1e8f){A=add(A,v(T.x*nl*1.55f,T.y*nl*1.48f,T.z*nl*1.38f));}
    float a=6.2831853f*rnd(&s),z=2*rnd(&s)-1,m=sqrtf(1-z*z);d=nor(add(n,v(m*cosf(a),m*sinf(a),z*.999f)));o=p;}}
  for(int k=0;k<3;k++)im[(y*W+x)*3+k]=(&A.x)[k]/S;}
 FILE*o=fopen(g[4],"wb");fwrite(im,12,W*H,o);fclose(o);}
