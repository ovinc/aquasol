"""Water activity of LiCl(aq) from the BRGM Pitzer models (Lassin et al. 2015).

Source
------
- Lassin, A., Christov, C., André, L. & Azaroual, M. American Journal of
  Science 315, 204-256 (2015). https://doi.org/10.2475/03.2015.02

Equation references
-------------------
- Osmotic coefficient phi: eqs. (1)-(2), Table 2 (model 1: alpha1 = 2,
  alpha2 = 1, footnote b; model 2 includes LiCl0(aq), lambda = zeta = 0).
- Water activity: ln a_w = -nu*m*Mw*phi with nu = 2 (defining relation used
  for the DRH values of Table 6).
- Temperature dependence of interaction parameters: eq. (7).
"""

from ....sources import LASSIN
from ....format import make_array_method
from ...general import SolutionFormula
from ..lassin import aw_model1, aw_model2


class WaterActivity_LiCl_BRGM_Base(SolutionFormula):
    source = LASSIN
    solute = "LiCl"
    temperature_unit = "C"
    concentration_unit = "m"


class WaterActivity_LiCl_BRGM_Model1(WaterActivity_LiCl_BRGM_Base):
    """Fully dissociated 4-parameter Pitzer (Table 2 model 1, alpha2 = 1).
    Validity limited to T < 485 K and m < 37 mol/kg (paper conclusion)."""

    temperature_range = (0, 220)  # C, Table 2 model 1 parameterization range
    concentration_range = (0, 37)  # mol/kg (paper: fails above 37 M)

    @make_array_method
    def calculate(self, m, T):
        return aw_model1(m, T + 273.15)


class WaterActivity_LiCl_BRGM_Model2(WaterActivity_LiCl_BRGM_Base):
    """3 Pitzer parameters + LiCl0(aq) association (Table 2/3 model 2). Recommended."""

    temperature_range = (0, 250)  # C, Table 2 model 2 parameterization range
    concentration_range = (0, 40)  # mol/kg, up to and beyond saturation

    @make_array_method
    def calculate(self, m, T):
        return aw_model2(m, T + 273.15)
