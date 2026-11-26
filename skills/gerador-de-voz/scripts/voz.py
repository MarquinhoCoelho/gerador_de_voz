#!/usr/bin/env python3
"""Ferramenta da skill gerador-de-voz.

Conversa com o VoiceStudio (http://localhost:3900) e usa o ffmpeg.
Só usa a biblioteca padrão do Python.

Comandos:
  status                                  confere VoiceStudio, modelo e ffmpeg
  analisar  AUDIO                         qualidade + transcrição + divide em partes
  cortar    AUDIO INICIO FIM SAIDA.wav    recorta um trecho limpo (segundos)
  clonar    TRECHO.wav --nome NOME [--texto TEXTO]
  gerar     --perfil ID --saida SAIDA.wav (--texto T | --arquivo-texto ARQ)
            [--seed N] [--velocidade V] [--temperatura T]
  equalizar ENTRADA SAIDA.wav --grave DB  (negativo = menos grave, positivo = mais)
  perfis                                  lista as vozes salvas
"""
import argparse
import array
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import uuid

API = os.environ.get("VOICESTUDIO_URL", "http://localhost:3900")

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


# ---------------------------------------------------------------- utilitários
def erro(msg, codigo=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(codigo)


def precisa_ffmpeg():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        erro("ffmpeg não encontrado. Instale com: winget install Gyan.FFmpeg "
             "(depois feche e abra o terminal).")


def rodar(cmd):
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def duracao(caminho):
    r = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "csv=p=0", caminho])
    try:
        return float(r.stdout.strip())
    except ValueError:
        erro(f"não consegui ler o áudio '{caminho}'. O arquivo existe e é um áudio?")


