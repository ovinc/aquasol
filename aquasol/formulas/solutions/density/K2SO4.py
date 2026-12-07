"""Gathers the formulas for the density of K2SO4 solutions.

Sources
-------
- Laliberté, M. A
  Model for Calculating the Heat Capacity of Aqueous Solutions,
  with Updated Density and Viscosity Data.
  J. Chem. Eng. Data 54, 1725-1760 (2009).
  doi:10.1021/je8008123
"""

from ..laliberte import Density_Laliberte_Base


class Density_K2SO4_Laliberte(Density_Laliberte_Base):
    solute = "K2SO4"
    default = True
    coeffs = (
        7.10599369467468e-06,
        4.6555866279207e-05,
        0.349566841181191,
        0.00751053641501126,
        4200.09377806549,
    )
    temperature_range = (0, 98.67)
    concentration_range = (0, 0.1515)


# ========================== WRAP-UP OF FORMULAS =============================

Density_K2SO4_Formulas = (
    Density_K2SO4_Laliberte,
)
