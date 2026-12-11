"""Compute expected Linux traces and framed byte identities using only Python."""
from hashlib import sha256
import json
import struct
import sys

NAMES = ("attempt.json", "stdout.bin", "stderr.bin", "events.bin",
         "caller_receipt.json", "manifest.json")
CAPS = (4096, 32769, 4097, 16384, 8192, 8192)
LIMIT, IDLE = 131072, 1048576


def record(kind, **kwargs):
    obj = dict(schemaVersion=1, record="P01" + kind, adjudication="Unadjudicated",
               recordAuthority="EvidenceOnly", **kwargs)
    return (json.dumps(obj, separators=(",", ":")) + "\n").encode("ascii")


def digest(data):
    return sha256(data).hexdigest()


def objects(name):
    """Build all six files independently, even when only a prefix will be written."""
    fault = name in ("unit", "full_call", "full_qualify")
    call = name not in ("qualify", "full_qualify")
    stdout = b"\xab" * (32769 if fault else 4097 if call else 0)
    stderr = b"\xcd" * (4097 if fault else 0)
    count = 256 if fault else int(call)
    events = b"".join(struct.pack("<8Q", i, 123, 4, 5, 6, 7, 8, 2**64 - i - 1)
                      for i in range(count))
    refusal = "RefuseAcceptanceAndLaunch"
    ids = dict(stableScopeSha256="1"*64, releaseSha256="2"*64, sessionSha256="3"*64,
               approvalSha256="4"*64)
    bound = dict(runtimeSha256="7"*64, targetR05LaunchReferenceSha256="8"*64,
                 executionMode="Call" if call else "Qualify",
                 actualInvocationSha256="9"*64, reviewedRequestSha256="a"*64)
    attempt = record("AttemptConsumption", consumption="ConsumedNoRetry",
                     recordLaunchAuthority="None", reloadDecision=refusal, **ids,
                     eligibilitySha256="5"*64, disjointnessSha256="6"*64, **bound,
                     fileCountLimit=6, payloadByteLimit=73730,
                     durabilityClaim="OnlyLivePrepareAcknowledgement")

    def stream(file, b):
        return dict(object=file, acquiredBytes=len(b), objectSha256=digest(b),
                    coverage="AcquiredPrefix" if fault else "CompleteStream",
                    eof=True, overflow=fault, completeStreamSha256=None if fault else digest(b))

    candidate = ("RefuseAcceptance" if fault else
                 "ConditionalCandidate" if call else "FixtureObservationOnly")
    receipt = record(
        "CallerReceipt", reloadDecision=refusal, candidateDecision=candidate,
        decisionCondition="TimelyLiveCleanControllerAckAndSameSupervisorNormalExit0",
        recordAloneSatisfiesDecisionCondition=False, **ids, **bound,
        liveExit0Meaning="LiveSelectedRecordDecisionOnly" if call else "RetainedSyntheticObservationOnly",
        t0Ns=120, snapshotNs=200, retentionCutoffNs=1000, firstFaultNsAtSnapshot=150 if fault else 0,
        firstFaultCodeAtSnapshot=42 if fault else 0, killStartedNsAtSnapshot=170 if fault else 0,
        laterEvents="NotAssertedBySnapshot",
        readerDecision="VerifiedSelectedRecordsPartialExit2" if call else "NotEstablished",
        wholeR04WrapperDigestNotRecorded=call,
        input=dict(bytes=10, written=10, handledSha256="b"*64, eof=True, closed=True,
                   childConsumptionProved=False),
        stdout=stream(NAMES[1], stdout), stderr=stream(NAMES[2], stderr),
        wait=dict(kind=1, value=2 if call else 0, directChildReaped=True),
        pipesClosed=True, ownershipResolved=True,
        events=dict(object=NAMES[3], records=count, recordBytes=64, completeThroughSnapshot=True,
                    objectSha256=digest(events)), ioCalls=dict(read=8, write=1, poll=2),
        retentionCompletion="OnlyLiveFinalAcknowledgement",
        provenance="CallerSelfReportUnderDeclaredRoot")
    data = [attempt, stdout, stderr, events, receipt]
    manifest = record(
        "AttemptManifest", reloadDecision=refusal, stableScopeSha256="1"*64,
        sessionSha256="3"*64, reviewedRequestSha256="a"*64,
        snapshotNs=200, firstFaultNsAtSnapshot=150 if fault else 0,
        bindingsDescribe="ExpectedImmutableSnapshotObjects",
        objects=[dict(name=NAMES[i], expectedBytes=len(b), sha256=digest(b), maximumBytes=CAPS[i],
                      mode="0600", ordinarySingleLink=True) for i, b in enumerate(data)],
        manifestMaximumBytes=8192, manifestSelfHash="OnlyLiveAcknowledgement",
        retentionCompletion="NotAssertedByRecord", fileCountLimit=6, payloadByteLimit=73730,
        operationLimit=131072, eventRecordLimit=256, eventRecordBytes=64,
        metadataCapacityAdditional=True, durabilityBackend="SourceHostFsyncOnlyNotDarwinEvidence",
        rawPrivateInputRetained=False)
    return data + [manifest]


