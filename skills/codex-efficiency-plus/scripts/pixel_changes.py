"""Read-only comparison of selected pairs of trusted, static 8-bit RGB(A) PNGs."""
import argparse
import json
from pathlib import Path
import warnings


def load_png(path):
    from PIL import Image
    with Path(path).open('rb') as f:
        header = f.read(26)
        if (header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR'
                or header[24:26] not in (b'\x08\x02', b'\x08\x06')):
            raise ValueError('unsupported PNG')
        f.seek(0)
        with Image.open(f) as im:
            if im.format != 'PNG' or im.n_frames != 1 or im.mode not in ('RGB','RGBA'):
                raise ValueError('unsupported image')
            im.load()
            if any(k in im.info for k in ('transparency','exif','icc_profile','gamma','chromaticity','srgb')):
                raise ValueError('rendering metadata needs review')
            return im.copy()


def compare(a, b):
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return {'status':'review','reason':'Pillow unavailable'}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            left, right = load_png(a), load_png(b)
            if left.size != right.size or left.mode != right.mode:
                return {'status':'review','reason':'size or mode differs'}
            bands = ImageChops.difference(left, right).split()
            mask = bands[0]
            for band in bands[1:]:
                mask = ImageChops.lighter(mask, band)
            box = mask.getbbox()
            return {'status':'changed' if box else 'same_pixels',
                    'size':left.size,'box':box,
                    'changed_pixels':left.width*left.height-mask.histogram()[0]}
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning, MemoryError):
        return {'status':'review','reason':'unsupported or unreadable image'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pair', nargs=2, action='append', required=True)
    results = [compare(*pair) for pair in parser.parse_args().pair]
    print(json.dumps(results, separators=(',',':')))
    raise SystemExit(2 if any(r['status']=='review' for r in results) else 0)
