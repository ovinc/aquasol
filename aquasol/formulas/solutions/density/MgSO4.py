"""Gathers the formulas for the density of MgSO4 solutions.

Sources
-------
- Laliberté, M. A
  Model for Calculating the Heat Capacity of Aqueous Solutions,
  with Updated Density and Viscosity Data.
  J. Chem. Eng. Data 54, 1725-1760 (2009).
  doi:10.1021/je8008123
"""

from ..laliberte import Density_Laliberte_Base


class Density_MgSO4_Laliberte(Density_Laliberte_Base):
    solute = "MgSO4"
    default = True
    coeffs = (
        98.1201663080777,
        59.265764731786,
        -0.0303404982114453,
        0.000503619228557116,
        1763.7594229147,
    )
    temperature_range = (0, 125)
    concentration_range = (0, 0.268169549776151)


# ========================== WRAP-UP OF FORMULAS =============================

Density_MgSO4_Formulas = (
    Density_MgSO4_Laliberte,
)
