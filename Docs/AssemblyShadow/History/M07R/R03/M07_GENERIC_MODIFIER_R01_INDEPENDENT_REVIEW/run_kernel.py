"""Reproduce the independent source-body kernel from the pinned V2 Git objects.
No Unity, Player, native installation or working-tree change. Run with the VM
checkout path: python3 -B run_kernel.py /path/to/il2cpp_plus
"""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

V2 = "abd8adb01a3693a3d0ba85e54324c5899afd5b31"
KERNEL = "6f86caf595dab3c31a00f70ade6936772fdc5c5e46f5237f89c4a245bf8bb71b"
SPECS = (
    ("compare", "libil2cpp/metadata/Il2CppTypeCompare.cpp",
     "    template<typename T>", "\n    bool Il2CppTypeEqualityComparer::AreEqual",
     "19f80bbfc15aed572e85497c413aa572e1999a65136aad23f0096a2f88ea1cf8"),
    ("shape", "libil2cpp/vm/AssemblyShadowLogicalMethod.h",
     "inline void MethodFailure", "\ninline std::string GenericContract",
     "ca9bf3c47bddc272df8da541ce5f34dcb6d9b2df1a7a4965771d9c2f063d406d"),
    ("tuple", "libil2cpp/metadata/Il2CppGenericInstCompare.cpp",
     "    bool Il2CppGenericInstCompare::operator()", "\n} /* namespace vm */",
     "e753845b22e1fab126cb27b3c48b51ff67ff31187a361f55cbf335421eb1d5e3"),
    ("class", "libil2cpp/metadata/Il2CppGenericClassCompare.cpp",
     "    bool Il2CppGenericClassCompare::operator()", "\n} /* namespace vm */",
     "cf1c022def560f1c3f488bce2d6811b30d8f8e7e17f75180db336d51797e3b21"),
)


def verify(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise RuntimeError("source identity mismatch")


def main():
    vm = Path(sys.argv[1]).resolve(strict=True)
    here = Path(__file__).resolve().parent
    kernel = (here / "exact_kernel.cpp").read_bytes()
    verify(kernel, KERNEL)
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
    with tempfile.TemporaryDirectory(prefix="r03-ir-kernel-") as tmp:
        tmp = Path(tmp)
        for name, path, start, stop, digest in SPECS:
            s = subprocess.check_output(["git", "-C", str(vm), "show",
                                         V2 + ":" + path], env=env).decode()
            i = s.index(start)
            data = (s[i:s.index(stop, i)].rstrip() + "\n").encode()
            verify(data, digest)
            (tmp / (name + ".inc")).write_bytes(data)
        (tmp / "exact_kernel.cpp").write_bytes(kernel)
        for flags in (["-O2", "-Wall", "-Wextra", "-pedantic"],
                      ["-O1", "-fsanitize=address,undefined",
                       "-fno-sanitize-recover=undefined", "-fno-omit-frame-pointer"]):
            exe = tmp / "kernel"
            subprocess.run([os.environ.get("CXX", "c++"), "-std=c++11", *flags,
                            str(tmp / "exact_kernel.cpp"), "-o", str(exe)], check=True)
            subprocess.run([str(exe)], check=True, env=dict(os.environ, ASAN_OPTIONS="detect_leaks=1"))


if __name__ == "__main__":
    main()
