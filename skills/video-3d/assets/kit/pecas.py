"""Peças: formas que combinam bem com vinil e plástico, mais logo, texto, cartão e painel de LED.

Todas devolvem o objeto, aceitam pos= e pai=, e usam -Y como frente.
"""
import math

import bpy
from mathutils import Vector

from .estudio import cor, ligar, material


def _obj(nome, malha, mat, pos, pai, liso=True):
    if liso:
        malha.polygons.foreach_set("use_smooth", [True] * len(malha.polygons))
    malha.update()
    if mat:
        malha.materials.append(mat)
    o = ligar(bpy.data.objects.new(nome, malha), pai)
    o.location = pos
    return o


def grupo(nome, pos=(0, 0, 0), graus=(0, 0, 0), pai=None):
    """Ponto de giro. Todo membro que se mexe fica dentro de um, com o pivô na articulação."""
    o = ligar(bpy.data.objects.new(nome, None), pai)
    o.location = pos
    o.rotation_euler = [math.radians(a) for a in graus]
    return o


def caixa(nome, tam, raio, mat, pos=(0, 0, 0), pai=None, n=20, estufa=0.0):
    """Caixa arredondada de malha densa. estufa deixa as faces levemente cheias: é o que tira a cara de cubo.
    Com raio igual à metade do menor lado vira cápsula, ótima para braço e perna."""
    h = [s / 2 for s in tam]
    miolo = [max(a - raio, 0.0) for a in h]
    verts, faces, idx = [], [], {}

    def vid(p):
        k = tuple(round(c, 5) for c in p)
        if k not in idx:
            q = Vector([max(-i, min(i, c)) for c, i in zip(p, miolo)])
            d = (Vector(p) - q).normalized()
            v = q + d * raio
            if estufa:
                u = [min(1.0, abs(v[i]) / h[i]) for i in range(3)]
                for a in range(3):
                    b, c = (a + 1) % 3, (a + 2) % 3
                    v[a] += math.copysign(estufa * (1 - u[b] ** 2) * (1 - u[c] ** 2) * abs(d[a]), v[a])
            idx[k] = len(verts)
            verts.append(v)
        return idx[k]

    eixo = [[h[k] * math.sin((-1 + 2 * i / n) * math.pi / 2) for i in range(n + 1)] for k in range(3)]  # mais denso nas quinas
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            for i in range(n):
                for j in range(n):
                    quad = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0, 0, 0]
                        p[a], p[b], p[c] = s * h[a], eixo[b][i + di], eixo[c][j + dj]
                        quad.append(vid(p))
                    faces.append(quad if s > 0 else quad[::-1])
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    return _obj(nome, me, mat, pos, pai)


def frente(tam, estufa):
    """Função y(x, z) da face da frente de uma caixa(estufa): serve para colar moldura, vidro ou adesivo nela."""
    return lambda x, z: -(tam[1] / 2 + estufa * (1 - min(1, abs(x) / (tam[0] / 2)) ** 2) * (1 - min(1, abs(z) / (tam[2] / 2)) ** 2))


def esfera(nome, raios, mat, pos=(0, 0, 0), pai=None, seg=64):
    """Esfera ou ovo: raios = (rx, ry, rz)."""
    rx, ry, rz = (raios,) * 3 if isinstance(raios, (int, float)) else raios
    v = [(rx * math.sin(t) * math.cos(a), ry * math.sin(t) * math.sin(a), rz * math.cos(t))
         for t in [math.pi * i / (seg // 2) for i in range(1, seg // 2)] for a in [2 * math.pi * j / seg for j in range(seg)]]
    aneis = seg // 2 - 1
    f = [[i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg] for i in range(aneis - 1) for j in range(seg)]
    topo, base = len(v), len(v) + 1
    v += [(0, 0, rz), (0, 0, -rz)]
    f += [[topo, j, (j + 1) % seg] for j in range(seg)] + [[base, (aneis - 1) * seg + (j + 1) % seg, (aneis - 1) * seg + j] for j in range(seg)]
    me = bpy.data.meshes.new(nome)
    me.from_pydata(v, [], f)
    return _obj(nome, me, mat, pos, pai)


def arredondar(perfil, raio, passos=6):
    """Arredonda as quinas internas de um perfil [(x, y), ...] aberto, mantendo as pontas."""
    out = [perfil[0]]
    for a, b, c in zip(perfil, perfil[1:], perfil[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        r = min(raio, (a - b).length * 0.49, (c - b).length * 0.49)
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q) for t in [i / passos for i in range(passos + 1)]]
    return out + [perfil[-1]]


def torno(nome, perfil, mat, pos=(0, 0, 0), pai=None, seg=96):
    """Gira um perfil [(raio, altura), ...] em volta de Z: garrafa, copo, pote, botão, rosquinha de base."""
    v, f, m = [], [], len(perfil)
    for j in range(seg):
        a = 2 * math.pi * j / seg
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in perfil]
    for j in range(seg):
        k = (j + 1) % seg
        f += [[j * m + i, k * m + i, k * m + i + 1, j * m + i + 1] for i in range(m - 1)]
    me = bpy.data.meshes.new(nome)
    me.from_pydata(v, [], f)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return _obj(nome, me, mat, pos, pai)


def retangulo(w, h, r, seg=10):
    """Contorno de retângulo arredondado no plano XZ."""
    pts = []
    for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx * (w / 2 - r) + r * math.cos(a), cz * (h / 2 - r) + r * math.sin(a)))
    return pts


