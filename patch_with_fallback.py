#!/usr/bin/env python3
"""Patch a raw kernel Image with KernelPatch (kptools + kpimg).

Tries a plain patch first. Some kernels (e.g. Nebula 5.4 built with
newer clang) make kptools mis-detect the kallsyms_offsets table: its
backward zero-search walks far past the table head into preceding
rodata, so analyze_kallsym_info fails. Fallback: locate the real
offsets table (longest non-decreasing u32 run in the image), zero the
u32 immediately before it so kptools' heuristic lands on the table,
patch, then restore the original 4 bytes in the patched output.
"""
import argparse
import struct
import subprocess
import sys


def run_patch(kptools, kpimg, inp, outp):
    cmd = [kptools, "-p", "-i", inp, "-k", kpimg, "-o", outp]
    print("+", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    tail = r.stdout[-3000:]
    print(tail)
    return r.returncode


def verify_patched(kptools, image):
    r = subprocess.run([kptools, "-i", image, "-l"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(r.stdout[-1500:])
    return "patched=true" in r.stdout


def find_offsets_table(data):
    """Longest run of non-decreasing little-endian u32 values below 64MB.

    Returns byte offset of the run start, or None.
    """
    best_len = 0
    best_start = None
    run_start = 0
    run_len = 1
    prev = struct.unpack_from("<I", data, 0)[0]
    n = len(data) - 3
    for off in range(4, n, 4):
        v = struct.unpack_from("<I", data, off)[0]
        if v >= prev and v < 0x4000000:
            run_len += 1
            if run_len > best_len:
                best_len = run_len
                best_start = run_start
        else:
            run_start = off
            run_len = 1
        prev = v
    if best_len < 5000:
        return None
    print(f"offsets table candidate: start=0x{best_start:x} entries={best_len}")
    return best_start


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kptools", required=True)
    ap.add_argument("--kpimg", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rc = run_patch(args.kptools, args.kpimg, args.image, args.out)
    if rc == 0 and verify_patched(args.kptools, args.out):
        print("plain patch OK")
        return 0

    print("plain patch failed, applying offsets-table fallback...", flush=True)
    with open(args.image, "rb") as f:
        orig = bytearray(f.read())
    start = find_offsets_table(bytes(orig))
    if start is None or start < 4:
        print("could not locate kallsyms_offsets table", file=sys.stderr)
        return 1
    orig4 = bytes(orig[start - 4:start])
    mod = bytearray(orig)
    struct.pack_into("<I", mod, start - 4, 0)
    mod_path = args.image + ".mod"
    with open(mod_path, "wb") as f:
        f.write(mod)

    rc = run_patch(args.kptools, args.kpimg, mod_path, args.out)
    if rc != 0:
        print("fallback patch failed", file=sys.stderr)
        return rc

    # restore the original 4 bytes in the patched output
    with open(args.out, "r+b") as f:
        f.seek(start - 4)
        f.write(orig4)
    print(f"restored original bytes {orig4.hex()} at 0x{start - 4:x}")

    if not verify_patched(args.kptools, args.out):
        print("patched=true verification failed", file=sys.stderr)
        return 1
    print("fallback patch OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
