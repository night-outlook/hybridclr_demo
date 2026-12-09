#define _POSIX_C_SOURCE 200809L
#include "fixture.h"
#include "launch.h"
#include "hash.h"
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
extern char **environ;
static const unsigned char input[]={ 's','y','n','t','h','e','t','i','c','\n' };
static const char packet[]="{\"kind\":\"SyntheticNativeObservation\",\"inputBytes\":10,\"runtimeAdmitted\":false,\"callerQualified\":false}\n";
const unsigned char*p01_fixture_input(size_t*n){*n=sizeof input;return input;}
static int allwrite(int fd,const void*p,size_t n){size_t done=0;for(unsigned i=0;done<n&&i<65536;i++){ssize_t w=write(fd,(const unsigned char*)p+done,n-done);if(w<=0)return -1;done+=(size_t)w;}return done==n?0:-1;}
static int bytes(int fd,size_t n){unsigned char b[1024];memset(b,'X',sizeof b);while(n){size_t k=n<sizeof b?n:sizeof b;if(allwrite(fd,b,k))return -1;n-=k;}return 0;}
int p01_fixture_entry(int argc,char**argv){
 if(argc<2||strcmp(argv[1],"--g1-fixture"))return -1;
 if(argc!=4||strlen(argv[2])>2)return 75;
 unsigned id=0;for(const char*p=argv[2];*p;p++){if(*p<'0'||*p>'9')return 75;id=id*10+(unsigned)(*p-'0');}if(id<1||id>12)return 75;
 if(strcmp(argv[3],p01_launch_argv()[5])||!p01_launch_verify())return 75;
 char cwd[4];if(!getcwd(cwd,sizeof cwd)||strcmp(cwd,"/"))return 75;
 char*const*expected=p01_launch_environment();unsigned e=0;for(;e<4&&environ[e];e++)if(e>=3||strcmp(environ[e],expected[e]))return 75;if(e!=3)return 75;
 unsigned char got[4097];size_t n=0;for(unsigned calls=0;calls<8192;calls++){if(n==sizeof got)return 75;ssize_t k=read(0,got+n,sizeof got-n);if(k<0)return 75;if(!k)break;n+=(size_t)k;}if(n!=sizeof input||memcmp(got,input,n))return 75;
 if(id==4||id==5)return bytes(1,id==4?32768:32769)?74:2;
 if(id>=6&&id<=8)return bytes(2,id==6?1:id==7?4096:4097)?74:2;
 if(id==9){if(allwrite(1,packet,sizeof packet-1))return 74;(void)raise(SIGTERM);return 75;}
 if(id>=10){if(id==11&&(close(1)!=0))return 75;if(id==12){struct sigaction a;memset(&a,0,sizeof a);a.sa_handler=SIG_IGN;if(sigemptyset(&a.sa_mask)||sigaction(SIGTERM,&a,NULL))return 75;}const struct timespec t={301,0};(void)nanosleep(&t,NULL);return 75;}
 return allwrite(1,packet,sizeof packet-1)?74:2;
}
int p01_fixture_clean(unsigned id,const void*out,size_t n,int code){if(code!=2)return 0;if(id>=1&&id<=3)return n==sizeof packet-1&&!memcmp(out,packet,n);if(id==4){if(n!=32768)return 0;const unsigned char*p=out;for(size_t i=0;i<n;i++)if(p[i]!='X')return 0;return 1;}return 0;}
static void word(p01_sha256*s,uint32_t n){unsigned char b[4];for(unsigned i=0;i<4;i++)b[i]=(unsigned char)(n>>(8*i));p01_sha256_update(s,b,4);}
int p01_invocation_pin(char*const*argv,char*const*env,const char*cwd,char out[65]){
 p01_sha256 s;unsigned char digest[32];static const char hex[]="0123456789abcdef";p01_sha256_init(&s);p01_sha256_update(&s,"P01G1InvocationV1",17);
 char*const*lists[2]={argv,env};for(unsigned l=0;l<2;l++){unsigned n=0;while(n<16&&lists[l][n])n++;if(n==16)return -1;word(&s,n);for(unsigned i=0;i<n;i++){size_t z=strnlen(lists[l][i],65537);if(z>65536)return -1;word(&s,(uint32_t)z);p01_sha256_update(&s,lists[l][i],z);}}
 size_t n=strnlen(cwd,4097);if(n>4096)return -1;word(&s,(uint32_t)n);p01_sha256_update(&s,cwd,n);p01_sha256_final(&s,digest);for(unsigned i=0;i<32;i++){out[2*i]=hex[digest[i]>>4];out[2*i+1]=hex[digest[i]&15];}out[64]=0;return 0;
}
