"""Final colour grade: a gentle contrast curve and richer colour on the soft-material looks."""
import sys, numpy as np
from PIL import Image
src, dst, con, sat, gain = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6])
a = np.asarray(Image.open(src).convert('RGB')).astype(float) / 255
a = np.clip(a * gain, 0, 1); c = a * a * (3 - 2 * a); a = a + (c - a) * con
g = a @ np.array([.2126, .7152, .0722]); a = g[..., None] + (a - g[..., None]) * sat
Image.fromarray((a.clip(0, 1) * 255).astype('uint8')).save(dst)
