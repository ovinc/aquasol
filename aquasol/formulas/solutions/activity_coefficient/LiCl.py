"""Gathers the formulas for the activity coefficients of LiCl solutions.

Sources
-------

Pitzer, K. S. & Mayorga, G.
Thermodynamics of electrolytes. II.
Activity and osmotic coefficients for strong electrolytes with one or both
ions univalent.
J. Phys. Chem. 77, 2300-2308
(1973)

Lassin, A., Christov, C., André, L. & Azaroual, M.
A thermodynamic model of aqueous electrolyte solution behavior and
solid-liquid equilibrium in the Li-H-Na-K-Cl-OH-H2O system to very high
concentrations (40 molal) and from 0 to 250 °C.
American Journal of Science 315, 204-256
(2015)
"""

import numpy as np

from ....sources import LASSIN
from ....format import make_array_method
from ...general import SolutionFormula
from ..lassin import alpha_assoc, ln_gamma_pm
from .pitzer import ActivityCoefficient_LiCl_Pitzer_Base


class ActivityCoefficient_LiCl_Pitzer(ActivityCoefficient_LiCl_Pitzer_Base):
    """Already defined in pitzer module"""

    # not default anymore, Lassin below is


class ActivityCoefficient_LiCl_Lassin(SolutionFormula):
    """BRGM Pitzer model (Lassin et al. 2015), model 2 with LiCl0(aq).
    Recommended; valid 0-250 C and 0-40 mol/kg.

    Stoichiometric mean ionic activity coefficient:
    gamma_pm_stoich = alpha * gamma_pm(I = alpha*m), from eqs. (1)-(2)
    (Table 2 model 2, lambda = zeta = 0) and eq. (6) (Table 3) for alpha,
    so that a(LiCl) = (gamma_pm_stoich * m)^2. Matches Table 6 model 2
    (gamma^s = 54.41 at 298.15 K).
    """

    source = LASSIN
    solute = "LiCl"
    temperature_unit = "C"
    concentration_unit = "m"

    with_water_reference = False

    default = True
    temperature_range = (0, 250)  # C
    concentration_range = (0, 40)  # mol/kg

    @make_array_method
    def calculate(self, m, T):
        """gamma_pm_stoich = alpha * gamma_pm(I = alpha*m); -> 1 at infinite
        dilution. m in mol/kg, T in C."""
        Tk = T + 273.15
        a = alpha_assoc(m, Tk)
        return a * np.exp(ln_gamma_pm(a * m, Tk))


# ========================== WRAP-UP OF FORMULAS =============================

ActivityCoefficientFormulas_LiCl = (
    ActivityCoefficient_LiCl_Pitzer,
    ActivityCoefficient_LiCl_Lassin,
)
