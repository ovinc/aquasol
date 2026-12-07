"""Test Lassin BRGM formula module (formulas.solutions)"""

import math

import numpy as np


from aquasol.formulas.solutions.lassin import (
    A_phi,
    logKsp,
    logK_LiCl0,
    Mw,
    phi_model1,
    aw_model1,
    aw_model2,
    speciation_model2,
    ln_gamma_pm,
)
from aquasol.formulas.solutions.solubility.lassin import (
    Solubility_LiCl_2H2O_BRGM_Base,
    Solubility_LiCl_H2O_BRGM_Base,
    Solubility_LiCl_BRGM_Base,
)


def test_lassin_A_phi():
    # Debye-Hueckel slope, calibrated at 298.15 K (Bradley & Pitzer 1979;
    # Pitzer et al. 1984, as used in Lassin et al. 2015)
    assert round(A_phi(298.15), 4) == 0.3915
    assert round(A_phi(273.15), 3) == 0.377


def test_lassin_logK_eq6_table3():
    # eq. (6), Table 3 model 2, T in K; dissolution LiCl.nH2O(cr) = Li+ + Cl- + n H2O
    assert round(logKsp("LiCl,H2O", 298.15), 3) == 5.148
    assert round(logKsp("LiCl,2H2O", 273.15), 3) == 4.400
    assert round(logKsp("LiCl", 523.15), 3) == 3.249
    # Li+ + Cl- = LiCl0(aq) association constant
    assert round(logK_LiCl0(298.15), 3) == -5.538


def test_lassin_aw_model1_vs_model2():
    # at 6 mol/kg, 25°C the two parameterizations agree (paper Fig. 2)
    assert round(float(aw_model1(6, 298.15)), 2) == 0.68
    assert round(float(aw_model2(6, 298.15)), 2) == 0.68


def test_lassin_aw_limits_guards_and_monotonic():
    # formula functions are scalar; array support comes from
    # @make_array_method on the wrapper classes (see test_aw_LiCl_arrays_m_and_T)
    assert float(aw_model2(1e-6, 298.15)) > 0.9999  # Raoult limit
    assert phi_model1(0, 298.15) == 1.0  # m = 0 guard
    assert speciation_model2(0, 298.15) == (1.0, 1.0)  # m = 0 guard
    aws = [float(aw_model2(m, 298.15)) for m in [0.1, 1, 6, 12, 20, 30]]
    assert all(aws[i] > aws[i + 1] for i in range(len(aws) - 1))  # monotonic
    assert round(aws[2], 2) == 0.68


def test_lassin_association_increases_with_m():
    # LiCl0(aq) ion pair: nearly fully dissociated at 6 m, associated at 20 m
    _, a6 = speciation_model2(6, 298.15)
    _, a20 = speciation_model2(20, 298.15)
    assert a6 > 0.999
    assert 0.8 < a20 < 0.9


def test_lassin_phi_aw_consistency():
    # ln a_w = -nu m Mw phi with nu = 2 (definition used for Table 6 DRH)
    m = 20.17  # m_sat at 25°C
    phi, _ = speciation_model2(m, 298.15)
    aw = float(aw_model2(m, 298.15))
    assert abs(-math.log(aw) / (2 * m * Mw) - phi) < 1e-6


def test_lassin_table6_model1_saturation():
    # Lassin et al. (2015) Table 6, 298.15 K, saturated LiCl-H2O, model 1:
    # phi^s = 3.265, a_w^s = 0.09576 at m_sat = 19.93 mol/kg
    assert round(phi_model1(19.93, 298.15), 2) == 3.26
    assert round(float(aw_model1(19.93, 298.15)), 3) == 0.096


def test_lassin_model1_diverges_beyond_37m():
    """Model 1 (4-parameter, no LiCl0(aq)) is only valid below ~37 mol/kg and
    485 K (paper conclusion): above that it diverges from model 2."""
    aw1 = float(aw_model1(40, 298.15))
    aw2 = float(aw_model2(40, 298.15))
    assert abs(aw1 - aw2) > 0.005


def test_lassin_IAP_equals_Ksp_at_saturation():
    """At the computed solubility the ion activity product must equal Ksp
    (eq. 6, Table 3): (alpha m gamma_pm)^2 a_w^n = 10^logKsp."""
    from scipy.optimize import brentq

    Tk = 298.15
    K = 10 ** logKsp("LiCl,H2O", Tk)

    def f(m):
        phi, a = speciation_model2(m, Tk)
        return (a * m * np.exp(ln_gamma_pm(a * m, Tk))) ** 2 * np.exp(
            -2 * Mw * m * phi
        ) - K

    m_sat = brentq(f, 1e-6, 45)
    phi, a = speciation_model2(m_sat, Tk)
    IAP = (a * m_sat * np.exp(ln_gamma_pm(a * m_sat, Tk))) ** 2 * np.exp(
        -2 * Mw * m_sat * phi
    )
    assert abs(IAP / K - 1) < 1e-9


def test_lassin_solubility_domains_use_curve_meeting_points():
    # formula domains use the actual meeting points of the implemented
    # solubility curves (19.78°C and 98.08°C), not the paper's calculated
    # (Table 4: 20.94°C / 96.97°C) nor the experimental ones (19.4°C / 96.0°C,
    # Kirgintsev et al. 1972)
    assert Solubility_LiCl_2H2O_BRGM_Base.temperature_range == (0, 19.78)
    assert Solubility_LiCl_H2O_BRGM_Base.temperature_range == (19.78, 98.08)
    assert Solubility_LiCl_BRGM_Base.temperature_range == (98.08, 250.0)


def test_lassin_gamma_pm_model2():
    # stoichiometric mean ionic coefficient gamma = alpha * exp(ln_gamma_pm)
    # Table 6 model 2, 298.15 K, saturation: gamma^s = 54.41 at m_sat ~ 20.17
    from aquasol.formulas.solutions.lassin import alpha_assoc

    m = 20.17
    a = alpha_assoc(m, 298.15)
    g = a * np.exp(ln_gamma_pm(a * m, 298.15))
    assert abs(g - 54.41) < 0.2
    # infinite dilution limit
    assert alpha_assoc(0, 298.15) == 1.0 and ln_gamma_pm(0, 298.15) == 0.0
