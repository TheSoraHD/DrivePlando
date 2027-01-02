#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
#define SR 48000
static u8 wd[1<<21]; static u32 smp0; 
typedef struct{float*d;int n,loop;}S; static S sm[256]; static int ns; static u32 so[256];
static S*smp(u32 off){ for(int i=0;i<ns;i++)if(so[i]==off)return &sm[i]; S*s=&sm[ns]; so[ns++]=off; s->d=malloc(4*28*20000); s->n=0; s->loop=-1; int a=0,b=0,ls=-1; static const int f0[]={0,60,115,98,122},f1[]={0,0,-52,-55,-60};
 for(u8*p=wd+smp0+off;;p+=16){int sh=p[0]&15,f=p[0]>>4,fl=p[1]; if(f>4)f=0; if(fl&4)ls=s->n; if(fl==7&&0)break; for(int i=0;i<28;i++){int v=(p[2+i/2]>>(4*(i&1)))&15; v=(short)(v<<12)>>sh; v+=(a*f0[f]+b*f1[f]+32)>>6; if(v>32767)v=32767; if(v<-32768)v=-32768; b=a;a=v; s->d[s->n++]=v/32768.f;} if(fl&1){if(fl&2)s->loop=ls<0?0:ls;break;}}
 return s;}
typedef struct{int on,tr,key,st;S*s;double pos,inc;int env,cnt;u16 a1,a2;float g,pan;}V; static V v[256];
static int step(int*env,int*cnt,int sh,int st,int dec,int ex){ int c=1<<(sh>11?sh-11:0); int s=(dec?-8+st:7-st)*(1<<(sh<11?11-sh:0)); if(ex&&!dec&&*env>0x6000)c*=4; if(++*cnt>=c){*cnt=0; if(ex&&dec)s=(int)floor(s*(double)*env/32768.); *env+=s; if(*env>32767)*env=32767; if(*env<0)*env=0;} return *env;}
/* events: sample track type a b */
int main(int c,char**a){FILE*f=fopen(a[1],"rb");fread(wd,1,sizeof wd,f);fclose(f); u32 ni=*(u32*)(wd+8),nr=*(u32*)(wd+12); u32 tab=0x20+((ni*4+15)&~15); smp0=tab+nr*0x20;
 int total=atoi(a[2]); double wet=atof(a[3]); f=fopen(a[4],"wb"); float vol[32],ex[32],pan[32];int pr[32]={0}; for(int i=0;i<32;i++)vol[i]=ex[i]=1,pan[i]=64;
 static float cb[2][8][4000],ab[2][4][1000]; static int ci[2][8],ai[2][4]; static float lp[2][8]; int cl[8]={1215,1293,1390,1476,1548,1623,1695,1760},al[4]={605,480,371,245};
 int t,ty,x,y; long s; int have=scanf("%ld %d %d %d %d",&s,&t,&ty,&x,&y)==5; int mx=0,steal=0;
 for(long n=0;n<total;n++){ while(have&&s<=n){ 
   if(ty==0){ u8*in=wd+*(u32*)(wd+0x20+4*pr[t]); u8*r=in; while(r[20]<x&&!(r[1]&2)&&r[20]!=127)r+=32; int k=-1; for(int i=0;i<256;i++)if(!v[i].on){k=i;break;} if(k<0){steal++;k=0;} V*q=&v[k]; q->on=1;q->tr=t;q->key=x;q->st=0;q->s=smp(*(u32*)(r+4)); q->pos=0; q->inc=pow(2,(x-60+*(int*)(r+16)/16777216.)/12); q->env=0;q->cnt=0;q->a1=*(u16*)(r+12);q->a2=*(u16*)(r+14); q->g=y/127.f*r[22]/127.f; q->pan=r[23]<128?r[23]-64:0;}
   else if(ty==1){for(int i=0;i<256;i++)if(v[i].on&&v[i].tr==t&&v[i].key==x&&v[i].st<3){v[i].st=3;v[i].cnt=0;break;}}
   else if(ty==2)vol[t]=x/127.f; else if(ty==3)ex[t]=x/127.f; else if(ty==4)pan[t]=x; else if(ty==5)pr[t]=x;
   have=scanf("%ld %d %d %d %d",&s,&t,&ty,&x,&y)==5;}
  float L=0,R=0; int act=0; for(int i=0;i<256;i++){V*q=&v[i]; if(!q->on)continue; act++; int p=(int)q->pos; double fr=q->pos-p; S*w=q->s; 
    #define G(z) ((z)<0?0.f:(z)<w->n?w->d[z]:w->loop>=0?w->d[w->loop+((z)-w->n)%(w->n-w->loop)]:0.f)
    float m1=G(p-1),y0=G(p),y1=G(p+1),y2=G(p+2); float c1=.5f*(y1-m1),c2=m1-2.5f*y0+2*y1-.5f*y2,c3=.5f*(y2-m1)+1.5f*(y0-y1); float o=((c3*fr+c2)*fr+c1)*fr+y0;
    int e; if(q->st==0){e=step(&q->env,&q->cnt,(q->a1>>10)&31,(q->a1>>8)&3,0,q->a1>>15);if(e>=32767)q->st=1;} else if(q->st==1){e=step(&q->env,&q->cnt,(q->a1>>4)&15,0,1,1);if(e<=((q->a1&15)+1)*0x800)q->st=2;} else if(q->st==2){ if(((q->a2>>8)&31)==31)e=q->env; else e=step(&q->env,&q->cnt,(q->a2>>8)&31,(q->a2>>6)&3,(q->a2>>14)&1,q->a2>>15);} else {e=step(&q->env,&q->cnt,q->a2&31,0,1,(q->a2>>5)&1);if(e<=0)q->on=0;}
    o*=e/32768.f*q->g*vol[q->tr]*ex[q->tr]; float pp=pan[q->tr]+q->pan; if(pp<0)pp=0;if(pp>127)pp=127; float th=pp/127.f*1.5707963f; L+=o*cosf(th);R+=o*sinf(th);
    q->pos+=q->inc; if(q->pos>=w->n){if(w->loop>=0){while(q->pos>=w->n)q->pos-=w->n-w->loop;}else q->on=0;}}
  if(act>mx)mx=act; float in=(L+R)*.015f,ow[2]; for(int h=0;h<2;h++){float o=0;for(int i=0;i<8;i++){int l=cl[i]+h*23;float*b=&cb[h][i][ci[h][i]];o+=*b;lp[h][i]=*b*.7f+lp[h][i]*.3f;*b=in+lp[h][i]*.82f;if(++ci[h][i]>=l)ci[h][i]=0;} for(int i=0;i<4;i++){float*b=&ab[h][i][ai[h][i]];float z=*b;*b=o+z*.5f;o=z-o;if(++ai[h][i]>=al[i]+h*23)ai[h][i]=0;} ow[h]=o;}
  float out[2]={L+ow[0]*(float)wet*3,R+ow[1]*(float)wet*3}; fwrite(out,4,2,f);} fclose(f); fprintf(stderr,"max voices %d stolen %d samples %d\n",mx,steal,ns);return 0;}
