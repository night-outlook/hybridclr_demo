#ifndef P01_JSON_H
#define P01_JSON_H
#include <stddef.h>
#include <stdint.h>
#define P01_JSON_BYTES 32768u
#define P01_JSON_TOKENS 8192u
#define P01_JSON_DEPTH 24u
enum p01_json_type { J_OBJECT=1,J_ARRAY,J_STRING,J_NUMBER,J_TRUE,J_FALSE,J_NULL };
typedef struct { uint32_t type,start,length,child,next,count; } p01_jtoken;
typedef struct { p01_jtoken t[P01_JSON_TOKENS]; unsigned char strings[P01_JSON_BYTES+1];
 const unsigned char *input; size_t size,pos,used; uint32_t count; int error; } p01_json;
int p01_json_parse(p01_json *,const void *,size_t);
uint32_t p01_json_get(const p01_json *,uint32_t,const char *);
int p01_json_string(const p01_json *,uint32_t,const char *);
int p01_json_integer(const p01_json *,uint32_t,int64_t *);
int p01_json_keys(const p01_json *,uint32_t,const char *const *,size_t);
int p01_utf8(const void *,size_t);
#endif