def bounds():
    # Lengths include LF. Sum fixed key and punctuation lengths, then field widths.
    attempt = 577 + 10*64 + 7
    receipt = (1430 + 12*64 + 22+7+32 + 5*20 + 10+35 + 11*5 + 8+9 + 2*14 +
               2*66 + 1+10 + 3 + 3*20)
    manifest = (332 + 5*96 + 322 + 4 + sum(map(len, NAMES[:5])) + 8*64 +
                2*20 + 2*sum(len(str(x)) for x in CAPS[:5]) + 36)
    gross = attempt + receipt + manifest + sum(CAPS[1:4])
    # Faulted records have two null tokens and the shorter candidate label.
    fault = gross - 2*(66-4) - (22-16)
    # Clean records have no stderr, no probe byte, and zero fault and kill fields.
    clean = gross - 4097 - 1 - 47 - 8 - 3 - 7 - 19 - 3
    return dict(attempt=attempt, receipt=receipt, manifestLinux=manifest,
                manifestDarwin=manifest+5, grossLinux=gross, grossDarwin=gross+5,
                faultLinux=fault, faultDarwin=fault+5, cleanLinux=clean, cleanDarwin=clean+5,
                driverEventLimit=23, driverLinux=fault-(256-23)*64-2,
                driverDarwin=fault-(256-23)*64-2+5,
                sharedOperations=LIMIT, clockSamples=2*LIMIT+5, idleSleeps=IDLE,
                fullChunksLinux=112+5*32+18, fullChunksDarwin=112+5*32+18+6)


def trace(name, depth):
    """A clock tick is '?'. Other administrative markers consume no operation."""
    def write(i, length):
        if (name == "prep_budget" and i == 0) or (name == "final_budget" and i == 5):
            yield from [("interrupt", i, 0)] * LIMIT
        if name in ("short_budget", "exact_budget") and i == 5:
            yield from [("interrupt", i, 0)] * (LIMIT - 138 + int(name == "short_budget"))
        step = 1 if name in ("unit", "partial_attempt") or (i == 5 and name == "partial_manifest") else 4096
        for offset in range(0, length, step):
            yield "write", i, min(step, length-offset)
        yield from "ssyss"
        yield "durable", i, 0

    # r/t/d open root/transient/attempt. s is a stat, m a mkdir, y a
    # sync and c a parent close. > transfers the transient into slot 0.
    # | consumes the prepare acknowledgement. ! models a roster conflict.
    conflict = int(name.split("_")[1]) if name.startswith("roster_") else -1
    data = objects(name)
    yield from "?rs"
    if conflict == 0:
        yield "!"
    for component in range(1, depth+1):
        yield "s"
        if conflict == component:
            yield "!"
        yield from "tssc>"
    yield from "smdsss"
    if conflict == 5:
        yield "!"
    for i in range(6):
        yield "file", i, 0
        yield from "sss"
        if conflict == 6+i:
            yield "!"
    yield from write(0, len(data[0]))
    yield from "yysssss?|?sss?ss"
    for i in range(1, 6):
        yield from "ss"
        yield from write(i, len(data[i]))
    yield from "s"*15
    for slot in range(2, 8):
        yield "close", slot, 0
    yield from "yysss"
    yield "close", 1, 0
    yield "close", 0, 0
    yield "?"


