"""PV maximum power point tracking: perturb and observe versus incremental conductance.

A small, reproducible demo related to my 2024 IEEE EPEi paper, which compared
classical and AI-based MPPT methods for stand-alone PV systems.

Model: single-diode PV module (Newton solve of the implicit I-V equation),
operated at a commanded voltage, as if by an ideal DC-DC converter. Irradiance
holds at 1000 W/m^2, ramps down to 400 W/m^2 (a passing cloud), holds, then steps
to 900 W/m^2. The current sensor has 1 % random noise. Ramps and noise are the
conditions where the methods are often said to differ. In this simple model both
stay within about 2.5 % of the available power, so neither has a clear advantage:
a useful reminder to test claims under the conditions that matter.
Simplifications: ideal converter, constant cell temperature (25 C), one module.
The paper's work used Simulink models; this script is a compact re-implementation
for illustration only.

Run:  python pv_mppt_comparison.py      -> prints tracking efficiency, saves a figure to ../docs/img
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

IMG = Path(__file__).resolve().parent.parent / "docs" / "img"
IMG.mkdir(parents=True, exist_ok=True)
NAVY, GREY, TEAL = "#1f3a5f", "#8a93a0", "#2f7d6d"

# Generic 60-cell module, STC values (illustrative)
NS, ISC, VOC = 60, 9.0, 37.5
N_IDEAL, RS, RSH = 1.3, 0.25, 300.0
VT = 1.380649e-23 * 298.15 / 1.602176634e-19 * N_IDEAL * NS


def current(v, g):
    """Module current at voltage v (V) and irradiance g (W/m^2)."""
    iph = ISC * g / 1000.0
    i0 = ISC / (np.exp(VOC / VT) - 1.0)
    i = iph
    for _ in range(50):  # Newton iteration on f(i) = 0
        e = np.exp((v + i * RS) / VT)
        f = iph - i0 * (e - 1.0) - (v + i * RS) / RSH - i
        df = -i0 * e * RS / VT - RS / RSH - 1.0
        i -= f / df
    return max(i, 0.0)


def p_max(g):
    v = np.linspace(0.0, VOC, 800)
    return max(vv * current(vv, g) for vv in v)


RNG = np.random.default_rng(7)
NOISE = 0.01


def measure(i):
    return i * (1.0 + NOISE * RNG.standard_normal())


def perturb_observe(steps, g_of_k, dv=0.4, v0=20.0):
    v, p_prev, v_prev = v0, 0.0, v0 - dv
    out = []
    for k in range(steps):
        i_true = current(v, g_of_k(k))
        out_p = v * i_true
        p = v * measure(i_true)
        step = dv if (p - p_prev) * (v - v_prev) > 0 else -dv
        v_prev, p_prev = v, p
        v = float(np.clip(v + step, 0.0, VOC))
        out.append(out_p)
    return np.array(out)


def incremental_conductance(steps, g_of_k, dv=0.4, v0=20.0, eps=0.02):
    v, v_prev = v0, v0 - dv
    i_prev = measure(current(v_prev, g_of_k(0)))
    out = []
    for k in range(steps):
        g = g_of_k(k)
        i_true = current(v, g)
        i = measure(i_true)
        dV, dI = v - v_prev, i - i_prev
        if abs(dV) < 1e-9:
            step = 0.0 if abs(dI) < 1e-6 else (dv if dI > 0 else -dv)
        else:
            s = dI / dV + i / v          # dP/dV / v
            step = 0.0 if abs(s) < eps else (dv if s > 0 else -dv)
        v_prev, i_prev = v, i
        v = float(np.clip(v + step, 0.0, VOC))
        out.append(v_prev * i_true)
    return np.array(out)


def main():
    steps = 300
    def profile(k):
        if k < 80:
            return 1000.0
        if k < 180:
            return 1000.0 - 6.0 * (k - 80)   # ramp to 400 W/m^2
        return 400.0 if k < 260 else 900.0
    pmax = np.array([p_max(profile(k)) for k in range(steps)])
    po = perturb_observe(steps, profile)
    inc = incremental_conductance(steps, profile)
    ramp = slice(80, 180)
    for name, p in (("Perturb and observe", po), ("Incremental conductance", inc)):
        print(f"{name:26s} efficiency: whole run {100 * p.sum() / pmax.sum():5.1f} %, "
              f"during ramp {100 * p[ramp].sum() / pmax[ramp].sum():5.1f} %")

    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=150)
    k = np.arange(steps)
    ax.plot(k, pmax, color=GREY, lw=2.2, label="Available maximum power")
    ax.plot(k, po, color=TEAL, lw=1.1, label="Perturb and observe")
    ax.plot(k, inc, color=NAVY, lw=1.1, ls="--", label="Incremental conductance")
    ax.set_xlabel("MPPT step")
    ax.set_ylabel("PV power (W)")
    ax.set_title("MPPT with a cloud ramp (1000 to 400 W/m$^2$), a step to 900 W/m$^2$ and 1 % sensor noise", fontsize=9)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(IMG / "pv_mppt_comparison.png")
    print(f"Figure saved to {IMG}")


if __name__ == "__main__":
    main()
