/* stdin s16le mono -> MS ADPCM, 22-byte blocks of 32 frames */
#include <stdio.h>
#include <string.h>
static const int A[]={230,230,230,230,307,409,512,614,768,614,512,409,307,230,230,230},C1[]={256,512,0,192,240,460,392},C2[]={0,-256,0,64,0,-208,-232};
static int cl(int v){return v>32767?32767:v<-32768?-32768:v;}
static double enc(const short*x,int p,int d0,unsigned char*n){int s1=x[1],s2=x[0],d=d0;double e=0;for(int i=2;i<32;i++){int pr=(s1*C1[p]+s2*C2[p])>>8,df=x[i]-pr,q=(df>=0?df+d/2:df-d/2)/d;if(q>7)q=7;if(q<-8)q=-8;int r=cl(pr+q*d);double z=x[i]-r;e+=z*z;s2=s1;s1=r;n[i-2]=q&15;d=d*A[q&15]>>8;if(d<16)d=16;}return e;}
int main(){short x[32];while(fread(x,2,32,stdin)==32){unsigned char o[22],best[30];int bp=0,bd=16;double b=1e30;for(int p=0;p<7;p++)for(int d=16;d<20000;d=d*5/4+1){unsigned char n[30];double e=enc(x,p,d,n);if(e<b){b=e;bp=p;bd=d;memcpy(best,n,30);}}
 o[0]=bp;short v=bd;memcpy(o+1,&v,2);memcpy(o+3,&x[1],2);memcpy(o+5,&x[0],2);for(int i=0;i<15;i++)o[7+i]=best[2*i]<<4|best[2*i+1];fwrite(o,1,22,stdout);}return 0;}
