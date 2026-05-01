CVE‑2026‑31431 (“Copy Fail”) Mitigation Runbook

Overview

CVE‑2026‑31431, also known as “Copy Fail,” is a critical local privilege‐escalation vulnerability
affecting the Linux kernel’s algif_aead crypto interface.  First introduced in
2017 as part of an in‑place optimisation, this bug allows an unprivileged
user to corrupt four bytes of any file cached in memory.  Attackers can
target setuid binaries such as /usr/bin/su and gain instant root access on
the first attempt with no race condition.  The vulnerability exists only in
memory; the on‑disk files remain unchanged, making forensic detection
extremely difficult.  Containers provide no isolation because the kernel’s
page cache is shared across the entire host.

The issue was privately reported to the kernel security team on March 23,
2026, fixed in mainline commit a664bf3d603d on April 1, and publicly
disclosed on April 29.  All mainstream distributions shipping kernels built
between 2017 and the adoption of the fix are affected.

Impact

* Any user on a multi‑tenant system can become root.
* Compromises container runtimes (Kubernetes pods, CI runners).
* Memory corruption never touches disk, hindering detection.

Mitigation Strategy

The safest approach is immediate mitigation followed by a kernel update.
This repository includes a script to automate mitigation and assist with
updating the kernel on common distributions.

1 – Disable the vulnerable module

Prevent the vulnerable module from loading by adding an install rule in
/etc/modprobe.d and unloading it if currently loaded.  This blocks
creation of AEAD AF_ALG sockets and neutralises the exploit path.  The
provided script will perform this action automatically.  If you cannot
apply the script, run the following commands manually:
