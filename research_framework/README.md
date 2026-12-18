# Naval Predictive Maintenance Research Framework — M3.2

This bundle contains the M3.1 provisional parameter configuration and the M3.2 parameter/provenance validation layer. It does not implement propulsion physics or an ODE solver. All configuration values are provisional assumptions unless explicitly documented otherwise.

## Test locally

```powershell
py -m pip install -e .[dev]
py -m pytest tests/m3 -q
```
