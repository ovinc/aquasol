"""Gathers the formulas for the viscosity of KNO3 solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_KNO3_Laliberte(Viscosity_Laliberte_Base):
    solute = "KNO3"
    default = True
    coeffs = (
        12.2187821226243,
        0.21780970814692588,
        -4.08235067923183,
        0.00107448213787828,
        757.655012948568,
        1.34568475185849,
    )
    temperature_range = (15, 60)
    concentration_range = (0, 0.494973578282202)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_KNO3 = (
    Viscosity_KNO3_Laliberte,
)
