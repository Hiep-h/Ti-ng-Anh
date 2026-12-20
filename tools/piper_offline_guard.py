"""Fail-closed Linux network isolation for private offline speech synthesis.

Uses a kernel-enforced libseccomp filter inherited by threads and child processes.
No network sockets can be opened; no connections or network send syscalls.
The renderer never loads the ONNX/Piper runtime until this guard is active.
"""
import ctypes
import ctypes.util
import errno
import os
import socket
import sys

def deny_network():
    if sys.platform != 'linux':
        raise RuntimeError('Private render requires Linux with libseccomp; use Ubuntu offline.')
    # Refuse inherited socket descriptors, including redirected stdin/stdout.
    for name in os.listdir('/proc/self/fd'):
        try:
            if os.readlink('/proc/self/fd/'+name).startswith('socket:'):
                raise RuntimeError('Inherited socket present; use local file/pipe descriptors only.')
        except FileNotFoundError:
            pass
    library=ctypes.util.find_library('seccomp')
    if not library:
        raise RuntimeError('libseccomp is required; install libseccomp2 before rendering.')
    lib=ctypes.CDLL(library,use_errno=True)
    lib.seccomp_init.argtypes=[ctypes.c_uint32];lib.seccomp_init.restype=ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes=[ctypes.c_char_p];lib.seccomp_syscall_resolve_name.restype=ctypes.c_int
    lib.seccomp_rule_add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint];lib.seccomp_rule_add.restype=ctypes.c_int
    lib.seccomp_load.argtypes=[ctypes.c_void_p];lib.seccomp_load.restype=ctypes.c_int
    lib.seccomp_release.argtypes=[ctypes.c_void_p]
    ctx=lib.seccomp_init(0x7fff0000)
    if not ctx: raise RuntimeError('Cannot initialise offline filter.')
    try:
        for name in ('socket','connect','sendto','sendmsg','sendmmsg','socketcall','io_uring_setup','pidfd_getfd'):
            nr=lib.seccomp_syscall_resolve_name(name.encode())
            if nr<0:
                if name in ('socket','connect'):raise RuntimeError('Cannot resolve required socket syscall.')
                continue
            if lib.seccomp_rule_add(ctx,0x00050000|errno.EPERM,nr,0)!=0:
                raise RuntimeError('Cannot add offline filter: '+name)
        if lib.seccomp_load(ctx)!=0:raise RuntimeError('Cannot activate offline filter.')
    finally:
        lib.seccomp_release(ctx)
    # Local capability test only; never attempts a connection.
    for family in (socket.AF_INET,socket.AF_INET6):
        try:
            sock=socket.socket(family,socket.SOCK_STREAM)
        except OSError as exc:
            if exc.errno!=errno.EPERM:raise RuntimeError('Offline filter not verified') from exc
        else:
            sock.close();raise RuntimeError('Network socket unexpectedly allowed')

if __name__=='__main__':
    deny_network()
    print('Linux offline filter verified: IPv4/IPv6 sockets denied')
