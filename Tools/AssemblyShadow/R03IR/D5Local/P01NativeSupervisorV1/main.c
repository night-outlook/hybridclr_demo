#if !defined(__APPLE__)
#error "p01-supervisor is a Darwin-native executable; no host fallback"
#endif

#include "driver.h"
#include "fixture.h"
#include "hash.h"
#include "request.h"
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
    unsigned mode;
    int fixture;
    /* Internal, finite native subjects; the carried R05 literal stays data. */
    if (argc >= 2 && !strcmp(argv[1], "--g1-fixture")) {
        fixture = p01_fixture_entry(argc, argv);
        _Exit(fixture < 0 ? 75 : fixture);
    }
    if (argc != 3 || !p01_digest_valid(argv[2])) _Exit(70);
    if (!strcmp(argv[1], "observe")) mode = P01_MODE_OBSERVE;
    else if (!strcmp(argv[1], "qualify")) mode = P01_MODE_QUALIFY;
    else if (!strcmp(argv[1], "call")) mode = P01_MODE_CALL;
    else _Exit(70);
    p01_driver_run(mode, argv[2], argv[0]);
}
