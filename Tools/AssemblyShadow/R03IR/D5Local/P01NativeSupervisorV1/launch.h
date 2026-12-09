#ifndef P01_LAUNCH_H
#define P01_LAUNCH_H
#include <stddef.h>
const char *p01_launch_path(void);
char *const *p01_launch_argv(void);
char *const *p01_launch_environment(void);
int p01_launch_verify(void);
int p01_input_verify(const void *,size_t,const char *expected_sha256);
#define P01_READER_SOURCE_SHA "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8"
#define P01_LAUNCH_SHA "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076"
#define P01_LITERAL_SHA "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc"
#define P01_ARGV_SHA "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2"
#endif
