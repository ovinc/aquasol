"""Gathers the formulas for the viscosity of AlCl3 solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_AlCl3_Laliberte(Viscosity_Laliberte_Base):
    solute = "AlCl3"
    default = True
    coeffs = (
        -8335.51710767231,
        4823.66130125047,
        18.2903961585597,
        0.00837125445019256,
        19265.1149459679,
        0.370581443374904,
    )
    temperature_range = (25, 25)
    concentration_range = (0, 0.0361)
    # NB: viscosity correlation valid only at 25 °C and w <= 0.0361


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_AlCl3 = (
    Viscosity_AlCl3_Laliberte,
)
