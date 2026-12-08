"""Tests for the aquasol.solutions module, viscosity formulas

Reference values for Cheng (2008) computed from eqs. (11)-(14), (21), (22)
of Ind. Eng. Chem. Res. 47, 3285-3288; they agree with literature values
(e.g. ~6.05 mPa.s for 50 wt% glycerol at 20 degC, ~1410 mPa.s for pure
glycerol at 20 degC) within the paper's stated accuracy (~1-2%).
"""

import numpy as np
from aquasol.solutions import viscosity


# =================================== Salts ==================================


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
