"""Error texts for the browser.

The text of an exception never goes into a response: it can hold paths, addresses or library internals. The browser gets
one of the fixed sentences below, the details go to the container log.
"""
import errno
import logging
import os

log = logging.getLogger("zhopdeck.errors")

# errors of the file system, by error number
_FILE = {
    errno.EACCES: "no write permission", errno.EPERM: "no write permission", errno.EROFS: "the folder is read-only",
    errno.ENOSPC: "the disk is full", errno.EDQUOT: "the disk quota is used up", errno.ENOENT: "file or folder not found",
    errno.EEXIST: "it already exists", errno.ENAMETOOLONG: "the name is too long", errno.ENOTDIR: "not a folder",
    errno.EIO: "the disk reported a read/write error",
}

# (part of the exception text, sentence for the browser) - the first match wins
_KNOWN = (
    # folders and archives
    ("unknown library folder", "unknown library folder"),
    ("invalid path", "invalid path"),
    ("path outside library", "path outside library"),
    ("holds too many files", "the zip holds too many files"),
    ("limit MAX_EXTRACT_MB", "unpacked, the zip would be larger than MAX_EXTRACT_MB allows"),
    ("not enough free disk space", "not enough free disk space to unpack the zip"),
    ("password required", "the zip is protected with a password"),
    ("not a zip file", "the file is damaged"),
    ("Bad CRC-32", "the file is damaged"),
    ("picture in the archive", "the picture in the archive is too large"),
    # OpenSCAD / STEP
    ("OpenSCAD is not installed", "OpenSCAD is not installed in this container"),
    ("STEP support", "STEP support (cascadio) is not installed in this container"),
    ("raise SCAD_TIMEOUT", "rendering took too long (raise SCAD_TIMEOUT)"),
    ("raise STEP_TIMEOUT", "STEP conversion took too long (raise STEP_TIMEOUT)"),
    ("no 3D output", "no 3D output – probably a library file that only defines modules"),
    ("out of memory", "STEP conversion was killed – probably out of memory (model too large for the container)"),
    # models
    ("no 3D model in 3MF", "no 3D model in 3MF"),
    ("broken 3MF XML", "the 3MF file is damaged"),
    ("cannot read 3MF", "the 3MF file is damaged"),
    ("3MF contains no mesh", "3MF contains no mesh"),
    ("empty mesh", "the model is empty"),
    ("empty OBJ", "the model is empty"),
    ("no vertices", "the model is empty"),
    ("no parts", "no parts to show"),
    ("file too small", "the file is too small to be a model"),
    ("unsupported mesh type", "unsupported model type"),
    # printers and Spoolman
    ("access denied", "access denied – check the API key"),
    ("timeout", "no answer (timeout)"),
    ("timed out", "no answer (timeout)"),
    ("cannot reach", "cannot reach the address"),
    ("instead of printer data", "got a web page instead of printer data – use the printer's IP address as address and put "
                                "the domain into 'Web address'"),
    ("instead of Spoolman data", "got a web page instead of Spoolman data – probably a login page; use Spoolman's IP address, "
                                 "e.g. http://192.168.1.30:7912"),
    ("address is not set", "Spoolman address is not set"),
    ("address is not valid", "the address is not valid"),
    ("no address", "no address configured"),
    ("no connection", "no connection configured"),
    ("HTTP", "the other side answered with an error"),
)


def known_reason(e, fallback):
    """Fixed sentence for an exception, without logging."""
    if isinstance(e, OSError):
        return _FILE.get(e.errno, "file system error" if e.errno else fallback)
    text = str(e)
    for part, sentence in _KNOWN:
        if part in text:
            return sentence
    return fallback


def reason(e, fallback="unexpected error - see the container log"):
    """Fixed sentence for the browser; what really happened goes to the log."""
    log.warning("%s: %s", type(e).__name__, e)
    return known_reason(e, fallback)


def no_permission():
    return (f"no write permission for the library folder - the container runs as uid {os.getuid()}, "
            "check PUID/PGID and the folder owner on the host")
