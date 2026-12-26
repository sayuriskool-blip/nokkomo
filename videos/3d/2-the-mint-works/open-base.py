"""Copies the shared strawberry bottle body without the faces of its underside (r < 0.19, z < 0.01), so the camera can
dive through the real bottle into the hall below the table. Nothing else changes: same vertices, UVs, normals, artwork."""
K = 'C:/Users/PC/Nokkomo-3D/shared/'
for src, dst in ((K + 'lo/bottle-body-strawberry.obj', 'body-open-lo.obj'), (K + 'bottle-body-strawberry.obj', 'body-open.obj')):
    V, out, cut = [], [], 0
    for l in open(src):
        if l.startswith('v '): V.append(tuple(map(float, l.split()[1:4])))
        if l.startswith('f '):
            p = [V[int(c.split('/')[0]) - 1] for c in l.split()[1:]]
            if all((x * x + y * y) ** .5 < .19 and z < .012 for x, y, z in p): cut += 1; continue
        out.append(l)
    open(dst, 'w').writelines(out); print(dst, 'faces dropped', cut)
