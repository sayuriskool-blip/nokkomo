import sys
from PIL import Image
o, *fs = sys.argv[1:]
im = [Image.open(f).convert('RGB').resize((540, 675)) for f in fs]
m = Image.new('RGB', (540 * len(im), 675)); [m.paste(i, (540 * k, 0)) for k, i in enumerate(im)]; m.save(o)
