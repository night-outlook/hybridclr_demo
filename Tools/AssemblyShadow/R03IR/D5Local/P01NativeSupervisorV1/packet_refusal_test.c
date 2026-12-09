#include "packet.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static p01_json doc;
static char packet[2048];
static unsigned checks, failures;

static void check(int condition, const char *label)
{
    ++checks;
    if (!condition) { ++failures; fprintf(stderr, "FAIL %s\n", label); }
}

static enum p01_packet classify(const char *code, const char *result,
                               const char *record, const char *stage,
                               int normal, int exit_code)
{
    int size = snprintf(packet, sizeof packet,
        "{\"schemaVersion\": 1, \"toolVersion\": \"1.0.3\", "
        "\"requestId\": \"D5B-P01-RECONCILIATION-READER-R05\", "
        "\"readerResult\": \"NotEstablished\", \"result\": \"%s\", "
        "\"code\": \"%s\", \"record\": \"%s\", \"stage\": \"%s\", "
        "\"production\": {\"WEB_TO_LOCAL\": \"CLOSED_NO_LOCAL_EXECUTION\"}}\n",
        result, code, record, stage);
    if (size <= 0 || (size_t)size >= sizeof packet) exit(2);
    return p01_packet_classify(&doc, packet, (size_t)size, normal, exit_code);
}

