#ifndef P01_FIXTURE_H
#define P01_FIXTURE_H
#include <stddef.h>
/* Finite native synthetic subjects only. Never imports/executes the literal. */
int p01_fixture_entry(int argc,char **argv);
const unsigned char *p01_fixture_input(size_t *length);
int p01_fixture_clean(unsigned id,const void *out,size_t n,int exit_code);
int p01_invocation_pin(char *const *argv,char *const *env,const char *cwd,char out[65]);
#endif
