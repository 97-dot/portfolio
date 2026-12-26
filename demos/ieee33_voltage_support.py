"""IEEE 33-bus voltage support by a converter-interfaced DER.

A small, reproducible demo related to my PhD work on grid support from
converter-interfaced sources on the IEEE 33-bus (Baran and Wu) network. It shows
that WHERE the sources connect matters: one source at the weakest bus is not
enough, because the feeder has two weak laterals; sources at the ends of both
laterals lift every bus above 0.95 pu, and reactive support cuts losses further.

Simplification: the DER (PV / wind / battery behind an inverter) is modelled as
a static generator with a chosen active power P and reactive power Q. The full
study used detailed converter, filter and controller models in Simulink and
OPAL-RT; this script only shows the steady-state load-flow effect.

Run:  python ieee33_voltage_support.py      -> prints a table, saves figures to ../docs/img
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandapower as pp
import pandapower.networks as pn

IMG = Path(__file__).resolve().parent.parent / "docs" / "img"
IMG.mkdir(parents=True, exist_ok=True)
NAVY, GREY, TEAL = "#1f3a5f", "#8a93a0", "#2f7d6d"


def solve(ders=()):
    """ders: iterable of (0-based bus index, P in MW, Q in Mvar)."""
    net = pn.case33bw()
    for bus, p_mw, q_mvar in ders:
        pp.create_sgen(net, bus, p_mw=p_mw, q_mvar=q_mvar, name="DER")
    pp.runpp(net, numba=False)
    vm = net.res_bus.vm_pu.to_numpy()
    loss = net.res_line.pl_mw.sum()
    return vm, loss


def main():
    base, base_loss = solve()
    weak = int(np.argmin(base))  # 0-based index, bus number = weak + 1
    print(f"Base case: weakest bus {weak + 1}, V = {base[weak]:.4f} pu, losses = {base_loss * 1000:.1f} kW")

    B18, B33 = 17, 32  # 0-based indices of buses 18 and 33 (ends of the two weak laterals)
    cases = [("Base case", ()),
             ("1 DER: 1.0 MW at bus 18", ((B18, 1.0, 0.0),)),
             ("2 DERs: 0.6 MW at buses 18 and 33", ((B18, 0.6, 0.0), (B33, 0.6, 0.0))),
             ("2 DERs + reactive support (0.2 / 0.3 Mvar)", ((B18, 0.5, 0.2), (B33, 0.5, 0.3)))]
    results = []
    print(f"{'Case':44s} {'Vmin (pu)':>10s} {'at bus':>7s} {'Losses (kW)':>12s}")
    for name, ders in cases:
        vm, loss = solve(ders)
        results.append((name, vm, loss))
        print(f"{name:44s} {vm.min():10.4f} {int(np.argmin(vm)) + 1:7d} {loss * 1000:12.1f}")

    # Figure 1: voltage profile
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=150)
    x = np.arange(1, 34)
    styles = [(GREY, "-"), (TEAL, "--"), (NAVY, "-"), ("#b07a2a", ":")]
    for (name, vm, _), (c, ls) in zip(results, styles):
        ax.plot(x, vm, ls, color=c, lw=1.6, marker="o", ms=2.5, label=name)
    ax.axhline(0.95, color="#b54147", lw=0.9, ls="-.", label="0.95 pu limit")
    ax.set_xlabel("Bus number")
    ax.set_ylabel("Voltage magnitude (pu)")
    ax.set_title("IEEE 33-bus feeder: voltage profile with converter-interfaced DERs", fontsize=10)
    ax.set_xlim(1, 33)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(IMG / "ieee33_voltage_profile.png")

    # Figure 2: minimum voltage versus DER size
    sizes = np.linspace(0, 1.5, 16)
    one = [solve(((B18, 2 * p, 0.0),))[0].min() for p in sizes]
    two = [solve(((B18, p, 0.0), (B33, p, 0.0)))[0].min() for p in sizes]
    fig, ax = plt.subplots(figsize=(5.6, 3.3), dpi=150)
    ax.plot(2 * sizes, one, color=GREY, lw=1.8, marker="o", ms=3, label="1 DER at bus 18")
    ax.plot(2 * sizes, two, color=NAVY, lw=1.8, marker="s", ms=3, label="2 DERs at buses 18 and 33")
    ax.axhline(0.95, color="#b54147", lw=0.9, ls="-.")
    ax.legend(fontsize=7, frameon=False)
    ax.set_xlabel("Total DER active power (MW, unity power factor)")
    ax.set_ylabel("Minimum bus voltage (pu)")
    ax.set_title("Weakest-bus voltage versus DER size", fontsize=10)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(IMG / "ieee33_vmin_vs_der.png")
    print(f"Figures saved to {IMG}")


if __name__ == "__main__":
    main()
