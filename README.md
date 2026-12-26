# Doha Kamal Idris: portfolio and open demos

Power and control engineer: converter control, grid integration, real-time simulation and HIL testing. PhD candidate, Technical University of Cluj-Napoca.

Website: `docs/index.html` (published with GitHub Pages from the `docs/` folder).

## Demos

| Demo | What it shows | Run |
|---|---|---|
| `demos/ieee33_voltage_support.py` | IEEE 33-bus load flow (pandapower): base weakest-bus voltage 0.913 pu; converter-interfaced DERs at the ends of both weak laterals lift every bus above 0.95 pu | `python demos/ieee33_voltage_support.py` |
| `demos/pv_mppt_comparison.py` | Single-diode PV model; perturb and observe versus incremental conductance under a cloud ramp, a step and sensor noise | `python demos/pv_mppt_comparison.py` |

Both scripts write their figures to `docs/img/`.

## Setup

```
python -m venv .venv
.venv\Scripts\activate        (Windows)   or   source .venv/bin/activate
pip install -r requirements.txt
```

## Notes

- The demos are simplified, self-contained re-implementations for illustration. They are not the project or thesis code, which belongs to the respective projects.
- Publications and full CV: see the website.

License: MIT
