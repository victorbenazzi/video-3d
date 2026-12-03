"""Estúdio: cor, materiais, luz, fundo, câmera e render.

Convenção que faz as luzes e a câmera padrão funcionarem sem ajuste:
protagonista com cerca de 2 unidades de altura, apoiado em z=0, centrado em x=0 e olhando para -Y.
"""
import argparse
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector

PAD = 2  # quadros gravados antes e depois do vídeo, para o borrão de movimento das pontas


# ------------------------------------------------------------------ base
def cor(hexa):
    """#RRGGBB para linear RGBA, que é o que o Blender espera."""
    v = [int(hexa.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v) + (1.0,)


def limpar():
    """Primeira linha de todo montar(): começa de uma cena vazia."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def ligar(obj, pai=None):
    bpy.context.scene.collection.objects.link(obj)
    if pai:
        obj.parent = pai
    return obj


def entrada(mat, nome):
    """Entrada animável do material, ex.: entrada(m, "Emission Strength") ou, no degrade, entrada(m, "Strength")."""
    return next(n for n in mat.node_tree.nodes if n.type in ("BSDF_PRINCIPLED", "EMISSION")).inputs[nome]


# ------------------------------------------------------------------ materiais
MATERIAIS = dict(
    vinil=dict(aspereza=0.36, verniz=0.3, verniz_aspereza=0.18, sss=0.12, granulado=0.1),
    borracha=dict(aspereza=0.48, verniz=0.15, verniz_aspereza=0.3, granulado=0.15),
    plastico=dict(aspereza=0.28, verniz=0.5, verniz_aspereza=0.08),
    ceramica=dict(aspereza=0.14, verniz=0.6, verniz_aspereza=0.04, sss=0.06),
    metal=dict(aspereza=0.22, metalico=1.0),
    fosco=dict(aspereza=0.72),
)


def _novo(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree, m.node_tree.nodes.new("ShaderNodeOutputMaterial")


def material(nome, hexa, tipo="vinil", emissao=None, forca=0.0, **ajustes):
    """Material sólido. tipo vem de MATERIAIS; ajustes troca qualquer número dele."""
    a = {**MATERIAIS[tipo], **ajustes}
    m, nt, saida = _novo(nome)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in (("Base Color", cor(hexa)), ("Roughness", a.get("aspereza", 0.4)), ("Metallic", a.get("metalico", 0.0)),
                 ("Coat Weight", a.get("verniz", 0.0)), ("Coat Roughness", a.get("verniz_aspereza", 0.1)),
                 ("Subsurface Weight", a.get("sss", 0.0)), ("Subsurface Radius", (1.0, 0.6, 0.8)), ("Subsurface Scale", 0.04)):
        p.inputs[k].default_value = v
    if emissao:
        p.inputs["Emission Color"].default_value = cor(emissao)
        p.inputs["Emission Strength"].default_value = forca
    if a.get("granulado"):  # microtextura: sem ela o plástico parece liso demais, de computador
        co, nz, bp = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 140.0, 3.0
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = a["granulado"], 0.004
        nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(p.outputs[0], saida.inputs["Surface"])
    return m


def vidro_fino(nome="vidro_fino", ior=1.33, aspereza=0.04):
    """Película na frente de telas: barata e sem ruído, transparente de frente e refletindo de lado."""
    m, nt, saida = _novo(nome)
    tr, gl, fr, mx = (nt.nodes.new(n) for n in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel", "ShaderNodeMixShader"))
    gl.inputs["Roughness"].default_value, fr.inputs["IOR"].default_value = aspereza, ior
    for a, b in ((fr.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], saida.inputs["Surface"])):
        nt.links.new(a, b)
    return m


def vidro(nome, hexa="#FFFFFF", aspereza=0.02, ior=1.45):
    """Vidro grosso que distorce o que está atrás. Precisa de fundo escuro ou de algo para refletir."""
    m, nt, saida = _novo(nome)
    p, tr, lp, mx = (nt.nodes.new(n) for n in ("ShaderNodeBsdfPrincipled", "ShaderNodeBsdfTransparent", "ShaderNodeLightPath", "ShaderNodeMixShader"))
    for k, v in (("Base Color", cor(hexa)), ("Roughness", aspereza), ("IOR", ior), ("Transmission Weight", 1.0)):
        p.inputs[k].default_value = v
    tr.inputs["Color"].default_value = cor(hexa)
    # para a sombra o vidro vira transparente: sem isso, com cáusticas desligadas, ele faz sombra preta
    for a, b in ((lp.outputs["Is Shadow Ray"], mx.inputs[0]), (p.outputs[0], mx.inputs[1]), (tr.outputs[0], mx.inputs[2]), (mx.outputs[0], saida.inputs["Surface"])):
        nt.links.new(a, b)
    m["vidro"] = True
    return m


def degrade(nome, cores, forca=1.3, eixo="X"):
    """Miolo aceso com o degradê da marca (acima de força 1,6 a cor lava para branco), ao longo de X (largura) ou Z (altura) da peça. cores = lista de hexadecimais."""
    m, nt, saida = _novo(nome)
    co, sp, rp, em = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeEmission"))
    el = rp.color_ramp.elements
    for i, h in enumerate(cores):
        p = i / max(1, len(cores) - 1)
        e = el[i] if i < 2 and len(cores) > 1 else (el[0] if len(cores) == 1 else el.new(p))
        e.position, e.color = p, cor(h)
    em.inputs["Strength"].default_value = forca
    for a, b in ((co.outputs["Generated"], sp.inputs[0]), (sp.outputs[eixo], rp.inputs[0]), (rp.outputs[0], em.inputs["Color"]), (em.outputs[0], saida.inputs["Surface"])):
        nt.links.new(a, b)
    return m


def luminoso(nome="led"):
    """Um material para muitos pontos de luz: cor e força vêm de obj.color (RGB linear + força no alfa)."""
    m = material(nome, "#000000", "fosco", aspereza=0.45)
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    for a, b in (("Color", "Base Color"), ("Color", "Emission Color"), ("Alpha", "Emission Strength")):
        nt.links.new(oi.outputs[a], p.inputs[b])
    return m


# ------------------------------------------------------------------ fundo e luz
def fundo(hexa, aspereza=0.65):
    """Fundo infinito: chão e parede ligados por uma curva, sem linha de horizonte."""
    r, y0 = 2.6, 2.6
    perfil = [(-9, 0)] + [(y0 + r * math.sin(a), r - r * math.cos(a)) for a in [math.pi / 2 * i / 40 for i in range(41)]] + [(y0 + r, 14)]
    me = bpy.data.meshes.new("fundo")
    me.from_pydata([(x, y, z) for y, z in perfil for x in (-14, 14)], [],
                   [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(perfil) - 1)])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    m = material("fundo", hexa, "fosco", aspereza=aspereza)
    if sum(cor(hexa)[:3]) < 0.15:  # fundo quase preto: sem isto o reflexo dos contornos deixa o chão cinza
        entrada(m, "Specular IOR Level").default_value = 0.03
    me.materials.append(m)
    return ligar(bpy.data.objects.new("fundo", me))


def luz_area(nome, pos, alvo, tam, energia, rgb=(1, 1, 1)):
    l = bpy.data.lights.new(nome, "AREA")
    l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", tam[0], tam[1], energia, rgb
    o = ligar(bpy.data.objects.new(nome, l))
    o.location = pos
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


def luz_ponto(nome, pos, energia, rgb=(1, 1, 1), tam=0.16, pai=None):
    l = bpy.data.lights.new(nome, "POINT")
    l.energy, l.color, l.shadow_soft_size = energia, rgb[:3], tam
    o = ligar(bpy.data.objects.new(nome, l), pai)
    o.location = pos
    o.visible_camera = False
    return o


# principal grande de um lado, preenchimento fraco do outro, contornos por trás para soltar do fundo
CLIMAS = dict(
    claro=dict(principal=(350, (1.0, 0.965, 0.92)), preenchimento=(38, (0.86, 0.9, 1.0)), contorno_e=(130, (0.9, 0.88, 1.0)),
               contorno_d=(170, (1.0, 0.97, 0.93)), fundo_luz=(300, (1.0, 0.97, 0.92)), ceu=("#DDE0F5", 0.26)),
    escuro=dict(principal=(120, (1.0, 0.96, 0.92)), preenchimento=(14, (0.8, 0.86, 1.0)), contorno_e=(210, (0.86, 0.88, 1.0)),
                contorno_d=(260, (1.0, 0.95, 0.9)), fundo_luz=(0, (1, 1, 1)), ceu=("#8890B8", 0.05)),
)


class Luzes:
    """Conjunto de luzes do estúdio. nivel() escurece e tinge tudo junto, para animar o ambiente."""

    def __init__(self, clima="claro", forca=1.0):
        c = CLIMAS[clima] if isinstance(clima, str) else clima
        onde = dict(principal=((-3.4, -3.6, 4.4), (0, 0, 0.9), (1.9, 1.9)), preenchimento=((4.2, -3.2, 1.8), (0, 0, 0.8), (3.0, 3.0)),
                    contorno_e=((-2.6, 2.4, 3.0), (0, 0, 1.0), (0.9, 2.6)), contorno_d=((2.8, 2.2, 2.6), (0, 0, 1.0), (0.9, 2.6)),
                    fundo_luz=((0, 0.9, 6.5), (0, 5.2, 4.0), (9, 2)))
        self.obj = {n: luz_area(n, *onde[n], c[n][0] * forca, c[n][1]) for n in onde if c[n][0]}
        self.base = {n: (o.data.energy, tuple(o.data.color)) for n, o in self.obj.items()}
        w = bpy.data.worlds.new("mundo")
        bpy.context.scene.world = w
        w.use_nodes = True
        nt = w.node_tree
        no = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
        if no is None:
            no = nt.nodes.new("ShaderNodeBackground")
            nt.links.new(no.outputs[0], nt.nodes.new("ShaderNodeOutputWorld").inputs[0])
        self.ceu_cor, self.ceu_forca = no.inputs[0], no.inputs[1]
        self.ceu0 = (cor(c["ceu"][0]), c["ceu"][1])
        self.ceu_cor.default_value, self.ceu_forca.default_value = self.ceu0

    def nivel(self, g, v, tom="#FFFFFF", minimo=0.2):
        """v=1 é a luz cheia; perto de minimo tudo puxa para tom (a noite da marca)."""
        dia, t = max(0.0, min(1.0, (v - minimo) / (1 - minimo))), cor(tom)
        mix = lambda b: [x + (y - x) * dia for x, y in zip(t, b)]
        g(self.ceu_forca, "default_value", self.ceu0[1] * (0.35 + 0.65 * v))
        g(self.ceu_cor, "default_value", mix(self.ceu0[0][:3]) + [1.0])
        for n, o in self.obj.items():
            g(o.data, "energy", self.base[n][0] * v)
            g(o.data, "color", mix(self.base[n][1]))


# ------------------------------------------------------------------ câmera
def camera(pos=(0, -6.5, 1.7), alvo=(0.06, 0, 1.0), lente=50, abertura=1.6, foco=(0, -0.55, 0.85)):
    """Câmera de verdade: lente fixa, profundidade de campo. Para chegar perto, ande; não dê zoom."""
    c = bpy.data.cameras.new("camera")
    c.lens = lente
    o = ligar(bpy.data.objects.new("camera", c))
    o.location = pos
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    c.dof.use_dof = abertura > 0
    c.dof.focus_distance = (Vector(foco) - Vector(pos)).length
    c.dof.aperture_fstop = abertura or 2.8
    bpy.context.scene.camera = o
    return o


# ------------------------------------------------------------------ gravação de keyframes
class Gravador:
    """g(alvo, "location", valor) define e grava no quadro atual. Serve para objeto, luz, entrada de material e shape key."""
    q = 1

    def __call__(self, alvo, caminho, valor):
        setattr(alvo, caminho, valor)
        alvo.keyframe_insert(caminho, frame=self.q)

    def pose(self, obj, pos=None, graus=None, estica=None):
        """graus = rotação XYZ em graus; estica = altura relativa, conservando o volume."""
        if pos is not None:
            self(obj, "location", pos)
        if graus is not None:
            self(obj, "rotation_euler", [math.radians(a) for a in graus])
        if estica is not None:
            self(obj, "scale", (estica ** -0.5, estica ** -0.5, estica))

    def camera(self, cam, pos, alvo, foco=None, giro=0.0):
        """giro em graus inclina o horizonte (use pouco, no chicote ou no susto)."""
        pos, q = Vector(pos), (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y")
        e = q.to_euler()
        if giro:
            from mathutils import Quaternion
            e = (q @ Quaternion((0, 0, 1), math.radians(giro))).to_euler()
        ant = cam.rotation_euler.copy()
        e.make_compatible(ant)  # evita giro de 360 graus entre quadros, que viraria um borrão falso
        self(cam, "location", pos)
        self(cam, "rotation_euler", e)
        if foco is not None:
            self(cam.data.dof, "focus_distance", (Vector(foco) - pos).length)


# ------------------------------------------------------------------ render
def _brilho(forca, limiar):
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new("brilho", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, fim = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("CompositorNodeGlare"), ng.nodes.new("NodeGroupOutput")
    for k, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", limiar), ("Strength", forca), ("Size", 0.45)):
        gl.inputs[k].default_value = v
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ng.links.new(gl.outputs["Image"], fim.inputs[0])
    sc.compositing_node_group = ng


def _placa(pedida):
    prefs, usadas = bpy.context.preferences.addons["cycles"].preferences, []
    for tipo in [pedida] if pedida != "AUTO" else ["OPTIX", "METAL", "CUDA", "HIP", "ONEAPI"]:
        if tipo == "CPU":
            break
        try:
            prefs.compute_device_type = tipo
        except TypeError:
            continue
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == tipo
            if d.use:
                usadas.append(f"{d.name} ({d.type})")
        if usadas:
            break
    if not usadas and pedida not in ("AUTO", "CPU"):
        sys.exit(f"Error: nenhuma placa {pedida} encontrada")  # nunca cair na CPU pagando por GPU
    bpy.context.scene.cycles.device = "GPU" if usadas else "CPU"
    return usadas or ["CPU"]


def _quadros(txt, n):
    if "," in txt:
        return [int(q) for q in txt.split(",")]
    a, _, b = txt.partition("-")
    return list(range(int(a or 1), int(b or a or n) + 1))


def rodar(montar, animar, n, fps=30, formato=(1080, 1920), obturador=0.55, brilho=0.35, limiar=1.15):
    """Última linha de toda cena.py. montar() devolve um dicionário; animar(f, o, g) recebe f de 0 a n-1."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--parado", default="", help="uma imagem da pose de montar(), sem animação")
    ap.add_argument("--saida", default="quadros", help="pasta dos quadros; os que já existem são pulados")
    ap.add_argument("--quadros", default="", help="1-150 ou 1,40,75 (padrão: todos)")
    ap.add_argument("--amostras", type=int, default=24)
    ap.add_argument("--escala", type=int, default=40, help="porcentagem do formato final")
    ap.add_argument("--placa", default="AUTO")
    ap.add_argument("--transparente", action="store_true", help="fundo transparente, com a sombra preservada")
    ap.add_argument("--blend", default="", help="salva a cena para abrir no Blender, sem renderizar")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    o = montar()
    sc = bpy.context.scene
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = *formato, a.escala
    r.image_settings.file_format = "PNG"
    r.use_persistent_data = True
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = a.amostras, True, 0.01
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    tem_vidro = any(m.get("vidro") for m in bpy.data.materials)
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces = (14 if tem_vidro else 8), 4, (8 if tem_vidro else 4), 8
    cy.transmission_bounces = 12 if tem_vidro else 4
    cy.caustics_reflective = cy.caustics_refractive = False
    sc.view_settings.view_transform = "Khronos PBR Neutral"  # preserva as cores da marca; AgX e Filmic lavam
    if a.transparente:
        r.film_transparent, r.image_settings.color_mode = True, "RGBA"
        cy.film_transparent_glass = True  # o fundo novo aparece também através do vidro
        if "fundo" in bpy.data.objects:
            bpy.data.objects["fundo"].is_shadow_catcher = True
    if brilho and not a.transparente:  # o brilho estoura o recorte do alfa
        _brilho(brilho, limiar)
    placa = _placa(a.placa)
    print("PLACA", *placa, flush=True)

    tempos = []

    def render(arq):
        t = time.time()
        r.filepath = arq + ".parcial.png"  # só vira o arquivo final quando termina de gravar
        bpy.ops.render.render(write_still=True)
        os.replace(arq + ".parcial.png", arq)
        tempos.append(round(time.time() - t, 2))
        print(f"QUADRO {os.path.basename(arq)} {tempos[-1]}s", flush=True)

    if a.parado and not a.blend:
        render(os.path.abspath(a.parado))
    else:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
        sc.frame_start, sc.frame_end, r.fps = 1, n, fps
        r.use_motion_blur, r.motion_blur_shutter = obturador > 0, obturador or 0.5
        cy.use_animated_seed = True
        g = Gravador()
        for f in range(-PAD, n + PAD + 1):
            g.q = f + 1
            animar(f, o, g)
        if a.blend:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
            return
        os.makedirs(a.saida, exist_ok=True)
        for q in _quadros(a.quadros, n):
            arq = os.path.join(os.path.abspath(a.saida), f"{q:04d}.png")
            if not os.path.exists(arq):
                sc.frame_set(q)
                render(arq)
    print("FIM " + json.dumps(dict(placa=placa, amostras=a.amostras, tam=[formato[0] * a.escala // 100, formato[1] * a.escala // 100],
                                   quadros=len(tempos), segundos=round(sum(tempos), 1))), flush=True)
