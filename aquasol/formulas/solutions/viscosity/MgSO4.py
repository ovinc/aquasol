"""Gathers the formulas for the viscosity of MgSO4 solutions.

Sources
-------
--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_MgSO4_Laliberte(Viscosity_Laliberte_Base):
    solute = "MgSO4"
    default = True
    coeffs = (
        75.332237160797,
        2.22798929550577,
        6.58441504882381,
        0.00784500761585228,
        1650.84454992458,
        5.48823459576185,
    )
    temperature_range = (15, 150)
    concentration_range = (0, 0.300789833068848)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_MgSO4 = (
    Viscosity_MgSO4_Laliberte,
)
