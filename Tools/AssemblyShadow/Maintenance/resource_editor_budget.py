"""Read-only dual-cache planning after 65d0ded1. Never grants admission."""
import hashlib
import json
import tarfile

from resource_capacity import GIB, MIB, RAW, HOLDS, LOGS, ROSTER, require
from resource_editor_admission import PREVIOUS as TASK, RECEIPT, sha, digest, COORD
from resource_registry import CACHE
from resource_supervisor import measure, read
from space_policy import VARIANT_POOL

IMAGE = VARIANT_POOL/TASK/'editor.sparseimage'
LOG = COORD/'maintenance'/('editor-'+TASK)
RETAINED = 2748329984
IMAGE_SHA = 'ce1d07e00fa738fd2fc2d2b99adc85619c1a718a34812ecc4928c22490818c20'
BUILTIN = 384819200


def rounded(n):
    return (n+4095)//4096*4096


def archives():
    require(sha(read(RECEIPT))=='2b3518ba3b8e8e72b00c129536cb74a8adb6d35840a132f26bac19e1a98dd25d',
            'receipt drift')
    npm = read(LOG/'pi-npm.json')
    require(sha(npm)=='2bf55aa38649c63c9112c5f86e9f8d71deb45737945b51112da015bff754392f',
            'private inventory drift')
    rows = json.loads(npm)['files']
    for name,(length,h) in rows.items():
        path = CACHE.parent/name
        require(path.is_relative_to(CACHE) and path.resolve(strict=True)==path and
                path.stat().st_size==length and digest(path)==h, 'cache member drift')
    sizes = []
    for name,spec in json.loads(read(RECEIPT))['packages'].items():
        path = CACHE/name/spec['version']/'package.tgz'
        require(path.resolve(strict=True)==path and path.is_file(), 'cache path')
        with path.open('rb') as stream:
            require(hashlib.file_digest(stream,'sha256').hexdigest()==spec['archiveSha256'],
                    'archive drift')
            stream.seek(0)
            with tarfile.open(fileobj=stream) as tar:
                expanded = sum(rounded(x.size) for x in tar if x.isfile())
            require(digest(path)==spec['archiveSha256'], 'archive changed')
            sizes.append((rounded(path.stat().st_size),expanded))
    return sum(rounded(n) for n,_ in rows.values()),sum(y for _,y in sizes),max(y for _,y in sizes)


def estimate(sample, sizes):
    rows = sample.rows.copy()
    require(rows.pop(TASK,None)==RETAINED and sample.whole==RAW+RETAINED, 'retained image drift')
    require(sha(json.dumps(rows,sort_keys=True,separators=(',',':')).encode())==ROSTER,
            'prior inventory drift')
    compressed,expanded,largest = sizes
    require((compressed,expanded,largest)==(707092480,1409363968,1183211520), 'archive geometry')
    charge = sample.whole+sum(HOLDS)
    persistent = compressed + 2*expanded + BUILTIN
    # Stress assumptions, never a forecast or an enforced limit.
    allowances = dict(projectMiB=32,filesystemMiB=448,compilerMiB=512,
                      tempMiB=128,shutdownMiB=128)
    stress = persistent+expanded+sum(allowances.values())*MIB
    return dict(allowances=allowances, stressBytes=stress, stressMargin6GiB=6*GIB-stress,
                charged=charge, free=sample.free, generationDeficit=charge+6*GIB-26*GIB,
                concurrentCacheBytes=persistent, withLargestExtraction=persistent+largest,
                withAllExtractions=persistent+expanded, beforeLaunchRoom=sample.free-74*GIB-LOGS,
                registryTreeStageMargin=sample.free-74*GIB-LOGS-1469063168,
                executionAuthorized=False)


if __name__=='__main__':
    require(IMAGE.resolve(strict=True)==IMAGE and IMAGE.stat().st_nlink==1 and
            digest(IMAGE)==IMAGE_SHA, 'image identity')
    sizes = archives()
    print(json.dumps(estimate(measure(VARIANT_POOL,IMAGE_SHA),sizes),sort_keys=True))
