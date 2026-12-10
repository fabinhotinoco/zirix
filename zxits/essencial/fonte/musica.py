"""Trilha original "Tech pulse" para os vídeos do ZXtrack.

Sintetizada do zero (numpy), sem samples nem música de terceiros: sem risco de
direitos autorais no WhatsApp, Instagram ou YouTube.

O arranjo segue a linha do tempo do deck (tempos.json, gerado por
`node render.mjs tempos`), então cada troca de slide cai num tempo forte:

  capa ............ pad + arpejo filtrado + riser (expectativa)
  desafio ......... entra o groove: bumbo, baixo pulsante, palmas
  telas ........... groove completo com chimbal e arpejo aberto
  identificação ... quebra: sai o bumbo, fica o arpejo (respiro/curiosidade)
  app ............. volta o groove
  CTA ............. impacto, último compasso e acorde final que se apaga

Uso:  python3 musica.py tempos.json saida.wav
"""
from __future__ import annotations

import json
import sys
import wave

import numpy as np

SR = 48_000
RNG = np.random.default_rng(7)  # semente fixa: a trilha sai sempre igual


# --------------------------------------------------------------------------
# Utilitários
# --------------------------------------------------------------------------
def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def env_ad(n: int, a: float, d: float) -> np.ndarray:
    """Envelope ataque/decaimento exponencial (segundos)."""
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    return att * np.exp(-np.maximum(t - a, 0) / d)


