# Reviewed native build specification only. Running this target is a separate
# G2/build action; this source publication does not assign a Local command.
SOURCES = main.c driver.c backend_darwin.c control.c hash.c json.c launch.c packet.c request.c fixture.c observer.c private_io.c store.c

.PHONY: native
native:
	@test "$$(uname -s)" = Darwin
	@test -n "$(NATIVE_CC)" -a -n "$(NATIVE_SYSROOT)" -a -n "$(NATIVE_OUT)"
	@case "$(NATIVE_CC):$(NATIVE_SYSROOT):$(NATIVE_OUT)" in /*:/*:/*) ;; *) exit 70;; esac
	@test -x "$(NATIVE_CC)" -a -d "$(NATIVE_SYSROOT)"
	@test ! -e "$(NATIVE_OUT)" -a ! -L "$(NATIVE_OUT)"
	"$(NATIVE_CC)" -std=c11 -Os -Wall -Wextra -Werror -pedantic -D_DARWIN_C_SOURCE -arch arm64 -mmacosx-version-min=13.0 -isysroot "$(NATIVE_SYSROOT)" -pthread $(SOURCES) -lproc -o "$(NATIVE_OUT)"
