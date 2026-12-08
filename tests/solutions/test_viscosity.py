"""Tests for the aquasol.solutions module, viscosity formulas

Reference values for Cheng (2008) computed from eqs. (11)-(14), (21), (22)
of Ind. Eng. Chem. Res. 47, 3285-3288; they agree with literature values
(e.g. ~6.05 mPa.s for 50 wt% glycerol at 20 degC, ~1410 mPa.s for pure
glycerol at 20 degC) within the paper's stated accuracy (~1-2%).
"""

import numpy as np
from aquasol.solutions import viscosity


# ============================== Test defaults ===============================


def test_viscosity_NaCl():
    nu0 = viscosity("NaCl", w=0)
    nu1 = viscosity("NaCl", w=0.25)
    assert round(nu0 * 1e3, 2) == 0.89
    assert round(nu1 * 1e3, 1) == 1.7


def test_viscosity_KCl():
    nu = viscosity("KCl", m=4.5)
    assert round(nu * 1e3, 1) == 1.0


def test_viscosity_LiCl():
    nu = viscosity("LiCl", w=0.4)
    assert round(nu * 1e3) == 8


# ============================= Mao&Duan salts ===============================


MAO_DUAN_SOLUTES = ('NaCl', 'KCl', 'LiCl')


def test_viscosity_MaoDuan_water_limit():
    """At m = 0 the Mao & Duan formula gives the water value (relative = 1)."""
    for solute in MAO_DUAN_SOLUTES:
        rel = viscosity(solute, m=0, T=298.15, unit='K', source='Mao&Duan', relative=True)
        assert np.isclose(rel, 1.0), solute


def test_viscosity_MaoDuan_reference_and_monotonic():
    """Reference values at 25 degC (298.15 K) and monotonic increase with m."""
    refs = {'NaCl': (1.0802e-3, 2.0), 'KCl': (9.095e-4, 2.0), 'LiCl': (1.1592e-3, 2.0)}
    for solute in MAO_DUAN_SOLUTES:
        nus = viscosity(solute, m=[0.5, 1.0, 2.0], T=298.15, unit='K', source='Mao&Duan')
        assert np.all(np.diff(nus) > 0), (solute, nus)
        ref, m = refs[solute]
        nu2 = viscosity(solute, m=m, T=298.15, unit='K', source='Mao&Duan')
        assert abs(nu2 - ref) / ref < 0.01, (solute, nu2, ref)


# ============================= Laliberté salts ==============================

# Minimal viscosity tests for all solutes that have viscosity formulas.

# Covers the Laliberte (2009) correlations (weight fraction 'w', source
# 'Laliberte') for 11 solutes and the Mao & Duan (2009) correlations
# (molality 'm', source 'Mao&Duan', T in K) for NaCl, KCl, LiCl.

# Note: KI and KNO3 solutions are less viscous than pure water at low w
# (structure-breaking ions), so they are excluded from the 'above water' and
# monotonic-in-w tests.


# solute: (test weight fraction at 25 degC, reference viscosity [mPa.s] there)
LALIBERTE_REFS = {
    'AlCl3':  (0.02, 1.0204),
    'CaCl2':  (0.1,  1.2232),
    'KI':     (0.1,  0.8495),
    'K2SO4':  (0.1,  1.0134),
    'KNO3':   (0.1,  0.8714),
    'KCl':    (0.1,  0.8890),
    'LiCl':   (0.1,  1.2299),
    'MgCl2':  (0.1,  1.3794),
    'MgSO4':  (0.1,  1.6201),
    'Na2SO4': (0.1,  1.2439),
    'NaCl':   (0.1,  1.0635),
}

# solutes whose viscosity increases monotonically with w around 25 degC
# (KI and KNO3 dip below water at low w: structure-breaking ions)
MONOTONIC_SOLUTES = [s for s in LALIBERTE_REFS if s not in ('KI', 'KNO3')]


def test_viscosity_Laliberte_water_limit_all_solutes():
    """At w = 0 every Laliberte formula must give the water value (relative = 1)."""
    for solute in LALIBERTE_REFS:
        rel = viscosity(solute, w=0, T=25, source='Laliberte', relative=True)
        assert np.isclose(rel, 1.0), solute


def test_viscosity_Laliberte_reference_values():
    """Absolute viscosity at 25 degC, one point per solute (1% tolerance)."""
    for solute, (w, ref) in LALIBERTE_REFS.items():
        nu = viscosity(solute, w=w, T=25, source='Laliberte')
        assert abs(nu * 1e3 - ref) / ref < 0.01, (solute, nu * 1e3, ref)


def test_viscosity_Laliberte_monotonic_in_w():
    """Viscosity increases with w at 25 degC (excluding KI, KNO3)."""
    for solute in MONOTONIC_SOLUTES:
        w = LALIBERTE_REFS[solute][0]
        nus = viscosity(solute, w=[w / 2, 3 * w / 4, w], T=25, source='Laliberte')
        assert np.all(np.diff(nus) > 0), (solute, nus)


