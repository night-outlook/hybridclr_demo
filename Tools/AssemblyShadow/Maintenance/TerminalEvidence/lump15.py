"""Syntax-only transformation. Active includes require independent compiler evidence."""
from .captured import read, require
from .stage15 import digest, verify


def derive(capsule, project, lump, original_dependencies):
    """Inputs are absolute paths from an independently validated build inventory.

    This does not authorize a compile or substitute for installation verification.
    The consumer must bind the emitted bytes, argv and actual dependency scans.
    """
    manifest = verify(capsule)
    require(project.resolve(strict=True) == project and project.is_dir() and
            not capsule.is_relative_to(project) and not project.is_relative_to(capsule),
            'independent roots')
    vm = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'
    original = vm/'AssemblyShadow.cpp'
    probe = vm/'AssemblyShadowR03Probe.cpp'
    diagnostic = capsule/'diagnostic/vm/AssemblyShadow.cpp'
    require(lump.is_relative_to(project/'Library/Bee') and lump.name.endswith('.lump.cpp')
            and {original, lump} <= original_dependencies and diagnostic not in original_dependencies,
            'original dependency join')
    original_bytes = read(original)
    probe_bytes = read(probe)
    require(original_bytes == read(capsule/'reference/vm/AssemblyShadow.cpp') and
            probe_bytes == read(capsule/'diagnostic/vm'/probe.name), 'installed source mismatch')
    source = read(lump)
    anchor = b'#include "' + str(original).encode() + b'"'
    require(source.count(b'AssemblyShadow.cpp') == 1 and anchor in source.splitlines() and
            b'"' not in bytes(diagnostic) and b'\n' not in bytes(diagnostic) and
            b'\r' not in bytes(diagnostic), 'VM include')
    replacement = b'#include "' + bytes(diagnostic) + b'"'
    derived = source.replace(anchor, replacement)
    return derived, dict(capsule=manifest, installedVM=digest(original_bytes),
                         installedProbe=digest(probe_bytes), originalLump=digest(source),
                         diagnosticVM=digest(read(diagnostic)), derivedLump=digest(derived),
                         quoteDirectory=str(vm))
