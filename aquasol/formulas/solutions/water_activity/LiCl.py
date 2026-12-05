"""Gathers the formulas for the activity of LiCl solutions.

Sources
-------
- Conde, M. R., Properties of aqueous solutions of lithium and calcium
  chlorides: formulations for use in air conditioning equipment design.
  International Journal of Thermal Sciences 43, 367-382 (2004).

- Pitzer, K. S. & Mayorga, G.
  Thermodynamics of electrolytes. II.
  Activity and osmotic coefficients for strong electrolytes with one or both
  ions univalent.
  J. Phys. Chem. 77, 2300-2308
  (1973)

- Lassin, A., Christov, C., André, L. & Azaroual, M. A thermodynamic model of
  aqueous electrolyte solution behavior and solid-liquid equilibrium in the
  Li-H-Na-K-Cl-OH-H2O system to very high concentrations (40 molal) and from
  0 to 250 °C. American Journal of Science 315, 204-256 (2015).
  https://doi.org/10.2475/03.2015.02
"""

# TODO: add Gibbard 1973 ?

from .conde import WaterActivity_LiCl_Conde_Base
from .patil import WaterActivity_LiCl_Patil_Base
from .pitzer import WaterActivity_LiCl_Pitzer_Base
from .lassin import WaterActivity_LiCl_BRGM_Model1, WaterActivity_LiCl_BRGM_Model2


class WaterActivity_LiCl_Conde(WaterActivity_LiCl_Conde_Base):
    """Conde 2004; polynomial in mass fraction, inaccurate below ~1 mol/kg
    (a_w does not tend to 1 as w -> 0)."""

    pass


class WaterActivity_LiCl_Patil(WaterActivity_LiCl_Patil_Base):
    """Already defined in patil module"""

    pass


class WaterActivity_LiCl_Pitzer(WaterActivity_LiCl_Pitzer_Base):
    """Already defined in pitzer module"""

    pass


class WaterActivity_LiCl_BRGM_Model2(WaterActivity_LiCl_BRGM_Model2):
    """Lassin et al. 2015 model 2 (Pitzer + LiCl0(aq) association):
    valid 0-250 C, 0-40 mol/kg, exact Raoult limit at dilution,
    anchored at saturation (a_w ~ 0.11 at 25 C)."""

    default = True


class WaterActivity_LiCl_BRGM_Model1(WaterActivity_LiCl_BRGM_Model1):
    """Lassin et al. 2015 model 1 (4-parameter Pitzer): valid 0-220 C, < 37 mol/kg."""

    default = False


# ========================== WRAP-UP OF FORMULAS =============================

WaterActivityFormulas_LiCl = (
    WaterActivity_LiCl_Conde,
    WaterActivity_LiCl_Patil,
    WaterActivity_LiCl_Pitzer,
    WaterActivity_LiCl_BRGM_Model1,
    WaterActivity_LiCl_BRGM_Model2,
)
