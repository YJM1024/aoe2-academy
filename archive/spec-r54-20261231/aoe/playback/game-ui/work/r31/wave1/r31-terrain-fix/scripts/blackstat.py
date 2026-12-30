import sys, collections
from PIL import Image

im = Image.open(sys.argv[1]).convert('RGB')
W, H = im.size
px = im.load()
cnt = collections.Counter()
for y in range(0, H, 4):
    for x in range(0, W, 4):
        cnt[px[x, y]] += 1
print(W, H, cnt.most_common(6))
for y in range(0, H, 60):
    row = ''
    for x in range(0, W, 48):
        n = sum(1 for yy in range(y, min(H, y + 60), 6) for xx in range(x, min(W, x + 48), 6) if px[xx, yy] == (0, 0, 0))
        row += '#' if n > 20 else ('+' if n > 0 else '.')
    print(row)
bl = [(x, y) for y in range(0, min(700, H)) for x in range(0, min(500, W)) if px[x, y] == (0, 0, 0)]
if bl:
    xs = [p[0] for p in bl]; ys = [p[1] for p in bl]
    print('black-in-top-left', len(bl), min(xs), max(xs), min(ys), max(ys))
