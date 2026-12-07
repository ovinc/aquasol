"""Gathers the formulas for the viscosity of KCl solutions.

Sources
-------
--- Mao, S. & Duan, Z.
    The Viscosity of Aqueous Alkali-Chloride Solutions up to 623 K, 1,000 bar,
    and High Ionic Strength.
    Int J Thermophys 30, 1510-1523 (2009).

--- Laliberté, M. A
    Model for Calculating the Heat Capacity of Aqueous Solutions,
    with Updated Density and Viscosity Data.
    J. Chem. Eng. Data 54, 1725-1760 (2009).
    doi:10.1021/je8008123
"""

from .maoduan import Viscosity_MaoDuan_KCl_Base
from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_KCl_MaoDuan(Viscosity_MaoDuan_KCl_Base):
    """Already defined in maoduan module"""

    default = True


class Viscosity_KCl_Laliberte(Viscosity_Laliberte_Base):
    solute = "KCl"
    coeffs = (
        6.48805967116487,
        1.31753131265255,
        -0.777820552977139,
        0.0927156022360008,
        -1.30020256174307,
        2.08120731758225,
    )
    temperature_range = (5, 150)
    concentration_range = (0, 0.305566941364246)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_KCl = (
    Viscosity_KCl_MaoDuan,
    Viscosity_KCl_Laliberte,
)
