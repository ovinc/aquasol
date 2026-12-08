"""
Gathers the formulas for the water activity of glycerol-water solutions.

Sources
-------

--- Zhang, L., Grace, P. M. & Sun, D.-W.
    An accurate water activity model for glycerol solutions and its
    implementation on moisture sorption isotherm determination.
    Drying Technology 40, 2404-2413 (2022).

--- Marcolli, C. and Peter, T.
    Water activity in polyol/water systems: new UNIFAC parameterization.
    Atmos. Chem. Phys. 5, 1545-1555 (2005).
    doi:10.5194/acp-5-1545-2005
"""

from ....sources import ZHANG, MARCOLLI
from ....format import make_array_method
from ...general import SolutionFormula

from .zhang import water_activity_glycerol
from .marcolli import water_activity_marcolli


# ============================== Zhang formula ===============================


class WaterActivity_Glycerol_Zhang(SolutionFormula):
    source = ZHANG
    solute = "glycerol"

    temperature_unit = "K"
    temperature_range = (273.15, 373.15)

    concentration_unit = "x"
    concentration_range = (0, 97.5e-2)

    default = True

    def calculate(self, x, T):
        return water_activity_glycerol(x, T)


# ============================= Marcolli formula =============================


class WaterActivity_Glycerol_Marcolli(SolutionFormula):
    source = MARCOLLI
    solute = "glycerol"

    temperature_unit = "C"
    # Temperature validity: the a_w measurements behind paper Table 3 were
    # taken at 298 K with an instrument stable from 15-40 degC, but the paper
    # also plots UNIFAC predictions at 25 and 100 degC, and the interaction
    # parameters a_mn were fitted on alcohol/water VLE data spanning
    # 20-140 degC (paper Table 4). Since psi_mn = exp(-a_mn/T) is defined for
    # any T, the formula extrapolates smoothly; (0, 100) degC is therefore a
    # safe declared range, with best confidence around 25 degC.
    temperature_range = (0, 100)

    concentration_unit = "w"
    concentration_range = (0, 1)

    @make_array_method
    def calculate(self, w, T):
        """Water activity from Marcolli & Peter (2005) UNIFAC (eqs. 2-9)."""
        return water_activity_marcolli(w, T)


# =========================== Wrap-up of formulas ============================

WaterActivityFormulas_Glycerol = (
    WaterActivity_Glycerol_Zhang,
    WaterActivity_Glycerol_Marcolli,
)
