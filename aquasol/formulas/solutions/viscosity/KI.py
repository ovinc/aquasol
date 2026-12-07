"""Gathers the formulas for the viscosity of KI solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_KI_Laliberte(Viscosity_Laliberte_Base):
    solute = "KI"
    default = True
    coeffs = (
        2.98583852051338,
        2.37765263680441,
        0.49977486681403,
        0.00934248088339622,
        1.70893863931587,
        -0.00165048180254392,
    )
    temperature_range = (5, 95)
    concentration_range = (0, 0.6274217585693)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_KI = (
    Viscosity_KI_Laliberte,
)
