"""Tests for the Laliberté (2009) density and viscosity correlations.

Reference values computed from the correlation itself with IAPWS water
properties at 25 °C (rho_w = 997.05 kg/m^3, eta_w = 8.903e-4 Pa.s); they
also match aquasol's existing reference values from other sources.

The SI tabulated values are the "Calculated values" rows of the
_PropertiesAqueousSolution.xls spreadsheet (Supporting Information of
Laliberte, J. Chem. Eng. Data 2009, 54, 1725-1760, doi:10.1021/je8008123):
density at (w=0.1, 25 °C) and (w=0.2, 100 °C) in kg/m^3, and viscosity at
the same points as absolute viscosity in mPa.s.
"""

import numpy as np

from aquasol.solutions import density, viscosity


# ============================== Density =====================================


def test_density_Laliberte_w01_25C():
    """Density at w = 0.1, 25 °C (kg/m^3), Laliberté source."""
    refs = {
        'NaCl': 1069, 'KCl': 1062, 'KI': 1075,
        'MgCl2': 1082, 'CaCl2': 1082, 'LiCl': 1055, 'Na2SO4': 1089,
    }
    for solute, ref in refs.items():
        rho = density(solute, w=0.1, T=25, source='Laliberte')
        assert round(rho) == ref, (solute, rho)


def test_density_Laliberte_water_limit():
    """At w = 0 the solution density must equal that of pure water."""
    rho = density('NaCl', w=0, T=25, source='Laliberte')
    assert abs(rho - 997.05) < 0.5


def test_density_Laliberte_temperature():
    """Density decreases with T; NaCl w=0.1: 1076 at 0 °C, 1058 at 50 °C.

    Values use the temperature-dependent water density
    (Kell eq. 2 / IAPWS: rho_w = 999.84 kg/m^3 at 0 °C, 988.04 at 50 °C),
    not a constant rho_w = 997.05.
    """
    r0 = density('NaCl', w=0.1, T=0, source='Laliberte')
    r50 = density('NaCl', w=0.1, T=50, source='Laliberte')
    assert round(r0) == 1076
    assert round(r50) == 1058
    assert r50 < r0


def test_density_Laliberte_arrays():
    rho = density('NaCl', w=[0.05, 0.1, 0.2], T=25, source='Laliberte')
    assert len(rho) == 3
    assert np.all(np.diff(rho) > 0)  # density increases with w


# ============================== Viscosity ===================================


def test_viscosity_Laliberte_25C():
    """Viscosity at 25 °C (Pa.s), Laliberté source."""
    assert round(viscosity('NaCl', w=0.25, source='Laliberte') * 1e3, 1) == 1.7
    assert round(viscosity('LiCl', w=0.40, source='Laliberte') * 1e3) == 8
    assert round(viscosity('KCl', w=0.10, source='Laliberte') * 1e3, 2) == 0.89
    assert round(viscosity('CaCl2', w=0.20, source='Laliberte') * 1e3, 2) == 1.72


def test_viscosity_Laliberte_water_limit():
    """At w = 0 the viscosity equals that of pure water (relative = 1)."""
    nu = viscosity('NaCl', w=0, T=25, source='Laliberte')
    assert abs(nu - 8.903e-4) < 1e-6
    nu_rel = viscosity('NaCl', w=0, T=25, source='Laliberte', relative=True)
    assert nu_rel == 1.0


def test_viscosity_Laliberte_relative():
    """relative=True gives eta/eta_w: NaCl w=0.25 -> ~1.88."""
    r = viscosity('NaCl', w=0.25, T=25, source='Laliberte', relative=True)
    assert round(r, 2) == 1.88


def test_viscosity_Laliberte_increases_with_w_and_decreases_with_T():
    nus = viscosity('LiCl', w=[0.1, 0.2, 0.3], T=25, source='Laliberte')
    assert np.all(np.diff(nus) > 0)
    nu_hot = viscosity('LiCl', w=0.3, T=60, source='Laliberte')
    assert nu_hot < nus[2]


# ================= SI tabulated calculated values ==========================
# From _PropertiesAqueousSolution.xls (SI of Laliberte 2009), "Calculated
# values" rows: density [kg/m^3] at (w=0.1, T=25 °C) and (w=0.2, T=100 °C);
# viscosity [mPa.s] at the same two points (absolute, not relative).

SI_DENSITY = {  # solute: (rho @ w=0.1,25C ; rho @ w=0.2,100C)
    'LiCl':   (1054.5881, 1074.0811),
    'NaCl':   (1068.9098, 1102.8984),
    'KCl':    (1061.6356, 1090.0920),
    'KI':     (1074.5912, 1116.2590),
    'KNO3':   (1060.7210, 1084.3280),
    'K2SO4':  (1079.3392, 1129.5571),
    'MgCl2':  (1081.6200, 1140.9634),
    'MgSO4':  (1101.9009, 1173.6390),
    'CaCl2':  (1081.5434, 1131.1092),
    'AlCl3':  (1087.6055, 1094.4362),
    'Na2SO4': (1089.2959, 1146.0799),
}

SI_VISCOSITY = {  # solute: (eta [mPa.s] @ w=0.1,25C ; @ w=0.2,100C)
    'LiCl':   (1.229928, 0.5531388),
    'NaCl':   (1.063495, 0.4625301),
    'KCl':    (0.8890001, 0.3670718),
    'KI':     (0.8495248, 0.3157525),
    'KNO3':   (0.8713608, 0.3362725),
    'K2SO4':  (1.013402, 0.4324688),
    'MgCl2':  (1.379400, 0.7488988),
    'MgSO4':  (1.620103, 0.9205801),
    'CaCl2':  (1.223237, 0.5437310),
    'AlCl3':  (1.659476, 0.4171551),
    'Na2SO4': (1.243881, 0.5548099),
}


def test_density_Laliberte_SI_tabulated_values():
    """Density must reproduce the SI spreadsheet's calculated values."""
    for solute, (r1, r2) in SI_DENSITY.items():
        rho1 = density(solute, w=0.1, T=25, source='Laliberte')
        rho2 = density(solute, w=0.2, T=100, source='Laliberte')
        assert abs(rho1 - r1) < 0.05, (solute, rho1, r1)
        assert abs(rho2 - r2) < 0.05, (solute, rho2, r2)


def test_viscosity_Laliberte_SI_tabulated_values():
    """Absolute viscosity [mPa.s] must reproduce the SI spreadsheet's
    calculated values at (w=0.1, 25 °C) and (w=0.2, 100 °C)."""
    for solute, (e1, e2) in SI_VISCOSITY.items():
        v1 = viscosity(solute, w=0.1, T=25, source='Laliberte') * 1e3  # Pa.s -> mPa.s
        v2 = viscosity(solute, w=0.2, T=100, source='Laliberte') * 1e3
        assert abs(v1 - e1) < 0.01, (solute, v1, e1)
        assert abs(v2 - e2) < 0.01, (solute, v2, e2)  # ~1% at 100 °C: water visc. corr.
