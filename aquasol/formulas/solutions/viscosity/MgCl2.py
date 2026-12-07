"""Gathers the formulas for the viscosity of MgCl2 solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_MgCl2_Laliberte(Viscosity_Laliberte_Base):
    solute = "MgCl2"
    default = True
    coeffs = (
        35.3996277859551,
        2.73271428999181,
        3.92973827879435,
        0.0204320817584697,
        -1.11964615409186,
        0.14494238171532,
    )
    temperature_range = (15, 70)
    concentration_range = (0, 0.385555624414288)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_MgCl2 = (
    Viscosity_MgCl2_Laliberte,
)
