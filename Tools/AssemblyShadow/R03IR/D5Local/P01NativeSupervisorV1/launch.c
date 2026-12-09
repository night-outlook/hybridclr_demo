#include "launch.h"
#include "hash.h"
#include "json.h"
#include <string.h>
#include "r05_literal.inc"
static char *const argv_data[]={"/usr/bin/python3","-I","-S","-B","-c",(char*)p01_r05_literal,"--anchors-stdin",NULL};
static char *const env_data[]={"LANG=C","LC_ALL=C","PATH=/usr/bin:/bin:/usr/sbin:/sbin",NULL};
const char *p01_launch_path(void){return argv_data[0];}
char *const *p01_launch_argv(void){return argv_data;}
char *const *p01_launch_environment(void){return env_data;}
int p01_launch_verify(void){char hash[65];if(sizeof p01_r05_literal!=51954||strlen((const char*)p01_r05_literal)!=51953)return 0;p01_sha256_hex(p01_r05_literal,51953,hash);return !strcmp(hash,P01_LITERAL_SHA);}
int p01_input_verify(const void*p,size_t n,const char*expected){char hash[65];if(!p||!n||n>4096||!p01_digest_valid(expected)||!p01_utf8(p,n))return 0;p01_sha256_hex(p,n,hash);return !strcmp(hash,expected);}