def predict(name, depth=4, fail=0, expire=0):
    phase, code, err = "P", 0, 0
    ops = clocks = writes = created = durable = closed = unknown = held = peak = 0
    sleeps = dict(last_final=IDLE-2, last_prepare=IDLE-1).get(name, 0)
    lengths = [0]*6
    consumed = 0
    if name == "idle":
        phase, code, sleeps = "F", 15, IDLE
    else:
        for token in trace(name, depth):
            k, i, n = token if isinstance(token, tuple) else (token, 0, 0)
            if k == "!":
                code = 8
                break
            if k == ">":
                held, closed = 1, 0  # transient directory now occupies slot 0
                continue
            if k == "durable":
                durable |= 1 << i
                continue
            if k == "|":
                phase, consumed, sleeps = "F", 1, sleeps+1
                if sleeps == IDLE:
                    code = 15
                    break
                if name in ("cancel", "refused"):
                    code = 14
                    break
                continue
            clocks += 1
            if clocks == expire:
                code = 12
                break
            if phase == "F" and name == "regress":
                code = 17
                break
            if k == "?":
                continue
            if ops == LIMIT:
                code = 15
                break
            ops += 1
            if k in ("write", "interrupt"):
                writes += 1
            if k in ("close", "c"):
                held &= ~(1 << i)
                if ops == fail:
                    unknown |= 1 << i
                else:
                    closed |= 1 << i
            if ops == fail:
                code = dict(r=4, t=4, s=6, y=10, close=11, c=11).get(k, 9)
                err = 4 if code == 11 else 5  # Linux EINTR versus EIO
            elif (name == "directory_collision" and k == "m") or (
                    name == "file_collision" and k == "file" and i == 3):
                code, err = 5, 17
            elif k == "write":
                if name == "zero":
                    code, err = 9, 5
                else:
                    lengths[i] += n
            elif k in ("r", "t", "d"):
                held |= {"r": 1, "t": 256, "d": 2}[k]
            elif k == "m":
                created |= 1
            elif k == "file":
                created |= 2 << i
                held |= 4 << i
            peak = max(peak, held.bit_count())
            clocks += 1
            if clocks == expire:
                code, err = 12, 0
            if code:
                break
    payload = b"".join(b[:n] for b, n in zip(objects(name), lengths, strict=True))
    print(name, phase, code, err, ops, clocks, sleeps, created, durable, closed, unknown,
          held | unknown, consumed, int(not code), peak, writes, *lengths, len(payload),
          digest(payload), sep="\t")


def cases():
    for depth in range(1, 33):
        predict(f"depth_{depth}", depth)
    total = 112 + 5*4 + 6
    for op in range(1, total+1):
        predict(f"operation_{op}", fail=op)
    for cut in range(1, 2*total+6):
        predict(f"guard_{cut}", expire=cut)
    for name in ("qualify full_call full_qualify unit directory_collision file_collision zero "
                 "prep_budget final_budget exact_budget short_budget cancel refused regress "
                 "idle last_prepare last_final").split():
        predict(name, 32 if name == "unit" else 4)
    predict("overlap", fail=total, expire=2*total+4)
    predict("partial_attempt", expire=1+2*(32+5*4+1))
    predict("partial_manifest", expire=4+2*(total-33))
    for i in range(13):
        predict(f"roster_{i}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        cases()
    elif sys.argv[1:] == ["bounds"]:
        print(json.dumps(bounds(), indent=2))
    else:
        raise SystemExit(2)
