"""Render final no Modal, com os quadros divididos entre várias placas. Gasta crédito: combine antes.

VIDEO=/caminho/do/video modal run render_modal.py --conferir              mostra o que falta e a estimativa, sem gastar
VIDEO=/caminho/do/video modal run render_modal.py --quadros 71-74         teste com poucos quadros
VIDEO=/caminho/do/video modal run render_modal.py --placas 10             tudo
VIDEO=/caminho/do/video modal run render_modal.py --refazer 60-90         só o trecho que mudou
Os quadros vão para VIDEO/final. Os prontos são pulados: se cair, é só rodar de novo.
"""
import os
import pathlib
import subprocess
import sys
import time

import modal

URL = "https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz"
PRECO = 0.00061  # US$ por segundo de L40S com 4 CPUs e 8 GB (dezembro de 2026; confira em modal.com/pricing)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("curl", "xz-utils", "xorg", "libxkbcommon0", "libegl1", "libgl1", "libsm6")
    .run_commands(f"mkdir -p /opt/blender && curl -fsSL {URL} | tar -xJ -C /opt/blender --strip-components=1")
)
if modal.is_local():
    VIDEO = pathlib.Path(os.environ.get("VIDEO", ".")).resolve()
    if not (VIDEO / "cena.py").exists():
        sys.exit(f"não há cena.py em {VIDEO}; use VIDEO=/caminho/do/video")
    image = image.add_local_file(VIDEO / "cena.py", "/root/cena/cena.py").add_local_dir(VIDEO / "kit", "/root/cena/kit", ignore=["__pycache__"])
    if (VIDEO / "arquivos").is_dir():
        image = image.add_local_dir(VIDEO / "arquivos", "/root/cena/arquivos")
app = modal.App("video-3d", image=image)


@app.function(gpu="L40S", cpu=4, memory=8192, timeout=3600, max_containers=10, scaledown_window=5, retries=0)
def render(quadros: list[int], amostras: int, transparente: bool) -> dict:
    """Devolve os PNGs do lote e o tempo de cada quadro."""
    t0 = time.time()
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    saida, log = pathlib.Path("/tmp/quadros"), []
    for placa in ("OPTIX", "CUDA"):  # OptiX usa os núcleos de ray tracing; sem ele no contêiner, vai de CUDA
        p = subprocess.run(
            ["/opt/blender/blender", "-b", "--factory-startup", "-P", "/root/cena/cena.py", "--", "--placa", placa, "--amostras", str(amostras),
             "--escala", "100", "--saida", str(saida), "--quadros", ",".join(map(str, quadros))] + ["--transparente"] * transparente,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        log = p.stdout.splitlines()
        pngs = {q: saida / f"{q:04d}.png" for q in quadros}
        if all(x.exists() for x in pngs.values()):
            return dict(gpu=gpu, placa=placa, total=time.time() - t0, tempos=[l for l in log if l.startswith("QUADRO")],
                        png={q: x.read_bytes() for q, x in pngs.items()})
        print(f"{placa} falhou em {gpu}:", *log[-12:], sep="\n")
    raise RuntimeError("nenhum quadro saiu: " + " | ".join(log[-5:]))


@app.local_entrypoint()
def main(quadros: str = "", refazer: str = "", amostras: int = 128, placas: int = 1, gpu: str = "L40S",
         segundos: float = 5.0, transparente: bool = False, conferir: bool = False):
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import quadros as Q
    final = VIDEO / "final"
    if conferir:
        n = len([q for q in Q.faixa(refazer or quadros, Q.info(VIDEO)[0]) if refazer or not (final / f"{q:04d}.png").exists()])
        pl = max(1, min(placas, 10, n or 1))
        print(f"{n} quadros, {amostras} amostras, {pl} placas. Com {segundos:g} s por quadro e 30 s de partida por placa: "
              f"~{(n * segundos / pl + 30) / 60:.0f} min e ~US$ {(n * segundos + 30 * pl) * PRECO:.2f}. Nada foi gasto.")
        return
    falta = Q.falta(VIDEO, final, quadros, refazer, f"{amostras}{transparente or ''}")
    if not falta:
        print("nada a fazer: todos os quadros já estão em final/")
        return
    placas = max(1, min(placas, 10, len(falta)))
    lotes = [falta[i::placas] for i in range(placas)]  # intercalados: cada placa pega partes leves e pesadas
    fn = render if gpu == "L40S" else render.with_options(gpu=gpu)
    t0, pago, erros = time.time(), 0.0, 0
    for r in fn.map(lotes, kwargs=dict(amostras=amostras, transparente=transparente), order_outputs=False, return_exceptions=True):
        if isinstance(r, Exception):
            erros += 1
            print("LOTE FALHOU:", r)
            continue
        for q, data in r["png"].items():
            (final / f"{q:04d}.png").write_bytes(data)
        pago += r["total"]
        print(f"{r['gpu']} via {r['placa']}: {len(r['png'])} quadros em {r['total']:.0f}s", *r["tempos"][:4], sep="\n  ")
    print(f"relógio {time.time() - t0:.0f}s, placa {pago:.0f}s, ~US$ {pago * PRECO:.2f}. Em final/: {len(list(final.glob('[0-9]*.png')))} quadros."
          + (f" {erros} lotes falharam: rode de novo para completar." if erros else ""))