def http(metodo, rota, campos=None, arquivos=None, json_body=None, timeout=60):
    url = API + rota
    headers = {}
    dados = None
    if json_body is not None:
        dados = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    elif campos is not None or arquivos is not None:
        fronteira = uuid.uuid4().hex
        partes = []
        for k, v in (campos or {}).items():
            if v is None:
                continue
            partes.append(f'--{fronteira}\r\nContent-Disposition: form-data; '
                          f'name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, caminho in (arquivos or {}).items():
            nome = os.path.basename(caminho)
            with open(caminho, "rb") as f:
                conteudo = f.read()
            partes.append(f'--{fronteira}\r\nContent-Disposition: form-data; '
                          f'name="{k}"; filename="{nome}"\r\nContent-Type: '
                          f'application/octet-stream\r\n\r\n'.encode() + conteudo + b"\r\n")
        partes.append(f"--{fronteira}--\r\n".encode())
        dados = b"".join(partes)
        headers["Content-Type"] = f"multipart/form-data; boundary={fronteira}"
    req = urllib.request.Request(url, data=dados, method=metodo, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers.get("Content-Type", "")
    except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
        erro(f"VoiceStudio não respondeu em {API} ({e}). Abra o app VoiceStudio "
             "e espere ele terminar de iniciar.")


def explicar_erro_api(status, corpo):
    try:
        d = json.loads(corpo)
    except Exception:
        d = {"detail": corpo[:400].decode(errors="replace")}
    det = d.get("detail", d)
    if isinstance(det, dict) and det.get("code") == "model_licence_required":
        erro("falta aceitar a licença do modelo de voz. No VoiceStudio: "
             "Configurações > Modelos > TTS > OmniVoice > aceitar licença.")
    if isinstance(det, str) and "starting" in det:
        erro("o VoiceStudio ainda está iniciando. Espere 1 minuto e tente de novo.")
    erro(f"o VoiceStudio respondeu {status}: {json.dumps(det, ensure_ascii=False)[:500]}")


def transcrever(caminho):
    st, corpo, _ = http("POST", "/v1/audio/transcriptions",
                        campos={"model": "whisper-1", "language": "pt",
                                "response_format": "verbose_json"},
                        arquivos={"file": caminho}, timeout=900)
    if st != 200:
        explicar_erro_api(st, corpo)
    return json.loads(corpo)


def amostras(caminho, taxa=48000):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", caminho, "-f", "f32le",
                        "-ac", "1", "-ar", str(taxa), "-"], capture_output=True)
    a = array.array("f")
    a.frombytes(r.stdout[: len(r.stdout) // 4 * 4])
    return a


def silencios(caminho, ruido="-40dB", minimo=0.35):
    r = rodar(["ffmpeg", "-hide_banner", "-i", caminho, "-af",
               f"silencedetect=noise={ruido}:d={minimo}", "-f", "null", "-"])
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = duracao(caminho)
    while len(fim) < len(ini):
        fim.append(total)
    return list(zip(ini, fim))


# ---------------------------------------------------------------- comandos
def cmd_status(_):
    print("ffmpeg:", "ok" if shutil.which("ffmpeg") else "NÃO INSTALADO")
    st, corpo, _ = http("GET", "/health", timeout=10)
    print("VoiceStudio:", corpo.decode(errors="replace"))
    st, corpo, _ = http("GET", "/model/status", timeout=10)
    if st == 200:
        d = json.loads(corpo)
        print("Modelo de voz:", d.get("status"), "| carregado:", d.get("loaded"))


def cmd_perfis(_):
    st, corpo, _ = http("GET", "/profiles", timeout=30)
    if st != 200:
        explicar_erro_api(st, corpo)
    for p in json.loads(corpo):
        if p.get("is_demo"):
            continue
        print(f"{p['id']}  {p['name']}")


def cmd_analisar(a):
    precisa_ffmpeg()
    caminho = a.audio
    total = duracao(caminho)
    r = rodar(["ffprobe", "-v", "error", "-show_entries",
               "stream=codec_name,sample_rate:format=bit_rate", "-of",
               "default=nw=1", caminho])
    info = dict(l.split("=", 1) for l in r.stdout.split() if "=" in l)
    s = amostras(caminho)
    taxa = 48000
    estouro = {}
    pico = 0.0
    soma = 0.0
    for i, v in enumerate(s):
        av = abs(v)
        soma += v * v
        if av > pico:
            pico = av
        if av >= 0.99:
            seg = i // taxa
            estouro[seg] = estouro.get(seg, 0) + 1
    rms = (soma / max(len(s), 1)) ** 0.5
    import math
    rms_db = 20 * math.log10(rms) if rms > 0 else -99

    print(f"Arquivo: {caminho}")
    print(f"Duração: {total:.1f} s | formato: {info.get('codec_name')} "
          f"{info.get('sample_rate')} Hz | bitrate: {info.get('bit_rate')}")
    print(f"Volume médio: {rms_db:.1f} dB | pico: {pico:.2f}")
    avisos = []
    if info.get("codec_name") == "opus" and int(info.get("bit_rate") or 0) < 40000:
        avisos.append("Parece áudio do WhatsApp (comprimido). Funciona, mas o gravador "
                      "do celular dá um clone melhor.")
    if rms_db < -35:
        avisos.append("Áudio muito baixo: grave mais perto do microfone.")
    seg_estouro = sorted(k for k, v in estouro.items() if v > 20)
    if seg_estouro:
        avisos.append("Estouro (voz rachada) nos segundos: "
                      + ", ".join(str(x) for x in seg_estouro)
                      + ". Evite esses trechos ao cortar.")

    sil = silencios(caminho, minimo=0.35)
    pausas_longas = [(i, f) for i, f in sil if f - i >= 1.8 and i > 0.5 and f < total - 0.5]

    print("\nTranscrevendo pelo VoiceStudio (pode levar 1 a 2 minutos)...")
    tr = transcrever(caminho)
    segs = tr.get("segments", [])

    # divide em partes pelas pausas longas (onde a pessoa trocou de contexto)
    cortes = [0.0] + [(i + f) / 2 for i, f in pausas_longas] + [total]
    partes = []
    for n in range(len(cortes) - 1):
        ini, fim = cortes[n], cortes[n + 1]
        texto = " ".join(x["text"].strip() for x in segs
                         if ini <= (x["start"] + x["end"]) / 2 < fim)
        if texto:
            partes.append({"parte": len(partes) + 1, "inicio": round(ini, 2),
                           "fim": round(fim, 2), "duracao": round(fim - ini, 1),
                           "texto": texto})

    print("\nSegmentos (início-fim em segundos):")
    for x in segs:
        print(f"  {x['start']:6.1f}-{x['end']:6.1f}  {x['text'].strip()}")
    print(f"\nPartes separadas por pausas longas (>= 1,8 s): {len(partes)}")
    for p in partes:
        print(f"  Parte {p['parte']}: {p['inicio']}-{p['fim']} s ({p['duracao']} s) "
              f"-> {p['texto'][:120]}")
    print("\nPausas (para escolher cortes limpos):",
          ", ".join(f"{i:.1f}-{f:.1f}" for i, f in sil))
    if avisos:
        print("\nAVISOS:")
        for x in avisos:
            print("  -", x)
    saida = os.path.splitext(caminho)[0] + "-analise.json"
    with open(saida, "w", encoding="utf-8") as f:
        json.dump({"arquivo": caminho, "duracao": total, "rms_db": rms_db,
                   "estouro_segundos": seg_estouro, "silencios": sil,
                   "segmentos": segs, "partes": partes, "avisos": avisos},
                  f, ensure_ascii=False, indent=2)
    print(f"\nAnálise salva em: {saida}")


def cmd_cortar(a):
    precisa_ffmpeg()
    ini, fim = float(a.inicio), float(a.fim)
    if fim <= ini:
        erro("o fim precisa ser maior que o início.")
    d = fim - ini
    filtro = (f"afade=t=in:d=0.05,afade=t=out:st={max(d - 0.15, 0):.3f}:d=0.15,"
              "adelay=300,apad=pad_dur=0.3,alimiter=limit=0.89:level=0")
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    r = rodar(["ffmpeg", "-y", "-v", "error", "-ss", str(ini), "-to", str(fim),
               "-i", a.audio, "-af", filtro, "-ar", "24000", "-ac", "1",
               "-c:a", "pcm_s16le", a.saida])
    if r.returncode != 0:
        erro(r.stderr[-400:])
    print(f"Trecho salvo: {a.saida} ({duracao(a.saida):.1f} s)")
    if d > 20:
        print("Aviso: mais de 20 s. O VoiceStudio usa no máximo 20 s; prefira 12 a 20 s.")
    if d < 6:
        print("Aviso: menos de 6 s. Trechos curtos podem embolar o início das frases.")


def cmd_clonar(a):
    st, corpo, _ = http("POST", "/profiles",
                        campos={"name": a.nome, "language": "Portuguese",
                                "kind": "clone", "ref_text": a.texto or None},
                        arquivos={"ref_audio": a.trecho}, timeout=600)
    if st not in (200, 201):
        explicar_erro_api(st, corpo)
    p = json.loads(corpo)
    print(f"Voz criada: {p['name']}")
    print(f"ID do perfil: {p['id']}")
    print(f"Texto que o app entendeu da amostra: {p.get('ref_text', '')}")


def cmd_gerar(a):
    precisa_ffmpeg()
    texto = a.texto
    if a.arquivo_texto:
        with open(a.arquivo_texto, encoding="utf-8") as f:
            texto = f.read().strip()
    if not texto:
        erro("informe --texto ou --arquivo-texto.")
    campos = {"text": texto, "profile_id": a.perfil, "language": "Portuguese",
              "class_temperature": str(a.temperatura), "seed": str(a.seed)}
    if a.velocidade and abs(a.velocidade - 1.0) > 1e-6:
        campos["speed"] = str(a.velocidade)
    print("Gerando... no computador sem placa de vídeo leva de 3 a 10 minutos. "
          "Não deixe o PC entrar em suspensão.")
    st, corpo, tipo = http("POST", "/generate", campos=campos, timeout=1800)
    if st != 200 or "json" in tipo:
        explicar_erro_api(st, corpo)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    with open(a.saida, "wb") as f:
        f.write(corpo)
    dur = duracao(a.saida)
    tr = transcrever(a.saida)
    falado = tr.get("text", "").strip()
    ppm = len(falado.split()) / dur * 60 if dur else 0
    print(f"Áudio salvo: {os.path.abspath(a.saida)}")
    print(f"Duração: {dur:.1f} s | ritmo: {ppm:.0f} palavras por minuto")
    print(f"O que a voz falou: {falado}")
    if ppm > 175:
        print("Aviso: ritmo rápido (ideal 140 a 170). Gere de novo com --velocidade 0.85.")
    elif 0 < ppm < 120:
        print("Aviso: ritmo lento. Gere de novo com --velocidade 1.1.")


def cmd_equalizar(a):
    precisa_ffmpeg()
    g = float(a.grave)
    if g < 0:
        corte = 80 + int(abs(g) * 4)          # -5 dB -> corta abaixo de 100 Hz
        brilho = min(abs(g) * 0.3, 2.5)
        filtro = (f"highpass=f={corte},bass=g={g}:f=200:w=0.7,"
                  f"equalizer=f=3000:t=q:w=1:g={brilho:.1f}")
    else:
        filtro = f"highpass=f=60,bass=g={g}:f=150:w=0.7"
    filtro += ",alimiter=limit=0.89:level=0"
    r = rodar(["ffmpeg", "-y", "-v", "error", "-i", a.entrada, "-af", filtro,
               "-c:a", "pcm_s16le", a.saida])
    if r.returncode != 0:
        erro(r.stderr[-400:])
    print(f"Áudio ajustado: {os.path.abspath(a.saida)} (grave {g:+.0f} dB)")


def main():
    p = argparse.ArgumentParser(description="Clonagem de voz com o VoiceStudio")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status").set_defaults(f=cmd_status)
    sub.add_parser("perfis").set_defaults(f=cmd_perfis)
    s = sub.add_parser("analisar"); s.add_argument("audio"); s.set_defaults(f=cmd_analisar)
    s = sub.add_parser("cortar")
    for x in ("audio", "inicio", "fim", "saida"):
        s.add_argument(x)
    s.set_defaults(f=cmd_cortar)
    s = sub.add_parser("clonar"); s.add_argument("trecho"); s.add_argument("--nome", required=True)
    s.add_argument("--texto"); s.set_defaults(f=cmd_clonar)
    s = sub.add_parser("gerar"); s.add_argument("--perfil", required=True)
    s.add_argument("--saida", required=True); s.add_argument("--texto")
    s.add_argument("--arquivo-texto"); s.add_argument("--seed", type=int, default=7)
    s.add_argument("--velocidade", type=float, default=1.0)
    s.add_argument("--temperatura", type=float, default=0.4); s.set_defaults(f=cmd_gerar)
    s = sub.add_parser("equalizar"); s.add_argument("entrada"); s.add_argument("saida")
    s.add_argument("--grave", required=True); s.set_defaults(f=cmd_equalizar)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
