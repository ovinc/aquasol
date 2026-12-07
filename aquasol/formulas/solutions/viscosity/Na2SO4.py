"""Gathers the formulas for the viscosity of Na2SO4 solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_Na2SO4_Laliberte(Viscosity_Laliberte_Base):
    solute = "Na2SO4"
    default = True
    coeffs = (
        26.519030558821,
        1.57461388862123,
        3.496628456577781,
        0.0103879555384097,
        106.225284686677,
        2.97377111982723,
    )
    temperature_range = (15, 150)
    concentration_range = (0, 0.331293819357543)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_Na2SO4 = (
    Viscosity_Na2SO4_Laliberte,
)
