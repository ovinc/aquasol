"""Gathers the formulas for the viscosity of LiCl solutions.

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

from .maoduan import Viscosity_MaoDuan_LiCl_Base
from ..laliberte import Viscosity_Laliberte_Base


class Viscosity_LiCl_MaoDuan(Viscosity_MaoDuan_LiCl_Base):
    """Already defined in maoduan module"""
    default = True


class Viscosity_LiCl_Laliberte(Viscosity_Laliberte_Base):
    solute = "LiCl"
    coeffs = (
        18.6178234588751,
        0.773036318483134,
        2.15660166137342,
        0.00435445218019151,
        1023.45333257758,
        2.38089336779273,
    )
    temperature_range = (-5, 100)
    concentration_range = (0, 0.46)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_LiCl = (
    Viscosity_LiCl_MaoDuan,
    Viscosity_LiCl_Laliberte,
)
