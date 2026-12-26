from PIL import Image, ImageDraw, ImageFont
F = 'C:/Users/PC/OneDrive/Nokkomo/videos/noki-shorts/_shared/fonts/'
import glob
names = [('1-movie-fur', '1  Movie Fur'), ('2-shiny-toy', '2  Shiny Toy'), ('3-clay', '3  Clay'), ('4-comic', '4  Comic 3D'), ('5-real-penguin', '5  Real Penguin')]
w, h, g, t = 720, 900, 24, 110
font = ImageFont.truetype('C:/Windows/Fonts/ARLRDBD.TTF', 54)
rows = [names[:3], names[3:]]
S = Image.new('RGB', (3 * w + 4 * g, 2 * (h + t) + 3 * g), (24, 40, 72)); d = ImageDraw.Draw(S)
for r, row in enumerate(rows):
    x0 = (S.width - len(row) * w - (len(row) - 1) * g) // 2
    for c, (f, n) in enumerate(row):
        x, y = x0 + c * (w + g), g + r * (h + t + g)
        S.paste(Image.open(f + '.png').convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + w / 2, y + h + t / 2), n, font=font, fill='white', anchor='mm')
S.save('all-five-looks.png'); print(S.size)
