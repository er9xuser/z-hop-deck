"""Opening pictures that come from uploads, archives or model files."""
import io

from PIL import Image

# Only the formats the library uses. Pillow looks at the content, not the file name, so without this list a ".jpg" could
# reach any of its many rarely used (and less hardened) decoders.
FORMATS = ("PNG", "JPEG", "WEBP", "GIF")
MAX_ARCHIVED_IMAGE = 64 * 1024 * 1024  # largest picture unpacked into memory from a zip / 3mf


def open_image(src):
    """Open and decode a picture (path or file object). Raises an exception when it isn't a supported one."""
    im = Image.open(src, formats=FORMATS)
    im.load()
    return im


def open_zipped(z, name):
    """The same for a picture inside an open ZipFile (name or ZipInfo)."""
    info = z.getinfo(name) if isinstance(name, str) else name
    if info.file_size > MAX_ARCHIVED_IMAGE:
        raise ValueError("picture in the archive is too large")
    return open_image(io.BytesIO(z.read(info)))
