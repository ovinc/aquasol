"""Gathers the formulas for the viscosity of CaCl2 solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_CaCl2_Laliberte(Viscosity_Laliberte_Base):
    solute = "CaCl2"
    default = True
    coeffs = (
        32.0143699446531,
        0.788104085857794,
        -1.14120453890547,
        0.00270010693201763,
        776516.746907194,
        5.83888130672249,
    )
    temperature_range = (0, 100)
    concentration_range = (0, 0.5132)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_CaCl2 = (
    Viscosity_CaCl2_Laliberte,
)
