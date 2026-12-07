"""Gathers the formulas for the viscosity of NaCl solutions.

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

from .maoduan import Viscosity_MaoDuan_NaCl_Base
from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_NaCl_MaoDuan(Viscosity_MaoDuan_NaCl_Base):
    """Already defined in maoduan module"""

    default = True


class Viscosity_NaCl_Laliberte(Viscosity_Laliberte_Base):
    solute = "NaCl"
    coeffs = (
        16.221788633396,
        1.32293086770011,
        1.48485985010431,
        0.00746912559657377,
        30.7802007540575,
        2.05826852322558,
    )
    temperature_range = (5, 154)
    concentration_range = (0, 0.264456748962402)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_NaCl = (
    Viscosity_NaCl_MaoDuan,
    Viscosity_NaCl_Laliberte,
)
