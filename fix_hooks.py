#!/usr/bin/env python3
"""Add the missing KernelSU reboot hook (ksu_handle_sys_reboot) that
KernelSU-Next's Kbuild checks for in manual-hook mode.

TogoFire's Nebula ksu branch already ships manual hooks in fs/exec.c,
fs/open.c, fs/read_write.c and fs/stat.c, but not kernel/reboot.c --
which is the one file KernelSU-Next's Kbuild greps for.
Idempotent: does nothing if the hook is already present.
"""
import os
import sys

path = os.path.expanduser("~/nebula-ksu-src/kernel/reboot.c")
if len(sys.argv) > 1:
    path = sys.argv[1]

with open(path) as f:
    src = f.read()

if "ksu_handle_sys_reboot" in src:
    print("hook already present, nothing to do")
    sys.exit(0)

lines = src.splitlines(keepends=True)

# 1) extern declaration right before SYSCALL_DEFINE4(reboot, ...)
decl = (
    "#ifdef CONFIG_KSU\n"
    "extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);\n"
    "#endif\n\n"
)
idx = next(i for i, l in enumerate(lines) if l.startswith("SYSCALL_DEFINE4(reboot"))
lines.insert(idx, decl)

# 2) hook call right after "int ret = 0;" inside the reboot syscall
call = "#ifdef CONFIG_KSU\n\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);\n#endif\n"
for i in range(idx, len(lines)):
    if lines[i].strip() == "int ret = 0;":
        lines.insert(i + 1, call)
        break
else:
    print("ERROR: anchor 'int ret = 0;' not found in reboot syscall", file=sys.stderr)
    sys.exit(1)

with open(path, "w") as f:
    f.writelines(lines)
print("reboot hook installed in", path)
