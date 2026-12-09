#include "request.h"
#include "hash.h"
#include "launch.h"
#include <string.h>
struct wire { unsigned char *out;const unsigned char *in;size_t size,pos;int bad,bind; };
static void body_pin(struct wire*w,const char*domain,size_t a,size_t an,size_t b,size_t bn,char out[65]){
 static const char hex[]="0123456789abcdef";unsigned char bytes[32];p01_sha256 h;
 const unsigned char*data=w->in?w->in:w->out;
 p01_sha256_init(&h);p01_sha256_update(&h,domain,strlen(domain));
 p01_sha256_update(&h,data+a,an);p01_sha256_update(&h,data+b,bn);p01_sha256_final(&h,bytes);
 for(unsigned i=0;i<32;i++){out[2*i]=hex[bytes[i]>>4];out[2*i+1]=hex[bytes[i]&15];}out[64]=0;
}
static uint64_t number(struct wire*w,uint64_t v,unsigned bytes){
 if(w->bad||w->size-w->pos<bytes){w->bad=1;return 0;}
 if(w->in){v=0;for(unsigned i=0;i<bytes;i++)v|=(uint64_t)w->in[w->pos+i]<<(8*i);}
 else for(unsigned i=0;i<bytes;i++)w->out[w->pos+i]=(unsigned char)(v>>(8*i));
 w->pos+=bytes;return v;
}
static void string(struct wire*w,char*s,size_t cap){
 size_t n=0;if(!w->in){while(n<cap&&s[n])n++;if(n==cap||n>65535){w->bad=1;return;}}
 n=(size_t)number(w,n,2);if(w->bad||n>=cap||w->size-w->pos<n){w->bad=1;return;}
 for(size_t i=0;i<n;i++){unsigned c=w->in?w->in[w->pos+i]:(unsigned char)s[i];if(c<32||c>=127){w->bad=1;return;}if(w->in)s[i]=(char)c;else w->out[w->pos+i]=(unsigned char)c;}
 if(w->in)s[n]=0;
 w->pos+=n;
}
#define U32(x) ((x)=(uint32_t)number(w,(x),4))
#define U64(x) ((x)=number(w,(x),8))
#define U16(x) ((x)=(uint16_t)number(w,(x),2))
#define U8(x) ((x)=(uint8_t)number(w,(x),1))
#define STR(x) string(w,(x),sizeof(x))
static void policy(struct wire*w,struct p01_obs_policy*p){U64(p->uid);U64(p->gid);U64(p->links);U32(p->mode);}
static void identity(struct wire*w,struct p01_store_identity*p){U64(p->device);U64(p->inode);}
static void scope(struct wire*w,struct p01_store_scope*s){
 STR(s->parent_path);identity(w,&s->parent);U64(s->owner_uid);
 STR(s->stable_scope_sha256);STR(s->release_sha256);STR(s->session_sha256);STR(s->approval_sha256);
 STR(s->eligibility_sha256);STR(s->disjointness_sha256);STR(s->runtime_sha256);STR(s->launch_sha256);
 U32(s->execution_mode);STR(s->actual_invocation_sha256);
 U32(s->fresh_scope_authorized);U32(s->forbidden_count);
 if(s->forbidden_count>P01_STORE_FORBIDDEN_MAX){w->bad=1;return;}
 for(unsigned i=0;i<s->forbidden_count;i++)identity(w,&s->forbidden[i]);
}
static void profile(struct wire*w,struct p01_obs_profile*p,struct p01_obs_plan*plan){
 size_t header=w->pos;
 U32(p->schema_version);U32(p->scope);U32(p->direct_same_image);
 size_t header_end=w->pos;
 STR(p->profile_sha256);STR(p->plan_sha256);
 size_t body=w->pos;
 STR(p->pe02_evidence_sha256);STR(p->installation_sha256);
 STR(p->capability_evidence_sha256);STR(p->selection_evidence_sha256);STR(p->inventory_evidence_sha256);
 STR(p->reader_source_sha256);STR(p->reader_launch_sha256);STR(p->reader_literal_sha256);STR(p->reader_argv_sha256);
 U16(p->object_count);U16(p->component_count);U16(p->ancestor_count);U16(p->absence_count);U16(p->selection_count);
 if(p->object_count>P01_OBS_OBJECTS||p->component_count>P01_OBS_COMPONENTS||p->ancestor_count>P01_OBS_ANCESTORS||p->absence_count>P01_OBS_ABSENCES||p->selection_count>P01_OBS_SELECTIONS){w->bad=1;return;}
 for(unsigned i=0;i<p->object_count;i++){struct p01_obs_object*x=&p->objects[i];STR(x->path);STR(x->expected_sha256);U32(x->storage);U32(x->expected_bytes);policy(w,&x->policy);}
 for(unsigned i=0;i<p->component_count;i++){struct p01_obs_component*x=&p->components[i];STR(x->name);STR(x->member);STR(x->membership_evidence_sha256);U16(x->role);U16(x->form);U16(x->object);U16(x->selection);U16(x->dependency_count);U8(x->root);U8(x->coverage);
  if(x->dependency_count>P01_OBS_DEPENDENCIES){w->bad=1;return;}for(unsigned j=0;j<x->dependency_count;j++)U16(x->dependencies[j]);}
 for(unsigned i=0;i<p->ancestor_count;i++){STR(p->ancestors[i].path);policy(w,&p->ancestors[i].policy);}
 for(unsigned i=0;i<p->absence_count;i++)STR(p->absences[i].path);
 for(unsigned i=0;i<p->selection_count;i++){struct p01_obs_selection*x=&p->selections[i];STR(x->rule_evidence_sha256);U16(x->rule);U16(x->count);U16(x->selected);if(x->count>P01_OBS_CANDIDATES){w->bad=1;return;}for(unsigned j=0;j<x->count;j++){U16(x->candidates[j].kind);U16(x->candidates[j].index);}}
 if(w->bad)return;
 char pin[65];body_pin(w,"P01G1ProfileV1",header,header_end-header,body,w->pos-body,pin);
 if(w->bind){strcpy(p->profile_sha256,pin);strcpy(plan->expected_profile_sha256,pin);}
 else if(strcmp(p->profile_sha256,pin)){w->bad=1;return;}
 size_t plan_start=w->pos;
 STR(plan->expected_profile_sha256);size_t profile_end=w->pos;
 STR(plan->expected_plan_sha256);size_t plan_body=w->pos;
 STR(plan->expected_pe02_evidence_sha256);
 U32(plan->chunk_bytes);U32(plan->acquired_bytes_maximum);U32(plan->metadata_calls_maximum);U32(plan->read_calls_maximum);U32(plan->filesystem_calls_maximum);U32(plan->private_result_bytes);U16(plan->total_seconds);U16(plan->cleanup_seconds);
 if(w->bad)return;
 body_pin(w,"P01G1PlanV1",plan_start,profile_end-plan_start,plan_body,w->pos-plan_body,pin);
 if(w->bind){strcpy(p->plan_sha256,pin);strcpy(plan->expected_plan_sha256,pin);}
 else if(strcmp(p->plan_sha256,pin)||strcmp(plan->expected_plan_sha256,pin)||strcmp(p->profile_sha256,plan->expected_profile_sha256))w->bad=1;
}
static int walk(struct wire*w,struct p01_request*r){
 static const unsigned char magic[8]={'P','0','1','G','1','R','1','\n'};
 if(w->size<8)return -1;
 if(w->in){if(memcmp(w->in,magic,8))return -1;}else memcpy(w->out,magic,8);w->pos=8;
 U32(r->mode);U32(r->setup_seconds);U32(r->fixture_case);U32(r->input_bytes);U32(r->self_bytes);
 STR(r->root_decision_sha256);STR(r->bootstrap_sha256);STR(r->runtime_admission_sha256);STR(r->caller_qualification_sha256);
 STR(r->continuity_sha256);STR(r->decision_sha256);STR(r->input_sha256);STR(r->self_path);STR(r->self_sha256);
 scope(w,&r->store);
 if(r->mode==P01_MODE_OBSERVE)profile(w,&r->profile,&r->plan);
 return w->bad?-1:0;
}
static int validate(const struct p01_request*r){
 if(r->mode<1||r->mode>3||!r->setup_seconds||r->setup_seconds>120||!p01_digest_valid(r->root_decision_sha256)||!p01_digest_valid(r->bootstrap_sha256)||!p01_digest_valid(r->decision_sha256))return -1;
 if(!p01_digest_valid(r->store.stable_scope_sha256)||!p01_digest_valid(r->store.release_sha256)||!p01_digest_valid(r->store.session_sha256)||!p01_digest_valid(r->store.approval_sha256)||!p01_digest_valid(r->store.eligibility_sha256)||!p01_digest_valid(r->store.disjointness_sha256)||r->store.fresh_scope_authorized!=1||r->store.owner_uid==0||!r->store.parent.inode||r->store.parent_path[0]!='/')return -1;
 if(r->mode==P01_MODE_OBSERVE){
  if(r->fixture_case||r->input_bytes||r->input_sha256[0]||r->self_path[0]||r->self_sha256[0]||r->self_bytes||r->profile.scope!=P01_OBS_EXTERNAL_COMPARISON)return -1;
  /* Reserve the driver's fixed envelope before any observation effects. The
   * raw observer itself conservatively requires its full fixed result size. */
  if(r->plan.private_result_bytes<1024u+sizeof(struct p01_obs_result))return -1;
  return p01_observer_validate(&r->profile,&r->plan)==P01_OBS_OK?0:-1;
 }
 if(!p01_digest_valid(r->runtime_admission_sha256)||strcmp(r->runtime_admission_sha256,r->store.runtime_sha256)||!p01_digest_valid(r->input_sha256)||!r->input_bytes||r->input_bytes>4096||strcmp(r->store.launch_sha256,P01_LAUNCH_SHA)||r->store.execution_mode!=r->mode||!p01_digest_valid(r->store.actual_invocation_sha256))return -1;
 if(r->mode==P01_MODE_CALL){if(r->fixture_case||r->self_path[0]||r->self_sha256[0]||r->self_bytes||!p01_digest_valid(r->caller_qualification_sha256)||!p01_digest_valid(r->continuity_sha256))return -1;}
 else if(r->fixture_case<1||r->fixture_case>12||r->self_path[0]!='/'||!p01_digest_valid(r->self_sha256)||!r->self_bytes||r->self_bytes>1048576)return -1;
 return 0;
}
int p01_request_decode(struct p01_request*r,const void*data,size_t n,const char*expected){
 char digest[65];if(!r||!data||n<8||n>P01_REQUEST_MAX||!p01_digest_valid(expected))return -1;
 p01_sha256_hex(data,n,digest);if(strcmp(digest,expected))return -1;memset(r,0,sizeof *r);
 struct wire w={NULL,data,n,0,0,0};
 if(walk(&w,r)||w.pos!=n||validate(r))return -1;
 /* This runtime-only field is deliberately absent from the wire: the verified
  * outer pin transitively binds every approved reference without a self-hash. */
 memcpy(r->store.reviewed_request_sha256,expected,65);return 0;
}
int p01_request_encode(const struct p01_request*r,void*out,size_t cap,size_t*length){
 /* The walker only assigns each scalar its same value on encode. Copy avoids
  * mutating caller-owned immutable data; fixed bounded storage, no heap. */
 if(!r||!out||!length||cap>P01_REQUEST_MAX||validate(r))return -1;
 /* Caller serializes before publication; the object is read-only in this path. */
 struct wire w={out,NULL,cap,0,0,0};
 /* No concurrent mutation is allowed. A local copy's fixed capacity is <1 MiB. */
 struct p01_request copy=*r;int rc=walk(&w,&copy);if(!rc)*length=w.pos;return rc;
}
int p01_request_observation_pins(struct p01_request*r,void*scratch,size_t cap){
 if(!r||!scratch||cap>P01_REQUEST_MAX||r->mode!=P01_MODE_OBSERVE)return -1;
 /* Pure preparation only. Metadata excluded from each own hash avoids a
  * self-reference. The temporary encoding is discarded; encode again after
  * independently reviewing the resulting pins and complete external request. */
 struct wire w={scratch,NULL,cap,0,0,1};
 return walk(&w,r)||validate(r)?-1:0;
}