def placa(nome, contorno, y0, y1, mat, pos=(0, 0, 0), pai=None):
    """Extruda um contorno [(x, z), ...] entre y0 e y1."""
    n = len(contorno)
    me = bpy.data.meshes.new(nome)
    me.from_pydata([(x, y0, z) for x, z in contorno] + [(x, y1, z) for x, z in contorno], [],
                   [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)])
    return _obj(nome, me, mat, pos, pai, liso=False)


def tubo(nome, pontos, raio, mat, pos=(0, 0, 0), pai=None, fechado=False):
    """Tubo que passa pelos pontos (x, y, z): moldura, fio, alça, sorriso, sobrancelha."""
    c = bpy.data.curves.new(nome, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", raio, 6, True
    s = c.splines.new("POLY")
    s.points.add(len(pontos) - 1)
    for p, co in zip(s.points, pontos):
        p.co = (*co, 1)
    s.use_cyclic_u = fechado
    c.materials.append(mat)
    o = ligar(bpy.data.objects.new(nome, c), pai)
    o.location = pos
    return o


def visor(nome, w, h, frente_y, mat, pos=(0, 0, 0), pai=None, folga=0.018, barriga=0.012, n=24):
    """Vidro levemente abaulado na frente de uma tela embutida. frente_y vem de frente(). Use com vidro_fino()."""
    v = []
    for j in range(n + 1):
        for i in range(n + 1):
            x, z = (i / n - 0.5) * w, (j / n - 0.5) * h
            v.append((x, frente_y(x, z) + folga - barriga * (1 - (2 * x / w) ** 2) * (1 - (2 * z / h) ** 2), z))
    me = bpy.data.meshes.new(nome)
    me.from_pydata(v, [], [(a, a + 1, a + n + 2, a + n + 1) for j in range(n) for a in range(j * (n + 1), j * (n + 1) + n)])
    o = _obj(nome, me, mat, pos, pai)
    o.visible_shadow = False
    return o


def furar(obj, molde):
    """Recorta molde de obj e grava na malha. Deixar como modificador recalcula a cada quadro e treme."""
    m = obj.modifiers.new("furo", "BOOLEAN")
    m.operation, m.object, m.solver = "DIFFERENCE", molde, "EXACT"
    nova = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.modifiers.clear()
    obj.data = nova
    bpy.data.objects.remove(molde)


def esticavel(obj, quanto, raio):
    """Cria uma shape key que alonga só o miolo para baixo (braço, perna). Devolve a key: anime key.value de 0 a 1."""
    zs = [v.co.z for v in obj.data.vertices]
    meio = (max(zs) - min(zs)) / 2 - raio
    obj.shape_key_add(name="base")
    k = obj.shape_key_add(name="estica")
    k.slider_max = 2
    for v, d in zip(obj.data.vertices, k.data):
        d.co.z = v.co.z - quanto * max(0.0, min(1.0, (meio - v.co.z) / (2 * meio)))
    return k


# ------------------------------------------------------------------ logo, texto e cartão
def _em_pe(nome, objs, largura, espessura, bisel, mat, pos, pai, encolhe=0.0):
    """Curvas planas viram peças sólidas em pé, olhando para -Y, centradas e com a largura pedida."""
    raiz = grupo(nome, pos, pai=pai)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    x0, x1, y0, y1 = min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts)
    k, pecas = largura / (x1 - x0), []
    for i, o in enumerate(objs):
        c = o.data
        c.extrude, c.bevel_depth, c.bevel_resolution = max(espessura / 2 - bisel, 0) / k, bisel / k, 5
        c.offset = -(bisel + encolhe) / k  # o bisel cresce para dentro: a silhueta continua a do arquivo
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for v in me.vertices:
            p = o.matrix_world @ v.co
            v.co = ((p.x - (x0 + x1) / 2) * k, -p.z * k, (p.y - (y0 + y1) / 2) * k)
        rgb = tuple(c.materials[0].diffuse_color[:3]) if c.materials and c.materials[0] else (1, 1, 1)
        me.materials.clear()
        if mat is None:
            m = material(f"{nome}_{i}", "#FFFFFF", "plastico")
            next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*rgb, 1)
        else:
            m = mat(i) if callable(mat) else mat
        p = _obj(f"{nome}_{i}", me, m, (0, 0, 0), raiz)
        me.set_sharp_from_angle(angle=math.radians(35))
        pecas.append(p)
        bpy.data.objects.remove(o)
    raiz["altura"] = (y1 - y0) * k
    return raiz, pecas


