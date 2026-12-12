"""Observed macOS archive and link inputs. No tool invocation."""
import hashlib
from pathlib import Path
import re

from batch_contract import require, sha
from build_provenance import canonical_path


def archive_members(archive, objects):
    """Read regular ar files with short or BSD extended names, in command order."""
    members = {}
    with archive.open('rb') as stream:
        require(stream.read(8) == b'!<arch>\n', 'Unsupported archive format')
        while header := stream.read(60):
            require(len(header) == 60 and header[58:] == b'`\n', 'Malformed archive header')
            name = header[:16].rstrip().decode()
            size = int(header[48:58])
            end = stream.tell() + size
            require(0 <= size and end <= archive.stat().st_size, 'Truncated archive')
            if name.startswith('#1/'):
                n = int(name[3:])
                require(0 < n <= min(size, 4096), 'Invalid extended member name')
                name = stream.read(n).rstrip(b'\0').decode()
            elif name != '/':
                name = name.removesuffix('/')
            if name in ('/', '__.SYMDEF', '__.SYMDEF SORTED', '__.SYMDEF_64', '__.SYMDEF_64 SORTED'):
                stream.seek(end)
            else:
                require(len(members) < len(objects), 'Extra archive member')
                obj = objects[len(members)]
                require(obj.name == name and name not in members, 'Unexpected or duplicate archive member')
                remaining = obj.stat().st_size
                require(0 <= end - stream.tell() - remaining < 8, 'Member length mismatch')
                digest = hashlib.sha256()
                while remaining:
                    block = stream.read(min(remaining, 1024 * 1024))
                    require(block, 'Truncated member')
                    digest.update(block)
                    remaining -= len(block)
                require(not stream.read(end - stream.tell()).strip(b'\n') and digest.hexdigest() == sha(obj),
                        'Archive member bytes changed')
                members[name] = dict(path=str(obj), sha256=digest.hexdigest())
            if size % 2:
                require(stream.read(1) == b'\n', 'Invalid archive padding')
    require(len(members) == len(objects) > 0, 'Missing archive member')
    return members


def link_inputs(args, path, retain):
    """Expand direct and clang-forwarded ld file lists. No implicit library search."""
    tokens = []
    it = iter(args)
    for arg in it:
        if arg.startswith('-Wl,'):
            tokens.extend(arg[4:].split(','))
        elif arg == '-Xlinker':
            tokens.append(next(it, ''))
        else:
            tokens.append(arg)
    materials = []
    link_map = None
    it = iter(tokens)
    for arg in it:
        if arg in ('-dylib', '-dynamiclib', '-pie'):
            continue
        if arg == '-map':
            require(link_map is None, 'Duplicate map')
            link_map = path(next(it, ''))
            continue
        if arg == '-filelist':
            names = retain(path(next(it, ''))).decode('utf-8').splitlines()
            require(names and all(names), 'Empty link file list')
        else:
            names = [arg]
        for name in names:
            require(not name.startswith('-') and name.endswith(('.o', '.a')),
                    'Indirect link inputs require separate evidence')
            materials.append(path(name))
    require(materials, 'Missing direct link inputs')
    return materials, link_map


def map_members(link_map, output, archives, objects, path):
    """Match selected Apple ld object rows, including archive(member) and archive[ordinal](member)."""
    text = canonical_path(link_map, directory=False).read_text()
    require(text.count('# Object files:') == 1 and text.count('# Sections:') == 1 and
            re.findall(r'^# Path: (.+)$', text, re.M) == [str(output)] and
            re.findall(r'^# Arch: (.+)$', text, re.M) == ['arm64'], 'Wrong link map')
    rows = text.split('# Object files:')[1].split('# Sections:')[0].strip().splitlines()
    selected = []
    direct = set()
    indices = set()
    for row in rows:
        entry = re.fullmatch(r'\[\s*(\d+)\]\s+(.+)', row)
        require(entry and int(entry[1]) not in indices, 'Ambiguous map row')
        index, value = int(entry[1]), entry[2]
        indices.add(index)
        if index == 0 and value == 'linker synthesized':
            continue
        member = re.fullmatch(r'(.+\.a)(?:\[\d+\])?\(([^()]+)\)', value)
        if member:
            archive, name = path(member[1]), member[2]
            require(archive in archives and name in archives[archive], 'Unknown linked member')
            selected.append(dict(index=index, archive=str(archive), member=name, **archives[archive][name]))
        else:
            require(path(value) in objects, 'Unknown linked object')
            direct.add(path(value))
    require(direct == set(objects) and (selected or direct), 'Incomplete link map')
    return selected
