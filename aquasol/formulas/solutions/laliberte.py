"""Density and viscosity correlations from Laliberté

Reference
---------
Laliberté, M. A Model for Calculating the Heat Capacity of Aqueous Solutions,
with Updated Density and Viscosity Data.
J. Chem. Eng. Data 54, 1725-1760 (2009). doi:10.1021/je8008123

Covers the aquasol solutes with Laliberté (2009) parameters. LiBr is not
covered by Laliberté (2009) and NaNO3 coefficients are given only in the
Supporting Information, so neither is included here.

Many other solutes are available if needed, see paper.
"""

import numpy as np

from ...sources import LALIBERTE
from ..general import SolutionFormula


def water_density_laliberte(T):
    """Density of pure water [kg/m^3] from Laliberté (2009) eq. (2) (Kell 1975).

    Parameters
    ----------
    T : float
        Temperature in °C.
    """
    t = T
    return (
        (((((-2.8054253e-10 * t + 1.0556302e-7) * t - 4.6170461e-5) * t
            - 0.0079870401) * t + 16.945176) * t + 999.83952)
        / (1 + 0.01687985 * t)
    )


def water_viscosity_laliberte(T):
    """Viscosity of pure water [Pa.s] from Laliberté (2009) eq. (6).

    Parameters
    ----------
    T : float
        Temperature in °C.
    """
    t = T
    return 1e-3 * (t + 246.0) / ((0.05594 * t + 5.2842) * t + 137.37)  # mPa.s -> Pa.s


def viscosity_laliberte(w, T, coeffs):
    """Calculate viscosity from fitted data (Laliberté 2009 eqs. 5-7).

    Parameters
    ----------
    w : float
        Weight fraction of solute.
    T : float
        Temperature in °C.
    coeffs : iterable
        Coefficients v1, v2, v3, v4, v5, v6 = coeffs.
    """
    w = np.asarray(w, dtype=float)   # makes w**v6 a numpy op (0**neg -> inf, suppressed)
    v1, v2, v3, v4, v5, v6 = coeffs
    with np.errstate(divide="ignore", invalid="ignore"):
        eta_i = np.where(
            w > 0,
            1e-3 * np.exp((v1 * w**v2 + v3) / (v4 * T + 1.0)) / (v5 * w**v6 + 1.0),
            1.0,
        )  # Pa.s
    eta_w = water_viscosity_laliberte(T)
    return eta_w, eta_w ** (1 - w) * eta_i**w


def density_laliberte(w, T, coeffs):
    """Calculate density from fitted data (Laliberté 2009 eqs. 1-3).

    Parameters
    ----------
    w : float
        Weight fraction of solute.
    T : float
        Temperature in °C.
    coeffs : iterable
        Coefficients c0, c1, c2, c3, c4 = coeffs.
    """
    c0, c1, c2, c3, c4 = coeffs
    rho_i = (c0 * w + c1) * np.exp(1e-6 * (T + c4) ** 2) / (w + c2 + c3 * T)
    rho_w = water_density_laliberte(T)
    return rho_w, 1.0 / ((1 - w) / rho_w + w / rho_i)


class Formula_Laliberte_Base(SolutionFormula):
    solute = None  # Define in subclasses
    source = LALIBERTE
    temperature_unit = "C"
    temperature_range = None  # Define in subclasses
    concentration_unit = "w"
    concentration_range = None  # Define in subclasses
    with_water_reference = True
    coeffs = ()  # Define in subclasses


class Viscosity_Laliberte_Base(Formula_Laliberte_Base):
    def calculate(self, w, T):
        """Viscosity calculated from Laliberté"""
        return viscosity_laliberte(w, T, coeffs=self.coeffs)


class Density_Laliberte_Base(Formula_Laliberte_Base):
    def calculate(self, w, T):
        """Density calculated from Laliberté"""
        return density_laliberte(w, T, coeffs=self.coeffs)
