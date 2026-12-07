"""Gathers the formulas for the density of AlCl3 solutions.

Sources
-------
- Laliberté, M. A
  Model for Calculating the Heat Capacity of Aqueous Solutions,
  with Updated Density and Viscosity Data.
  J. Chem. Eng. Data 54, 1725-1760 (2009).
  doi:10.1021/je8008123
"""

from ..laliberte import Density_Laliberte_Base


class Density_AlCl3_Laliberte(Density_Laliberte_Base):
    solute = "AlCl3"
    default = True
    coeffs = (
        -63.5506457736032,
        338.780498541295,
        0.162759786321933,
        0.0153181315946676,
        1539.83480739683,
    )
    temperature_range = (18, 25)
    concentration_range = (0, 0.193556191391696)


# ========================== WRAP-UP OF FORMULAS =============================

Density_AlCl3_Formulas = (
    Density_AlCl3_Laliberte,
)
