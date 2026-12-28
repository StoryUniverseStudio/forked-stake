"""Builds the Forked stake node group: a cut branch with a fork at the top and a point at the bottom. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v




TAU = 6.283185307


def lathe(q, secs, cols):
    """A profile spun round Z. secs is a list of (rows, radius, height), where radius and height are functions of p, from 0 to 1 along that piece."""
    m, add, sub, mul, div = q.m, q.add, q.sub, q.mul, q.div; starts = [0.]
    for n, *_ in secs: starts.append(add(starts[-1], n))
    rows = starts[-1]; gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(add(rows, 1.), gr.inputs[2]); q.L(add(cols, 1.), gr.inputs[3])
    x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = m('ROUND', mul(add(x, .5), rows)); a = mul(div(m('ROUND', mul(add(y, .5), cols)), cols), TAU)
    k = add(*[q.gt(i, add(s, .5)) for s in starts[1:-1]]); p = q.cl(div(sub(i, q.pick(k, *starts[:-1])), q.pick(k, *[n for n, *_ in secs])))
    fl = q.N('GeometryNodeFlipFaces'); q.L(gr.outputs[0], fl.inputs[0])   # so that they face outwards
    return q.keep(fl.outputs[0], dict(r=q.pick(k, *[f(p) for _, f, _ in secs]), z=q.pick(k, *[f(p) for _, _, f in secs]), a=a, k=k, p=p))


def weld(q, geo, d=2e-6): n = q.N('GeometryNodeMergeByDistance'); q.L(geo, n.inputs[0]); n.inputs['Distance'].default_value = d; return n.outputs[0]


def join(q, *geo): j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def tube(q, count, pos, rad, sides, squash=None, corner=0.):
    """A solid bar along a path. pos and rad are functions of f, from 0 to 1 along it. Returns the mesh, the distance along and the turn around."""
    ln = q.N('GeometryNodeCurvePrimitiveLine'); rs = q.N('GeometryNodeResampleCurve'); q.L(ln.outputs[0], rs.inputs[0]); q.L(count, rs.inputs['Count']); f = q.N('GeometryNodeSplineParameter').outputs['Factor']
    geo = q.move(rs.outputs[0], q.xyz(*pos(f))); nm = q.N('GeometryNodeSetCurveNormal'); nm.inputs['Mode'].default_value = 'Minimum Twist'; q.L(geo, nm.inputs[0]); sp = q.N('GeometryNodeSplineParameter'); ax = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    geo, C = q.keep(nm.outputs[0], dict(f=sp.outputs['Factor'], s=sp.outputs['Length'], r=rad(sp.outputs['Factor']), ax=ax[0], ay=ax[1], az=ax[2]))
    ci = q.N('GeometryNodeCurvePrimitiveCircle'); ci.inputs['Radius'].default_value = 1.; q.L(sides, ci.inputs['Resolution']); prof = ci.outputs[0]
    if squash is not None: here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); b = q.mx(q.ab(here[0]), q.ab(here[1])); g = q.sw(corner, 1., q.mn(q.div(1., b), 1.24)); prof = q.move(prof, q.xyz(q.mul(here[0], g), q.mul(here[1], g, squash), 0.))
    pr, P = q.keep(prof, dict(v=q.N('GeometryNodeSplineParameter').outputs['Factor'])); cm = q.N('GeometryNodeCurveToMesh'); q.L(geo, cm.inputs['Curve']); q.L(pr, cm.inputs['Profile Curve']); cm.inputs['Fill Caps'].default_value = True; q.L(C['r'], cm.inputs['Scale']); return cm.outputs[0], C, P['v']


def turn_x(q, geo, angle, z):   # turns a piece about a line along X at this height
    x, y, h = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); h = q.sub(h, z); c, s = q.m('COSINE', angle), q.m('SINE', angle); return q.move(geo, q.xyz(x, q.sub(q.mul(y, c), q.mul(h, s)), q.add(z, q.mul(y, s), q.mul(h, c))))


def bail(q, lvl, A, top, z, wire, g, across, tail, plane):
    """A wire handle: an arch, then a hook at each end that turns in through a hole. plane is 'X' if the hole faces sideways, 'Y' if it faces forwards."""
    m, add, sub, mul, div = q.m, q.add, q.sub, q.mul, q.div; H = 1.5707963; arch = mul(add(A, top), 1.5707963 * .5 * 1.05); L = (arch, mul(g, H), across, mul(g, H), tail); half = add(*L)
    def pos(f):
        c = sub(mul(f, 2.), 1.); side = q.sw(q.lt(c, 0.), 1., -1.); d = mul(q.ab(c), half); at = 0.; t = []
        for l in L: t.append(q.cl(div(sub(d, at), q.mx(l, 1e-6)))); at = add(at, l)
        ph = mul(t[0], H); a1, a2 = mul(t[1], H), mul(t[2 + 1], H); inn = add(mul(g, sub(1., m('COSINE', a1))), mul(across, t[2]), mul(g, m('SINE', a2))); h = add(mul(top, m('COSINE', ph)), mul(g, sub(1., m('SINE', a1))), mul(g, sub(1., m('COSINE', a2))), mul(tail, t[4])); r = mul(A, m('SINE', ph))
        off = mul(add(g, mul(across, .5)), 1.); return (mul(side, sub(r, inn)), 0., add(z, h)) if plane == 'X' else (mul(side, r), sub(off, inn), add(z, h))
    ends = lambda f: q.ease(q.mn(f, sub(1., f)), -.006, .012)
    geo, C, v = tube(q, q.pick(lvl, 420., 72., 29.), pos, lambda f: mul(wire, .5, add(.45, mul(.55, ends(f)))), q.pick(lvl, 24., 8., 4.)); return geo, C, v


def shape_id(q, geo, C, v, wire): return q.store(geo, 'UVMap', q.xyz(C['s'], q.mul(v, wire, 3.14159), 0.), 'FLOAT2', 'CORNER')


def knob(q, lvl, at, size, high):   # a rivet head or foot of a loop
    s = q.N('GeometryNodeMeshUVSphere'); q.L(q.pick(lvl, 28., 10., 5.), s.inputs[0]); q.L(q.pick(lvl, 14., 6., 3.), s.inputs[1]); s.inputs[2].default_value = 1.; p = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); return q.move(s.outputs[0], q.xyz(q.add(at[0], q.mul(p[0], high)), q.add(at[1], q.mul(p[1], size)), q.add(at[2], q.mul(p[2], size))))


def flat_uv(q, geo): p = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); return q.store(geo, 'UVMap', q.xyz(p[1], q.add(p[2], p[0]), 0.), 'FLOAT2', 'CORNER')

def build():
    g, I, S = group('Forked stake')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .95, .1, 10, 'DISTANCE', 'From the point to the bottom of the fork'); S(p, 'Above ground', 'Float', .65, .02, 10, 'DISTANCE', 'From the origin to the bottom of the fork'); S(p, 'Thickness', 'Float', .036, .005, .5, 'DISTANCE'); S(p, 'Point', 'Float', .2, 0, 1, 'DISTANCE', 'Length of the sharpened end')
    p = I.new_panel('Fork'); S(p, 'Fork angle', 'Float', .95, .3, 1.7, 'ANGLE', 'Between the two prongs'); S(p, 'Prongs', 'Float', .13, .02, 3, 'DISTANCE', 'Length above the fork'); S(p, 'Lean', 'Float', .1, -1, 1, tip='Turns both prongs to one side')
    p = I.new_panel('Shape'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different stake for each number'); S(p, 'Crookedness', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Unevenness', 'Float', .5, 0, 1, 'FACTOR', 'Bumps and swellings'); S(p, 'Knots', 'Float', .5, 0, 1, 'FACTOR', 'Stubs where twigs were cut off'); S(p, 'Bark missing', 'Float', .15, 0, 1, 'FACTOR', 'Patches where bare wood shows'); S(p, 'Bark picture', 'Float', .9, .05, 10, 'DISTANCE', 'The width of your bark texture, so it wraps round without a seam')
    p = I.new_panel('Materials'); S(p, 'Bark', 'Material'); S(p, 'Wood', 'Material', tip='The sharpened point and bare patches'); S(p, 'End grain', 'Material', tip='The cut tips')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise, gauss = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise, q.gauss; cos, sin = lambda a: m('COSINE', a), lambda a: m('SINE', a)
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); R = mul(gi['Thickness'], .5); L, up, P = gi['Length'], gi['Above ground'], gi['Prongs']; bend = mul(R, 2.6); below = sub(L, up); out = []; angs = [mul(gi['Fork angle'], add(.5, mul(gi['Lean'], .5))), mul(gi['Fork angle'], sub(.5, mul(gi['Lean'], .5)))]; tans = [m('TANGENT', a) for a in angs]
    split = add(div(mul(R, 1.52), add(*tans)), mul(bend, .5)); zj = sub(up, split)   # where the middles part, a little below the visible fork
    for w, (ang, tan, sgn, rt) in enumerate(((angs[0], tans[0], 1., .82), (angs[1], tans[1], -1., .70))):
        start = mul(below, -1.) if w == 0 else sub(zj, mul(R, 1.6)); total = sub(add(zj, split, P), start)
        def pos(f, start=start, total=total, tan=tan, sgn=sgn):
            s = add(start, mul(f, total)); d = sub(s, zj); c = cl(div(d, bend)); lat = mul(tan, add(mul(c, c, bend, .5), mx(sub(d, bend), 0.))); sway = mul(gi['Crookedness'], R, 1.5); near = div(s, .5); fade = 1.
            return add(mul(lat, sgn), mul(sway, noise((near, 0., 0.), 1., 1., 3.))), mul(sway, noise((near, 0., 0.), 1., 1., 7.)), s
        def rad(f, w=w, rt=rt, start=start, total=total):
            s = add(start, mul(f, total)); d = div(sub(s, zj), mul(R, 2.2)); body = q.sw(ease(d, -.6, 1.3), sub(1.06, mul(.10, cl(div(sub(s, mul(below, -1.)), L)))), rt) if w == 0 else rt; return mul(R, body, add(1., mul(.10, gauss(d), 1. if w == 0 else 0.)))
        n = pick(lvl, mn(m('ROUND', div(total, .0016)), 1400.), mx(m('ROUND', div(total, .03)), 6.), 12. if w == 0 else 5.); geo, C, v = tube(q, n, pos, rad, pick(lvl, 112., 14., 6.)); here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); dx, dy, dz = sub(here[0], C['ax']), sub(here[1], C['ay']), sub(here[2], C['az']); rr = mx(C['r'], 1e-5); un = (div(dx, rr), div(dy, rr), div(dz, rr)); f = C['f']; s = add(start, mul(f, total)); an = mul(v, TAU)
        P3 = (add(un[0], w * 9.), un[1], div(s, gi['Thickness'])); lumps = mul(gi['Unevenness'], mid, add(mul(noise(P3, (.8, .8, .35), 2., 11.), .085), mul(noise(P3, (2.6, 2.6, .8), 2., 13.), .030))); bark = mul(hero, add(mul(noise(P3, (7., 7., 1.7), 4., 17.), .030), mul(noise(P3, (22., 22., 9.), 3., 19.), .012)))
        # stubs of cut twigs
        kn = 0.
        for i in range(3): h = q.rnd(60 + i + w * 5, -.02, .72); ha = q.rnd(70 + i + w * 5, 0., 6.28); da = m('ARCTAN2', sin(sub(an, ha)), cos(sub(an, ha))); kd = m('SQRT', add(mul(da, da, 1.3), mul(q.pw(q.ab(div(sub(s, mul(h, up)), R)), 2.), .55))); kn = add(kn, mul(ease(sub(.62, kd), 0., .30), .30)); 
        kn = mul(kn, gi['Knots'], mid, 1.); bare = mul(gi['Bark missing'], 1.); pat = add(.5, mul(noise(P3, (1.1, 1.1, .30), 3., 23.), .5)); lost = mul(ease(add(pat, mul(bare, .75)), .86, .885), q.gt(bare, .001), mid); fac = add(1., lumps, mul(bark, sub(1., lost)), mul(lost, -.055), kn); cutm = 0.
        if w == 0:   # the point, cut with an axe in long flat faces
            low = sub(s, mul(below, -1.)); tip = cl(div(low, mx(gi['Point'], .001))); taper = add(.05, mul(1.02, q.pw(tip, .8))); lim = 9.
            for i in range(6): a = add(mul(TAU / 6 * i, 1.), q.rnd(30 + i, -.4, .4)); fl = mul(add(taper, mul(ease(tip, .5, 1.), .35)), add(q.rnd(40 + i, .82, 1.02), mul(noise((div(low, .06), i * 3.7, 0.), 1., 1., 29. + i), .07))); c = cos(sub(an, a)); lim = mn(lim, q.sw(q.gt(c, .25), 9., div(fl, mx(c, .05))))
            cutm = mul(q.lt(lim, sub(fac, .02)), q.lt(tip, .999)); fac = mn(fac, lim)
        across = sub(mul(dx, cos(ang)), mul(dz, sin(ang), sgn)); slope = mul(ease(f, sub(1., div(mul(R, 2.), total)), 1.), .5, across); sx, sz = mul(slope, sin(ang), sgn), mul(slope, cos(ang)); geo, E = q.keep(geo, dict(cut=cutm, bare=lost, f=f, kn=kn, un0=un[0], un1=un[1], s=s, an=an, fac=fac, lost=lost)); geo = q.move(geo, q.xyz(add(C['ax'], mul(dx, fac), sx), add(C['ay'], mul(dy, fac)), add(C['az'], mul(dz, fac), sz)))
        cap = q.gt(q.on_face(E['f']), .99985); foot = q.lt(q.on_face(E['f']), 1e-5); wood = q.gt(add(q.on_face(E['cut']), q.on_face(E['lost']), foot), .5); geo, G = q.keep(geo, dict(cap=cap, wood=wood), 'FACE'); pic = div(gi['Bark picture'], mx(mul(TAU, R), 1e-4)); here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); wrap = q.gt(sub(q.on_face(v), v), .4); vv = add(v, 0.)
        u_ = q.sw(G['cap'], q.sw(G['wood'], mul(E['s'], pic), E['s']), add(mul(E['un0'], R), .225)); v_ = q.sw(G['cap'], q.sw(G['wood'], mul(vv, gi['Bark picture']), mul(vv, TAU, R)), add(mul(E['un1'], R), .225)); geo = q.store(geo, 'UVMap', q.xyz(u_, v_, 0.), 'FLOAT2', 'CORNER')
        dirt = mul(ease(mul(here[2], -1.), -.05, .0), .8)
        for name, val in dict(grime=cl(add(dirt, mul(E['cut'], .12))), wear=mul(E['kn'], .8), cavity=mul(hero, sub(1., E['lost']), ease(mul(noise((E['un0'], E['un1'], div(E['s'], gi['Thickness'])), (7., 7., 1.7), 4., 17.), -1.), .1, .7), .6)).items(): geo = q.store(geo, name, val)
        out.append(q.paint(q.paint(q.paint(geo, 'Bark'), 'Wood', q.gt(G['wood'], .5)), 'End grain', q.gt(G['cap'], .5)))
    q.finish(join(q, *out), q.gt(L, 0.), .9); menu.default_value = 'Hero'; return g
