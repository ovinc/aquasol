"""Gathers the formulas for the viscosity of glycerol solutions.

Sources
-------
--- Takamura, K., Fischer, H. & Morrow, N. R.
    Physical properties of aqueous glycerol solutions.
    Journal of Petroleum Science and Engineering 98-99, 50-60 (2012).

--- Cheng, N.-S.
    Formula for the Viscosity of a Glycerol-Water Mixture.
    Ind. Eng. Chem. Res. 47, 3285-3288 (2008).
"""

import numpy as np

from ....sources import TAKAMURA, CHENG
from ...general import SolutionFormula
from ...water.viscosity_atm import ViscosityAtm_IAPWS


water_viscosity = ViscosityAtm_IAPWS()


# ============================ Takamura viscosity ============================


def k_zero(Tk):
    """Interaction coefficient (uses absolute temperature)"""
    return 4.74 - 0.012 * Tk


def viscosity_takamura(w, T):
    """Eq. (11) of Takamura et al.

    In the paper, Takamura et al. indicate that C is the volume fraction,
    but if one calculate the actual volume fraction it does not seem to work
    and if one puts weight fraction it works very well, so I have assumed
    that C = w.
    """
    Tk = T + 273.15
    mu0 = water_viscosity.calculate(T=Tk)
    k0 = k_zero(Tk)
    cm = 1.20
    x = w / cm
    y = k0 * cm
    a = (1 - x) / (1 - ((y - 1) * x))
    e = -2.5 * cm / (2 - y)
    mur = a**e
    return mu0, mu0 * mur


class Viscosity_Glycerol_Takamura(SolutionFormula):
    """Viscosity of glycerol from Takamura"""

    default = True
    with_water_reference = True

    source = TAKAMURA
    solute = "glycerol"

    temperature_unit = "C"
    temperature_range = (20, 80)

    concentration_unit = "w"
    concentration_range = (0, 1)

    def calculate(self, w, T):
        """Viscosity calculated from Takamura et al."""
        return viscosity_takamura(w=w, T=T)


# ============================= Cheng viscosity ==============================


def viscosity_cheng_water(T):
    """Dynamic viscosity of pure water from Cheng (2008), Eq. (21)

    Parameters
    ----------
    T : float
        temperature in °C

    Returns
    -------
    float
        viscosity in Pa.s
    """
    return 1e-3 * 1.790 * np.exp((-1230.0 - T) * T / (36100.0 + 360.0 * T))


def viscosity_cheng_glycerol(T):
    """Dynamic viscosity of pure glycerol from Cheng (2008), Eq. (22)

    Parameters
    ----------
    T : float
        temperature in °C

    Returns
    -------
    float
        viscosity in Pa.s
    """
    return 1e-3 * 12100.0 * np.exp((-1233.0 + T) * T / (9900.0 + 70.0 * T))


def viscosity_cheng_mixture(w, T):
    """Viscosity of a glycerol-water mixture from Cheng (2008), Eq. (14)

    Valid for glycerol mass fraction 0-100 % and 0-100 °C at atmospheric
    pressure. Reproduces the Segur & Oberstar (1951), Shankar & Kumar (1994)
    and Chenlo et al. (2004) databases with average errors of 1.3 %, 2.3 % and
    0.7 % respectively (max 3.5 %, 8.5 %, 2.2 %).

    Parameters
    ----------
    w : float
        glycerol mass fraction (0-1)
    T : float
        temperature in °C (0-100)

    Returns
    -------
    eta_w : float
        viscosity of pure water at T, in Pa.s
    eta : float
        viscosity of the mixture at (w, T), in Pa.s
    """
    a = 0.705 - 0.0017 * T
    b = (4.9 + 0.036 * T) * a**2.5
    alpha = 1.0 - w + (a * b * w * (1.0 - w)) / (a * w + b * (1.0 - w))
    eta_w = viscosity_cheng_water(T)
    eta_g = viscosity_cheng_glycerol(T)
    eta = eta_g * np.exp(alpha * np.log(eta_w / eta_g))
    return eta_w, eta


class Viscosity_Glycerol_Cheng(SolutionFormula):

    solute = "glycerol"
    source = CHENG
    temperature_unit = "C"
    temperature_range = (0, 100)
    concentration_unit = "w"
    concentration_range = (0, 1)
    with_water_reference = True

    def calculate(self, w, T):
        """Viscosity calculated from Cheng (2008)"""
        return viscosity_cheng_mixture(w, T)


# ========================== WRAP-UP OF FORMULAS =============================

ViscosityFormulas_Glycerol = (
    Viscosity_Glycerol_Takamura,
    Viscosity_Glycerol_Cheng,
)
