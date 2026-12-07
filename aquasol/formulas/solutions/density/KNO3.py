"""Gathers the formulas for the density of KNO3 solutions.

Sources
-------
- Laliberté, M. A
  Model for Calculating the Heat Capacity of Aqueous Solutions,
  with Updated Density and Viscosity Data.
  J. Chem. Eng. Data 54, 1725-1760 (2009).
  doi:10.1021/je8008123
"""

from ..laliberte import Density_Laliberte_Base


class Density_KNO3_Laliberte(Density_Laliberte_Base):
    solute = "KNO3"
    default = True
    coeffs = (
        1.49068709973892,
        6.67292354651383,
        1.4715074946091065,
        0.0155872679453073,
        2539.22687484937,
    )
    temperature_range = (5, 95)
    concentration_range = (0, 0.283965696256165)


# ========================== WRAP-UP OF FORMULAS =============================

Density_KNO3_Formulas = (
    Density_KNO3_Laliberte,
)
