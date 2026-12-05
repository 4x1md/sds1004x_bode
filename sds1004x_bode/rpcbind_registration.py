"""Register a listening IPv4 TCP socket with the system rpcbind via libtirpc."""

import ctypes
from contextlib import contextmanager
from ctypes.util import find_library
import socket
import warnings


class _SockaddrIn(ctypes.Structure):
    _fields_ = [
        ("family", ctypes.c_ushort),
        ("port", ctypes.c_ushort),
        ("address", ctypes.c_ubyte * 4),
        ("padding", ctypes.c_ubyte * 8),
    ]

    def __init__(self, host: str, port: int):
        super().__init__(socket.AF_INET, socket.htons(port))
        self.address[:] = socket.inet_aton(host)


class _Netbuf(ctypes.Structure):
    _fields_ = [
        ("maxlen", ctypes.c_uint),
        ("len", ctypes.c_uint),
        ("buf", ctypes.c_void_p),
    ]


def _load_tirpc():
    name = find_library("tirpc")
    if not name:
        raise RuntimeError("--system-rpcbind requires libtirpc")
    lib = ctypes.CDLL(name)
    netconfig = ctypes.c_void_p
    rpc_number = ctypes.c_uint
    lib.getnetconfigent.argtypes = [ctypes.c_char_p]
    lib.getnetconfigent.restype = netconfig
    lib.freenetconfigent.argtypes = [netconfig]
    lib.freenetconfigent.restype = None
    lib.pmap_getport.argtypes = [
        ctypes.POINTER(_SockaddrIn),
        ctypes.c_ulong,
        ctypes.c_ulong,
        ctypes.c_uint,
    ]
    lib.pmap_getport.restype = ctypes.c_ushort
    lib.rpcb_set.argtypes = [rpc_number, rpc_number, netconfig, ctypes.POINTER(_Netbuf)]
    lib.rpcb_set.restype = ctypes.c_int
    lib.rpcb_unset.argtypes = [rpc_number, rpc_number, netconfig]
    lib.rpcb_unset.restype = ctypes.c_int
    return lib


@contextmanager
def tcp_registration(program: int, version: int, listener: socket.socket):
    """Publish the TCP endpoint for the lifetime of the VXI-11 loop."""
    lib = _load_tirpc()
    netconfig = lib.getnetconfigent(b"tcp")
    if not netconfig:
        raise RuntimeError("libtirpc has no IPv4 TCP entry in /etc/netconfig")
    try:
        local = _SockaddrIn("127.0.0.1", 0)
        existing = lib.pmap_getport(
            ctypes.byref(local), program, version, socket.IPPROTO_TCP
        )
        if existing:
            raise RuntimeError(
                f"rpcbind already lists RPC program {program} on TCP port {existing}"
            )
        host, port = listener.getsockname()
        addr = _SockaddrIn(host, port)
        size = ctypes.sizeof(addr)
        endpoint = _Netbuf(size, size, ctypes.addressof(addr))
        if not lib.rpcb_set(program, version, netconfig, ctypes.byref(endpoint)):
            raise RuntimeError(
                f"Could not register TCP port {port} with the local rpcbind. "
                "Check that rpcbind is running and accepts local registrations."
            )
        try:
            yield
        finally:
            if not lib.rpcb_unset(program, version, netconfig):
                warnings.warn(
                    f"Could not unregister RPC program {program} from rpcbind",
                    RuntimeWarning,
                )
    finally:
        lib.freenetconfigent(netconfig)