def test_viscosity_Laliberte_concentration_array():
    """w can be passed as an array when T is scalar."""
    nus = viscosity('NaCl', w=[0.05, 0.1, 0.2], T=25, source='Laliberte')
    assert len(nus) == 3
    assert np.all(np.diff(nus) > 0)


# =================== Glycerol (Takamura 2012, Cheng 2008) ===================


def test_viscosity_glycerol():
    mu_20_78 = viscosity("glycerol", T=20, w=0.78)
    mu_20_91 = viscosity("glycerol", T=20, w=0.91)
    mu_40_60 = viscosity("glycerol", T=40, w=0.60)
    mu_80_78 = viscosity("glycerol", T=80, w=0.78)
    assert round(mu_20_78 * 100) == 5
    assert round(mu_20_91 * 100) == 25
    assert round(mu_40_60 * 1000) == 6
    assert round(mu_80_78 * 1000) == 6


def test_viscosity_glycerol_Takamura_temperature_array():
    """T can be passed as a list/array when w is scalar."""
    Ts = [20, 40, 60, 80]
    nus = viscosity('glycerol', w=0.5, T=Ts, source='Takamura')
    assert len(nus) == 4
    scalars = [viscosity('glycerol', w=0.5, T=T, source='Takamura') for T in Ts]
    assert np.allclose(nus, scalars)
    assert np.all(np.diff(nus) < 0)  # viscosity decreases with T


def test_viscosity_glycerol_Takamura_concentration_array():
    """w can be passed as an array when T is scalar."""
    nus = viscosity('glycerol', w=[0, 0.25, 0.5, 0.75, 1.0], T=25, source='Takamura')
    assert len(nus) == 5
    assert np.all(np.diff(nus) > 0)  # viscosity increases with w


def test_viscosity_glycerol_Cheng_water_limit():
    """w=0 -> Cheng water viscosity (eq. 21); relative = 1."""
    nu = viscosity('glycerol', w=0, T=20, source='Cheng')
    assert abs(nu * 1e3 - 1.0049) < 1e-3  # Pa.s -> mPa.s
    rel = viscosity('glycerol', w=0, T=20, source='Cheng', relative=True)
    assert np.isclose(rel, 1.0)  # not exactly 1.0 due to floating-point roundoff


def test_viscosity_glycerol_Cheng_pure_glycerol_limit():
    """w=1 -> pure glycerol viscosity (eq. 22): ~1414 mPa.s at 20 C (lit ~1410)."""
    nu = viscosity('glycerol', w=1, T=20, source='Cheng')
    assert abs(nu * 1e3 - 1413.8) < 1.0


def test_viscosity_glycerol_Cheng_reference_values():
    """Reference values from eqs. (11)-(14) (agree with literature within ~1-2%)."""
    refs = {  # (w, T): viscosity in Pa.s
        (0.5, 20): 6.0023e-3,
        (0.8, 20): 60.859e-3,
        (0.5, 25): 5.0037e-3,
        (0.5, 100): 9.0746e-4,
    }
    for (w, T), ref in refs.items():
        nu = viscosity('glycerol', w=w, T=T, source='Cheng')
        assert abs(nu - ref) / ref < 0.01, (w, T, nu, ref)


def test_viscosity_glycerol_Cheng_temperature_array():
    """T can be passed as a list/array when w is scalar."""
    Ts = [0, 25, 50, 75, 100]
    nus = viscosity('glycerol', w=0.5, T=Ts, source='Cheng')
    assert len(nus) == 5
    scalars = [viscosity('glycerol', w=0.5, T=T, source='Cheng') for T in Ts]
    assert np.allclose(nus, scalars)
    assert np.all(np.diff(nus) < 0)  # viscosity decreases with T
    # relative=True also works with a T array (glycerol raises viscosity above water)
    rel = viscosity('glycerol', w=0.5, T=Ts, source='Cheng', relative=True)
    assert len(rel) == 5
    assert np.all(rel > 1)


def test_viscosity_glycerol_Cheng_concentration_array():
    """w can be passed as an array when T is scalar."""
    nus = viscosity('glycerol', w=[0, 0.25, 0.5, 0.75, 1.0], T=25, source='Cheng')
    assert len(nus) == 5
    assert np.all(np.diff(nus) > 0)  # viscosity increases with w


def test_viscosity_glycerol_Cheng_vs_Takamura_overlap():
    """Both sources valid at 25 C: independent fits, agree within ~10%."""
    c = viscosity('glycerol', w=0.5, T=25, source='Cheng')
    t = viscosity('glycerol', w=0.5, T=25, source='Takamura')
    assert abs(c / t - 1) < 0.10
