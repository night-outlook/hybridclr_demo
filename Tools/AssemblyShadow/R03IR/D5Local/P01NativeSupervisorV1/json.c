#include "json.h"
#include <limits.h>
#include <string.h>
static void ws(p01_json *d){while(d->pos<d->size&&(d->input[d->pos]==' '||d->input[d->pos]=='\t'||d->input[d->pos]=='\r'||d->input[d->pos]=='\n'))d->pos++;}
static uint32_t tok(p01_json *d,uint32_t type){if(d->count+1>=P01_JSON_TOKENS){d->error=1;return 0;}uint32_t n=++d->count;memset(&d->t[n],0,sizeof d->t[n]);d->t[n].type=type;return n;}
static int put(p01_json *d,unsigned c){if(d->used>=P01_JSON_BYTES){d->error=1;return 0;}d->strings[d->used++]=(unsigned char)c;return 1;}
static int hex(unsigned char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;if(c>='A'&&c<='F')return c-'A'+10;return -1;}
static int u16(p01_json *d,uint32_t *v){*v=0;for(unsigned i=0;i<4;i++){if(d->pos==d->size)return 0;int h=hex(d->input[d->pos++]);if(h<0)return 0;*v=*v*16+(unsigned)h;}return 1;}
static uint32_t string(p01_json *d){
 uint32_t n=tok(d,J_STRING);if(!n)return 0;d->t[n].start=(uint32_t)d->used;d->pos++;
 while(d->pos<d->size){unsigned c=d->input[d->pos++];
  if(c=='"'){d->t[n].length=(uint32_t)d->used-d->t[n].start;return n;}
  if(c<32||c>=128)break; /* R05 transport is ASCII JSON, UTF-8 only after decoding escapes. */
  if(c=='\\'){
   if(d->pos==d->size)break;
   c=d->input[d->pos++];
   switch(c){case '"':case '\\':case '/':break;case 'b':c=8;break;case 'f':c=12;break;case 'n':c=10;break;case 'r':c=13;break;case 't':c=9;break;
    case 'u':{uint32_t v,lo;if(!u16(d,&v))goto bad;
     if(v>=0xd800&&v<=0xdbff){if(d->size-d->pos<6||d->input[d->pos++]!='\\'||d->input[d->pos++]!='u'||!u16(d,&lo)||lo<0xdc00||lo>0xdfff)goto bad;v=0x10000+((v-0xd800)<<10)+(lo-0xdc00);}
     else if(v>=0xdc00&&v<=0xdfff)goto bad;
     if(v<0x80)c=v;
     else {if(v<0x800){if(!put(d,0xc0|(v>>6)))goto bad;}
      else if(v<0x10000){if(!put(d,0xe0|(v>>12))||!put(d,0x80|((v>>6)&63)))goto bad;}
      else {if(!put(d,0xf0|(v>>18))||!put(d,0x80|((v>>12)&63))||!put(d,0x80|((v>>6)&63)))goto bad;}
      c=0x80|(v&63);}break;}
    default:goto bad;
   }
  }
  if(!put(d,c))break;
 }
 bad:d->error=1;return 0;
}
static int same(const p01_json*d,uint32_t a,uint32_t b){return d->t[a].length==d->t[b].length&&!memcmp(d->strings+d->t[a].start,d->strings+d->t[b].start,d->t[a].length);}
static uint32_t value(p01_json*d,unsigned depth){
 if(depth>P01_JSON_DEPTH){d->error=1;return 0;}ws(d);if(d->pos==d->size)goto bad;
 unsigned c=d->input[d->pos];if(c=='"')return string(d);
 if(c=='{'||c=='['){uint32_t n=tok(d,c=='{'?J_OBJECT:J_ARRAY),tail=0;if(!n)return 0;d->pos++;ws(d);
  if(d->pos<d->size&&d->input[d->pos]==(c=='{'?'}':']')){d->pos++;return n;}
  for(;;){uint32_t first,v;
   if(c=='{'){if(d->pos==d->size||d->input[d->pos]!='"')goto bad;first=string(d);if(!first)goto bad;
    for(uint32_t k=d->t[n].child;k;k=d->t[d->t[k].next].next)if(same(d,k,first))goto bad;
    ws(d);if(d->pos==d->size||d->input[d->pos++]!=':')goto bad;v=value(d,depth+1);if(!v)goto bad;d->t[first].next=v;
   }else {first=v=value(d,depth+1);if(!v)goto bad;}
   if(tail)d->t[tail].next=first;else d->t[n].child=first;tail=v;d->t[n].count++;ws(d);
   if(d->pos==d->size)goto bad;
   unsigned end=d->input[d->pos++];if(end==(c=='{'?'}':']'))return n;if(end!=',')goto bad;ws(d);
  }
 }
 if(c=='t'||c=='f'||c=='n'){const char*s=c=='t'?"true":c=='f'?"false":"null";size_t l=strlen(s);if(d->size-d->pos<l||memcmp(d->input+d->pos,s,l))goto bad;d->pos+=l;return tok(d,c=='t'?J_TRUE:c=='f'?J_FALSE:J_NULL);}
 {size_t start=d->pos;if(c=='-'){d->pos++;if(d->pos==d->size)goto bad;}
  if(d->input[d->pos]=='0')d->pos++;
  else {if(d->input[d->pos]<'1'||d->input[d->pos]>'9')goto bad;do{d->pos++;}while(d->pos<d->size&&d->input[d->pos]>='0'&&d->input[d->pos]<='9');}
  if(d->pos<d->size&&d->input[d->pos]=='.'){d->pos++;size_t p=d->pos;while(d->pos<d->size&&d->input[d->pos]>='0'&&d->input[d->pos]<='9')d->pos++;if(p==d->pos)goto bad;}
  if(d->pos<d->size&&(d->input[d->pos]=='e'||d->input[d->pos]=='E')){d->pos++;if(d->pos<d->size&&(d->input[d->pos]=='+'||d->input[d->pos]=='-'))d->pos++;size_t p=d->pos;while(d->pos<d->size&&d->input[d->pos]>='0'&&d->input[d->pos]<='9')d->pos++;if(p==d->pos)goto bad;}
  if(d->pos-start>32)goto bad;
  uint32_t n=tok(d,J_NUMBER);if(!n)return 0;d->t[n].start=(uint32_t)start;d->t[n].length=(uint32_t)(d->pos-start);return n;}
 bad:d->error=1;return 0;
}
int p01_json_parse(p01_json*d,const void*p,size_t n){
 if(!d||!p||!n||n>P01_JSON_BYTES)return -1;
 d->input=p;d->size=n;d->pos=d->used=d->count=0;d->error=0;
 uint32_t root=value(d,1);ws(d);return root==1&&!d->error&&d->pos==n?0:-1;
}
int p01_json_string(const p01_json*d,uint32_t n,const char*s){return n&&n<=d->count&&d->t[n].type==J_STRING&&d->t[n].length==strlen(s)&&!memcmp(d->strings+d->t[n].start,s,strlen(s));}
uint32_t p01_json_get(const p01_json*d,uint32_t o,const char*s){if(!o||o>d->count||d->t[o].type!=J_OBJECT)return 0;for(uint32_t k=d->t[o].child;k;k=d->t[d->t[k].next].next)if(p01_json_string(d,k,s))return d->t[k].next;return 0;}
int p01_json_integer(const p01_json*d,uint32_t n,int64_t*out){
 if(!n||n>d->count||d->t[n].type!=J_NUMBER)return 0;
 const unsigned char*p=d->input+d->t[n].start;size_t l=d->t[n].length,i=0;uint64_t v=0;int neg=p[0]=='-';if(neg)i++;
 for(;i<l;i++){if(p[i]<'0'||p[i]>'9')return 0;unsigned digit=p[i]-'0';if(v>(UINT64_C(9223372036854775807)+(unsigned)neg-digit)/10)return 0;v=v*10+digit;}
 if(neg)*out=v==UINT64_C(9223372036854775808)?INT64_MIN:-(int64_t)v;else*out=(int64_t)v;return 1;
}
int p01_json_keys(const p01_json*d,uint32_t o,const char*const*keys,size_t n){if(!o||d->t[o].type!=J_OBJECT||d->t[o].count!=n)return 0;for(size_t i=0;i<n;i++)if(!p01_json_get(d,o,keys[i]))return 0;return 1;}
int p01_utf8(const void *data,size_t n){const unsigned char*p=data;for(size_t i=0;i<n;){uint32_t c=p[i++],v;unsigned k;if(c<128)continue;if(c>=0xc2&&c<=0xdf){v=c&31;k=1;}else if(c>=0xe0&&c<=0xef){v=c&15;k=2;}else if(c>=0xf0&&c<=0xf4){v=c&7;k=3;}else return 0;if(n-i<k)return 0;unsigned need=k;while(k--){c=p[i++];if((c&0xc0)!=0x80)return 0;v=(v<<6)|(c&63);}if((need==1&&v<0x80)||(need==2&&v<0x800)||(need==3&&v<0x10000)||v>0x10ffff||(v>=0xd800&&v<=0xdfff))return 0;}return 1;}