def fft_filter(x: np.ndarray, lo: float | None = None, hi: float | None = None) -> np.ndarray:
    """Passa-faixa suave no domínio da frequência (para one-shots curtos)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))


def saw_additive(freq: float, n: int, bright: float, decay_k: float = 0.0) -> np.ndarray:
    """Dente de serra limitado em banda; harmônicos altos somem mais rápido (efeito de filtro)."""
    t = np.arange(n) / SR
    out = np.zeros(n)
    kmax = int(min(40, (SR / 2.2) / freq))
    for k in range(1, kmax + 1):
        amp = (1 / k) * np.exp(-k / bright)
        if decay_k:
            amp = amp * np.exp(-t * k * decay_k)
        out += amp * np.sin(2 * np.pi * freq * k * t + k * 0.7)
    return out


class Mix:
    """Barramento estéreo com envio de reverb."""

    def __init__(self, dur: float):
        self.n = int(dur * SR)
        self.dry = np.zeros((self.n, 2))
        self.send = np.zeros((self.n, 2))

    def add(self, x: np.ndarray, t: float, gain: float = 1.0, pan: float = 0.0, rev: float = 0.0):
        i = int(t * SR)
        if i >= self.n:
            return
        x = x[: self.n - i]
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        st = np.stack([x * l, x * r], 1) * gain
        self.dry[i:i + len(x)] += st
        if rev:
            self.send[i:i + len(x)] += st * rev


# --------------------------------------------------------------------------
# Instrumentos (one-shots)
# --------------------------------------------------------------------------
def kick() -> np.ndarray:
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t / 0.035)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22)
    click = fft_filter(RNG.standard_normal(n), lo=2000) * np.exp(-t / 0.004) * 0.25
    return np.tanh(1.6 * (body + click))


def clap() -> np.ndarray:
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    e = sum(np.exp(-np.maximum(t - o, 0) / 0.012) * (t >= o) for o in (0, 0.011, 0.023))
    e += 0.6 * np.exp(-np.maximum(t - 0.03, 0) / 0.09) * (t >= 0.03)
    return fft_filter(RNG.standard_normal(n), lo=900, hi=6000) * e * 0.8


def hat(open_: bool = False) -> np.ndarray:
    n = int((0.25 if open_ else 0.06) * SR)
    t = np.arange(n) / SR
    return fft_filter(RNG.standard_normal(n), lo=7000) * np.exp(-t / (0.07 if open_ else 0.014)) * 0.5


def bass_note(midi: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    x = saw_additive(hz(midi), n, bright=3.0, decay_k=0.0) + 0.6 * np.sin(2 * np.pi * hz(midi) * np.arange(n) / SR)
    return np.tanh(1.4 * x) * env_ad(n, 0.004, dur * 0.7)


def pluck(midi: float, dur: float = 0.35) -> np.ndarray:
    n = int(dur * SR)
    a = saw_additive(hz(midi), n, bright=8, decay_k=0.9)
    b = saw_additive(hz(midi) * 1.004, n, bright=8, decay_k=0.9)
    return (a + b) * env_ad(n, 0.002, 0.16) * 0.5


def pad_chord(notes: list[int], dur: float) -> tuple[np.ndarray, np.ndarray]:
    n = int(dur * SR)
    t = np.arange(n) / SR
    left, right = np.zeros(n), np.zeros(n)
    for m in notes:
        for d, side in ((-0.09, 0), (0.0, 0.5), (0.08, 1)):
            f = hz(m + d)
            v = saw_additive(f, n, bright=2.2)
            left += v * (1 - side)
            right += v * side
    e = np.clip(t / 0.35, 0, 1) * np.clip((dur - t) / 0.4, 0, 1)
    return left * e * 0.12, right * e * 0.12


def riser(dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = RNG.standard_normal(n)
    # filtro que abre: mistura de versões grave/aguda conforme o tempo
    lo_v, hi_v = fft_filter(noise, hi=800), fft_filter(noise, lo=2500)
    k = (t / dur) ** 2
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 1400 * k) / SR) * 0.15
    return ((1 - k) * lo_v + k * fft_filter(hi_v, hi=10000) + sweep) * k * 0.6


def impact() -> np.ndarray:
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t / 0.08)) / SR) * np.exp(-t / 0.6)
    crash = fft_filter(RNG.standard_normal(n), lo=3000, hi=12000) * np.exp(-t / 0.25) * 0.12
    return np.tanh(1.3 * boom) + crash


def swoosh(dur: float = 0.32) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    return fft_filter(RNG.standard_normal(n), lo=1500, hi=9000) * (t / dur) ** 3 * 0.35


# --------------------------------------------------------------------------
# Arranjo
# --------------------------------------------------------------------------
def compor(tempos: dict) -> np.ndarray:
    bpm = 125
    beat = 60 / bpm
    bar = 4 * beat
    slides = tempos["slides"]
    dur = tempos["duracao"] + 0.9
    mix = Mix(dur)

    t_desafio = slides[1]["inicio"]
    t_telas = slides[2]["inicio"]
    # opcionais: a versão curta não tem quebra; o slide de logo fecha o vídeo
    quebra = next((s for s in slides if s["tipo"] in ("ids", "quebra")), None)
    logo = next((s for s in slides if s["tipo"] == "logo"), None)
    t_cta = next((s for s in slides if s["tipo"] == "cta"), slides[-1])["inicio"]
    t_fim = slides[-1]["fim"]
    t_final = logo["inicio"] if logo else t_fim - bar   # onde entra o acorde final

    # Lá menor: Am – F – C – G (um acorde por compasso)
    prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    K, CL, HC, HO = kick(), clap(), hat(), hat(True)

    def chord_at(t: float):
        # no fecho (logo) tudo fica no acorde final, Lá menor
        return prog[0] if t >= t_final else prog[int(t // bar) % 4]

    # pad: em todo o vídeo, um acorde por compasso
    nbars = int(np.ceil(t_final / bar))
    for b in range(nbars):
        t0 = b * bar
        root, notes = prog[b % 4]
        L, R = pad_chord([n + 12 for n in notes] + [root + 12], bar + 0.35)
        g = 0.5 if t0 < t_desafio else 0.8
        mix.add(L, t0, g, pan=-1, rev=0.5)
        mix.add(R, t0, g, pan=1, rev=0.5)

    # arpejo em semicolcheias com eco
    patt = [0, 1, 2, 1, 3, 2, 1, 2]
    s16 = beat / 4
    t = 0.0
    k = 0
    while t < t_fim - 1e-6:
        _, notes = chord_at(t)
        tones = notes + [notes[0] + 12]
        m = tones[patt[k % 8]] + 12
        intro = t < t_desafio
        g = (0.18 + 0.25 * (t / t_desafio)) if intro else 0.42
        p = pluck(m) if not intro else fft_filter(pluck(m), hi=1800 + 3000 * t / t_desafio)
        pan = -0.35 if k % 2 else 0.35
        mix.add(p, t, g, pan=pan, rev=0.25)
        mix.add(p, t + 3 * s16, g * 0.35, pan=-pan, rev=0.3)  # eco pontilhado
        t += s16
        k += 1

    # riser + virada de caixa antes do groove entrar
    r = riser(2 * beat * 2)
    mix.add(r, t_desafio - len(r) / SR, 0.22, rev=0.3)
    for j in range(8):
        mix.add(CL, t_desafio - beat + j * beat / 8, 0.12 + 0.06 * j)

    # groove
    def groove(t0: float, t1: float, hats: bool = True):
        t = t0
        i = 0
        while t < t1 - 1e-6:
            mix.add(K, t, 0.95)
            # sidechain: o baixo "respira" com o bumbo
            for q in range(4):
                tq = t + q * s16
                if tq >= t1:
                    break
                root, _ = chord_at(tq)
                g = [0.25, 0.55, 0.7, 0.6][q]
                mix.add(bass_note(root - 12 + (12 if q == 2 else 0), s16 * 0.95), tq, g * 0.55)
            if i % 2 == 1:
                mix.add(CL, t, 0.5, rev=0.25)
            if hats:
                mix.add(HC, t + beat / 2, 0.45, pan=0.25)
                mix.add(HC, t + beat / 4, 0.18, pan=-0.2)
                mix.add(HC, t + 3 * beat / 4, 0.18, pan=-0.2)
                if i % 4 == 3:
                    mix.add(HO, t + beat / 2, 0.35, pan=0.3)
            t += beat
            i += 1

    groove(t_desafio, t_telas, hats=False)
    if quebra:
        groove(t_telas, quebra["inicio"])
        # quebra: só arpejo/pad + riser curto para a volta
        rq = riser(quebra["fim"] - quebra["inicio"])
        mix.add(rq, quebra["inicio"], 0.2, rev=0.3)
        groove(quebra["fim"], t_cta)
    else:
        groove(t_telas, t_cta)
    groove(t_cta, t_final if logo else t_cta + 2 * bar)

    # impacto no começo do vídeo, na volta da quebra, no CTA e no logo
    mix.add(impact(), 0.0, 0.45, rev=0.4)
    if quebra:
        mix.add(impact(), quebra["fim"], 0.5, rev=0.4)
    mix.add(impact(), t_cta, 0.8, rev=0.5)
    if logo:
        mix.add(riser(2 * beat), t_final - 2 * beat, 0.18, rev=0.3)
        mix.add(impact(), t_final, 0.9, rev=0.6)

    # swoosh discreto em cada troca de slide
    for s in slides[1:]:
        sw = swoosh()
        mix.add(sw, s["inicio"] - len(sw) / SR, 0.5, pan=0.0, rev=0.2)

    # acorde final sustentado
    L, R = pad_chord([57, 60, 64, 69, 45], dur - t_final)
    mix.add(L, t_final, 1.1, pan=-1, rev=0.6)
    mix.add(R, t_final, 1.1, pan=1, rev=0.6)

    # reverb por convolução com IR sintética (cauda de ~1,8 s)
    n_ir = int(1.8 * SR)
    ti = np.arange(n_ir) / SR
    out = mix.dry.copy()
    for ch in range(2):
        ir = RNG.standard_normal(n_ir) * np.exp(-ti / 0.45)
        ir = fft_filter(ir, lo=200, hi=7000)
        ir /= np.sqrt(np.sum(ir ** 2))
        N = mix.n + n_ir
        wet = np.fft.irfft(np.fft.rfft(mix.send[:, ch], N) * np.fft.rfft(ir, N), N)[: mix.n]
        out[:, ch] += wet * 0.6

    # fade final e saturação suave
    tt = np.arange(mix.n) / SR
    out *= np.clip((dur - tt) / 1.4, 0, 1)[:, None]
    out = np.tanh(out / (np.max(np.abs(out)) + 1e-9) * 1.6) * 0.89
    return out


def salva_wav(x: np.ndarray, caminho: str):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    tempos = json.load(open(sys.argv[1]))
    salva_wav(compor(tempos), sys.argv[2])
    print("trilha", sys.argv[2])