int main(void)
{
    static const char *const unavailable[] = {"AnchorInputRequired", "ReaderRequiresAdmittedMacRuntime"};
    static const char *const selected_records[] = {
        "READ_OUTCOMES.json", "CAPTURE_IDENTITY.json", "LOCATION_OBSERVATIONS.json",
        "GIT_METADATA.json", "HOST_METADATA.json"
    };
    static const char *const selected_stages[] = {"ReadSelectedRecord", "ValidateSelectedRecord"};
    static const struct { const char *stage; const char *record; } contexts[] = {
        {"ValidateAnchors", "PriorSessionAnchors"},
        {"OpenArchive", "ORIGINALS_INDEX.json"}, {"ReadIndex", "ORIGINALS_INDEX.json"},
        {"ValidateIndex", "ORIGINALS_INDEX.json"}, {"ValidateInventory", "InventoryRecordSet"},
        {"ValidateCaptureIdentity", "CAPTURE_IDENTITY.json"},
        {"BindStreamReferences", "READ_OUTCOMES.json"}, {"BindGitAdmission", "GIT_METADATA.json"},
        {"SerializeProjection", "SelectedRecordSet"},
        {"ValidateFinalIdentity", "SelectedRecordSet"}, {"CloseDescriptors", "SelectedRecordSet"}
    };
    check(classify("ReaderSourceTransportInvalid", "StoppedRecordDiscrepancy",
                   "StandaloneReaderSource", "DecodePinnedSource", 1, 3) ==
          P01_PACKET_REFUSAL, "whitespace-bearing exact transport refusal");
    check(classify("ReaderSourceTransportInvalid", "StoppedRecordDiscrepancy",
                   "StandaloneReaderSource", "DecodePinnedSource", 1, 4) ==
          P01_PACKET_INVALID, "transport exit mismatch");
    check(classify("ReaderSourceTransportInterrupted", "StoppedRecordDiscrepancy",
                   "StandaloneReaderSource", "DecodePinnedSource", 1, 130) ==
          P01_PACKET_INVALID, "numeric transport interrupt remains invalid");
    check(classify("ReaderSourceTransportInvalid", "StoppedRecordDiscrepancy",
                   "NotApplicable", "RuntimeOrAnchorInput", 1, 3) ==
          P01_PACKET_INVALID, "transport context cannot become ordinary refusal");
    for (unsigned i = 0; i < 2; ++i) {
        check(classify(unavailable[i], "Unavailable", "NotApplicable", "RuntimeOrAnchorInput", 1, 4)
              == P01_PACKET_REFUSAL, "source unavailable exit4 pair");
        check(classify(unavailable[i], "Unavailable", "NotApplicable", "RuntimeOrAnchorInput", 1, 3)
              == P01_PACKET_INVALID, "unavailable cannot use exit3");
        check(classify(unavailable[i], "StoppedRecordDiscrepancy", "NotApplicable", "RuntimeOrAnchorInput", 1, 4)
              == P01_PACKET_INVALID, "unavailable code cannot claim discrepancy");
        check(classify(unavailable[i], "Unavailable", "PriorSessionAnchors", "ValidateAnchors", 1, 4)
              == P01_PACKET_INVALID, "unavailable has only runtime/input context");
    }
    check(classify("ReaderArgumentsInvalid", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 3) == P01_PACKET_REFUSAL, "ordinary source refusal");
    check(classify("ReaderArgumentsInvalid", "Unavailable", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 4) == P01_PACKET_INVALID, "arbitrary code cannot claim unavailable");
    check(classify("ReaderArgumentsInvalid", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 130) == P01_PACKET_INVALID, "late interrupt invalidates refusal tuple");
    check(classify("ReaderArgumentsInvalid", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 0, 3) == P01_PACKET_INVALID, "signal never becomes normal refusal");
    check(classify("ReaderInterrupted", "Unavailable", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 130) == P01_PACKET_INVALID, "reader interrupt remains invalid");
    check(classify("ReaderInterrupted", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 3) == P01_PACKET_INVALID, "interrupt cannot masquerade as exit3");
    check(classify("ReaderUnexpectedFailure", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 3) == P01_PACKET_REFUSAL, "unexpected failure public context");
    check(classify("ReaderUnexpectedFailure", "StoppedRecordDiscrepancy", "READ_OUTCOMES.json",
                   "ReadSelectedRecord", 1, 3) == P01_PACKET_INVALID, "unexpected failure cannot invent record context");
    for (unsigned i = 0; i < sizeof contexts / sizeof contexts[0]; ++i)
        check(classify("ReaderAccessDenied", "StoppedRecordDiscrepancy", contexts[i].record,
                       contexts[i].stage, 1, 3) == P01_PACKET_REFUSAL, "finite ordinary record/stage context");
    for (unsigned i = 0; i < 5; ++i)
        for (unsigned j = 0; j < 2; ++j)
            check(classify("ReaderAccessDenied", "StoppedRecordDiscrepancy", selected_records[i],
                           selected_stages[j], 1, 3) == P01_PACKET_REFUSAL, "selected record context roster");
    check(classify("ReaderAccessDenied", "StoppedRecordDiscrepancy", "PriorSessionAnchors",
                   "ReadSelectedRecord", 1, 3) == P01_PACKET_INVALID, "mismatched record and stage");
    check(classify("NotAReaderCode", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 3) == P01_PACKET_INVALID, "invented refusal code");
    check(classify("ReaderAccessDenied\\u0000", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 3) == P01_PACKET_INVALID, "control-bearing refusal code");
    check(classify("ReaderAccessDenied", "StoppedRecordDiscrepancy", "/private/unreviewed",
                   "RuntimeOrAnchorInput", 1, 3) == P01_PACKET_INVALID, "raw path is not a public record code");
    check(classify("ReaderAccessDenied", "StoppedRecordDiscrepancy", "NotApplicable",
                   "UnreviewedStage", 1, 3) == P01_PACKET_INVALID, "invented stage");
    check(classify("UnrecognizedReaderFailure", "StoppedRecordDiscrepancy", "NotApplicable",
                   "RuntimeOrAnchorInput", 1, 3) == P01_PACKET_REFUSAL, "source redacted unknown-code fallback");
    check(p01_packet_classify(&doc, NULL, 1, 1, 3) == P01_PACKET_INVALID,
          "null packet refused before dereference");
    check(p01_packet_classify(NULL, packet, strlen(packet), 1, 3) == P01_PACKET_INVALID,
          "null parser refused");
    printf("packet refusal source-host checks=%u failures=%u; inert source vocabulary only\n", checks, failures);
    return failures ? 1 : 0;
}
