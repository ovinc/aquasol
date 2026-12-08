"""Gathers the formulas for the density of CaCl2 solutions.

Note
----
When adding source, make sure to make a function that has two parameters:
- w (weight fraction), range 0-1 or other concentration quantity
- T (temperature), in K
and returns two parameters:
- rho0, density of pure water in kg / m^3
- rho, density of solution in kg / m^3
Also, add the name of the function to the formulas dictionary at the end of the
file.

Sources
-------
- Al Ghafri et al., Densities of Aqueous MgCl2(aq), CaCl2 (aq), CaCl2(aq),
NaCl(aq), KCl(aq), AlCl3(aq), and (0.964 NaCl + 0.136 KCl)(aq) at
Temperatures Between (283 and 472) K, Pressures up to 68.5 MPa, and
Molalities up to 6 mol·kg -1.
Journal of Chemical & Engineering Data 57, 1288-1304 (2012).

- Conde, M. R., Properties of aqueous solutions of lithium and calcium
chlorides: formulations for use in air conditioning equipment design.
International Journal of Thermal Sciences 43, 367-382 (2004).

- Krumgalz, B. S., Pogorelsky, R. & Pitzer, K. S.
  Volumetric Properties of Single Aqueous Electrolytes from Zero to Saturation
  Concentration at 298.15 °K Represented by Pitzer's Ion-Interaction Equations.
  Journal of Physical and Chemical Reference Data 25, 663-689 (1996).

- Laliberté, M. A
  Model for Calculating the Heat Capacity of Aqueous Solutions,
  with Updated Density and Viscosity Data.
  J. Chem. Eng. Data 54, 1725-1760 (2009).
  doi:10.1021/je8008123
"""

from ....sources import CONDE
from ...general import SolutionFormula
from ...water.density_atm import DensityAtm_IAPWS

from .misc import relative_rho_conde
from .al_ghafri import Density_CaCl2_AlGhafri_Base
from .krumgalz import Density_CaCl2_Krumgalz_Base
from ..laliberte import Density_Laliberte_Base


class Density_CaCl2_Conde(SolutionFormula):
    source = CONDE
    solute = "CaCl2"

    temperature_unit = "K"
    temperature_range = (273.15, 373.15)

    concentration_unit = "r"
    concentration_range = (0, 1.5)

    default = True
    with_water_reference = True

    coeffs = 1, 0.836014, -0.436300, 0.105642

    def calculate(self, z, T):
        d = relative_rho_conde(z, self.coeffs)
        density_atm = DensityAtm_IAPWS()
        rho0 = density_atm.calculate(T=T)
        return rho0, rho0 * d


class Density_CaCl2_AlGhafri(Density_CaCl2_AlGhafri_Base):
    """Already defined in Al Ghafri module"""

    default = True


class Density_CaCl2_Krumgalz(Density_CaCl2_Krumgalz_Base):
    """Already defined in Krumgalz module and not default here"""

    pass


class Density_CaCl2_Laliberte(Density_Laliberte_Base):
    solute = "CaCl2"
    coeffs = (
        -9.72893747074295,
        14.7005352975276,
        4.19033341468332,
        0.0397403624277021,
        2708.12778894614,
    )
    temperature_range = (15, 126.7)
    concentration_range = (0, 0.5132)


# ========================== WRAP-UP OF FORMULAS =============================

Density_CaCl2_Formulas = (
    Density_CaCl2_Conde,
    Density_CaCl2_AlGhafri,
    Density_CaCl2_Krumgalz,
    Density_CaCl2_Laliberte,
)