def svg(nome, arquivo, largura, espessura=0.25, bisel=0.03, mat=None, pos=(0, 0, 0), pai=None, encolhe=0.0):
    """Logo em relevo a partir do SVG oficial, com as curvas exatas. mat=None mantém as cores do arquivo;
    mat pode ser um material ou uma função (índice da forma) -> material. encolhe afina a forma para dentro, para o miolo aceso de um logo de vidro. Devolve (grupo, peças); grupo["altura"] tem a altura."""
    antes = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=arquivo)
    objs = [o for o in bpy.data.objects if o not in antes and o.type == "CURVE"]
    assert objs, f"nenhuma forma em {arquivo}: converta textos e traços em contornos antes de exportar o SVG"
    return _em_pe(nome, objs, largura, espessura, bisel, mat, pos, pai, encolhe)


def texto(nome, frase, fonte, largura, mat, espessura=0.12, bisel=0.012, pos=(0, 0, 0), pai=None):
    """Texto em relevo. fonte = caminho de um .ttf ou .otf."""
    c = bpy.data.curves.new(nome, "FONT")
    c.body, c.font, c.align_x = frase, bpy.data.fonts.load(fonte), "CENTER"
    o = ligar(bpy.data.objects.new(nome, c))
    return _em_pe(nome, [o], largura, espessura, bisel, mat, pos, pai)


def cartao(nome, png, largura, pos=(0, 0, 0), pai=None, raio=0.06, espessura=0.03, aceso=0.35):
    """Cartão com uma imagem na frente (tela, comentário, texto feito em HTML). Fica dentro da cena: recebe luz, foco e borrão.
    aceso de 0 a 1 mantém o texto legível na sombra."""
    img = bpy.data.images.load(png)
    w, h = largura, largura * img.size[1] / img.size[0]
    c = retangulo(w, h, raio)
    raiz = grupo(nome, pos, pai=pai)
    placa(f"{nome}_corpo", c, 0.001, espessura, material(f"{nome}_borda", "#F4F4F6", "plastico"), pai=raiz)
    me = bpy.data.meshes.new(f"{nome}_frente")
    me.from_pydata([(x, 0, z) for x, z in c], [], [list(range(len(c)))])
    uv = me.uv_layers.new()
    for l in me.loops:
        x, z = c[l.vertex_index]
        uv.data[l.index].uv = (x / w + 0.5, z / h + 0.5)
    m = material(f"{nome}_imagem", "#FFFFFF", "plastico", aspereza=0.45, verniz=0.0)
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    for e in ("Base Color", "Emission Color"):
        nt.links.new(t.outputs["Color"], p.inputs[e])
    p.inputs["Emission Strength"].default_value = aceso
    _obj(f"{nome}_frente", me, m, (0, 0, 0), raiz, liso=False)
    raiz["altura"] = h
    return raiz


# ------------------------------------------------------------------ painel de LED
class PainelLed:
    """Grade de LEDs acesos um a um: rosto, placar, relógio. mostrar() recebe {(coluna, linha): (tipo, força)}."""

    def __init__(self, nome, colunas, linhas, passo, mat, tipos, pos=(0, 0, 0), pai=None, sem=(), apagado="#0D0B1A"):
        self.tipos = {k: (cor(h), f) for k, (h, f) in tipos.items()}
        self.apagado, self.leds = cor(apagado), {}
        for y in range(linhas):
            for x in range(colunas):
                if (x, y) not in sem:
                    p = (pos[0] + (x + 0.5 - colunas / 2) * passo, pos[1], pos[2] + (linhas / 2 - y - 0.5) * passo)
                    self.leds[x, y] = caixa(f"{nome}_{x}_{y}", (passo * 0.86, 0.03, passo * 0.86), 0.014, mat, p, pai, n=6)
        self.mostrar(None, {})

    def mostrar(self, g, aceso, antes=None):
        """antes = desenho do quadro anterior: o LED que acabou de apagar guarda um resto de brilho por um quadro."""
        for p, o in self.leds.items():
            tipo, k = aceso.get(p, (None, 0.0))
            if not tipo and antes and p in antes:
                tipo, k = antes[p][0], 0.015
            c, e = self.tipos[tipo] if tipo else (self.apagado, 0.0)
            v = [a + (b - a) * min(1, k) for a, b in zip(self.apagado[:3], c[:3])] + [e * k]
            if g:
                g(o, "color", v)
            else:
                o.color = v
