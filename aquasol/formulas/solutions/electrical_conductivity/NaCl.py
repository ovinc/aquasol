"""Electrical conductivity of aqueous NaCl solutions

Sources
-------
--- Wadsworth, J. C. The Statistical Description of Precision Conductivity Data
    for Aqueous Sodium Chloride. J. Solution Chem. 41, 715-729 (2012).
    DOI 10.1007/s10953-012-9823-6
"""

import numpy as np

from ....sources import WADSWORTH
from ...general import SolutionFormula


class ElectricalConductivity_NaCl_Wadsworth(SolutionFormula):
    """Wadsworth (2012) model for NaCl conductivity in water."""

    source = WADSWORTH
    solute = "NaCl"

    temperature_unit = "C"
    temperature_range = (0, 50)

    concentration_unit = "c"
    concentration_range = (0.0, 5400)

    default = True
    with_water_reference = False

    # Table 2: each coefficient = a0 + a1*t + a2*t**2 + a3*t**3,  t in °C
    # Order: Lambda0, S, E, J1, J2, J3, J4, J5, J6
    _coeff_poly = {
        "Lambda0": (66591.0, 2172.2, 9.1584, 0.0),
        "S": (37515.0, 3471.9, -69.11, 1.0777),   # CORRECTED SIGNS COMPARED TO PRINTED PAPER
        "E": (0.0, 0.0, -23.47, 0.0),
        "J1": (46091.0, 8760.0, -352.06, 3.8403),
        "J2": (-77300.0, -10646.0, 481.02, -4.9759),
        "J3": (98097.0, 5539.6, -242.12, 2.6452),
        "J4": (-68419.0, -1014.3, 43.97, -0.4871),
        "J5": (22654.0, 0.0, 0.0, 0.0),
        "J6": (-2799.6, 0.0, 0.0, 0.0),
    }

    def _coeffs(self, T):
        """Return dict of coefficients at temperature T (celsius)."""
        return {
            k: a0 + a1 * T + a2 * T**2 + a3 * T**3
            for k, (a0, a1, a2, a3) in self._coeff_poly.items()
        }

    def calculate(self, c, T):
        """c: molarity (mol/m^3), T: temperature (C). Returns kappa in S/m."""
        c = np.asarray(c, dtype=float) / 1e3  # convert to mol/L
        co = self._coeffs(T)
        with np.errstate(divide="ignore", invalid="ignore"):
            log_c = np.where(c > 0, np.log(c), 0.0)
        kappa_uScm = (
            co["Lambda0"] * c
            - co["S"] * c**1.5
            + co["E"] * c**2 * log_c
            + co["J1"] * c**2
            + co["J2"] * c**2.5
            + co["J3"] * c**3
            + co["J4"] * c**3.5
            + co["J5"] * c**4
            + co["J6"] * c**4.5
        )
        return np.maximum(kappa_uScm, 0.0) * 1e-4  # uS/cm -> S/m


# =========================== Wrap-up of formulas ============================


ElectricalConductivity_NaCl_Formulas = (
    ElectricalConductivity_NaCl_Wadsworth,
)
