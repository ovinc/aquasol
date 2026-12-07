"""Gathers the formulas for the viscosity of K2SO4 solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_K2SO4_Laliberte(Viscosity_Laliberte_Base):
    solute = "K2SO4"
    default = True
    coeffs = (
        18.9683606630469,
        0.243208827264251,
        -3.21551610925377,
        0.000933793433022017,
        129432.401220951,
        2.391917653561232,
    )
    temperature_range = (0, 89.5)
    concentration_range = (0, 0.154676370891761)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_K2SO4 = (
    Viscosity_K2SO4_Laliberte,
)
