#ifndef P01_DRIVER_H
#define P01_DRIVER_H

/*
 * Native one-shot integration. The main thread is the timing controller.
 * Startup clock/signal/thread initialization and final process termination
 * remain explicit bootstrap/platform dependencies. No join or file operation
 * occurs in the running controller. This entry never returns.
 */
_Noreturn void p01_driver_run(unsigned mode, const char *request_sha256,
                             const char *invoked_executable);

#endif
