"""Tests for the aquasol.solutions module."""

import math

import numpy as np

from aquasol.solutions import activity_coefficient
from aquasol.solutions import water_activity
from aquasol.solutions import density
from aquasol.solutions import surface_tension
from aquasol.solutions import refractive_index
from aquasol.solutions import electrical_conductivity
from aquasol.solutions import viscosity
from aquasol.solutions import solubility
from aquasol.solutions import aw_saturated

from aquasol.solutions import osmotic_coefficient, osmotic_pressure
from aquasol.solutions import debye_length
from aquasol.solutions import aw_to_conc
from aquasol.solutions import convert

from aquasol.solutions.pores import drop_conc_from_pore_aw
from aquasol.solutions.pores import pore_aw_from_drop_conc

from aquasol.constants import molar_mass
from aquasol.constants import get_solute


# ============================== Test constants ==============================


def test_constants():
    solute = 'Na2SO4'
    salt = get_solute(formula=solute)
    assert round(molar_mass(solute), 3) == 0.142  # kg / mol
    assert salt.charges == (1, -2)
    assert salt.stoichiometry == (2, 1)


# =========================== Test activity coeff ============================


def test_gamma_1():
    gamma = activity_coefficient(m=[6.1, 10])  # around saturation for NaCl
    assert round(gamma[0], 2) == 1.0


def test_gamma_2():
    gamma = activity_coefficient(m=0)  # at infinite dilution
    assert round(gamma, 2) == 1.0


def test_gamma_3():
    gamma = activity_coefficient(m=0, solute='KCl')  # at infinite dilution
    assert round(gamma, 2) == 1.0


def test_gamma_KCl():
    kwargs = {'c': 2000, 'solute': 'KCl'}
    g1 = activity_coefficient(source='Tang', **kwargs)
    g2 = activity_coefficient(source='Steiger 2008', **kwargs)
    assert (round(g1, 2) == round(g2, 2) == 0.57)


def test_gamma_KCl_supersaturated():
    g1 = activity_coefficient('KCl', T=5, m=6)
    g2 = activity_coefficient('KCl', T=45, m=6)
    assert round(np.log(g1), 2) == -0.56
    assert round(np.log(g2), 2) == -0.46


def test_gamma_Na2SO4():
    kwargs = {'m': 10, 'solute': 'Na2SO4'}
    g1 = activity_coefficient(source='Steiger 2005', **kwargs)
    g2 = activity_coefficient(source='Steiger 2008', **kwargs)
    assert round(g1, 2) == round(g2, 2) == 0.16


def test_gamma_NaCl():
    kwargs = {'x': 0.15, 'solute': 'NaCl'}
    g1 = activity_coefficient(source='Steiger 2005', **kwargs)
    g2 = activity_coefficient(source='Steiger 2008', **kwargs)
    g3 = activity_coefficient(source='Tang', **kwargs)
    assert (round(g1, 1) == round(g2, 1) == round(g3, 1) == 1.5)


def test_gamma_LiCl_BRGM_default():
    """LiCl default is now the BRGM model (Lassin et al. 2015, model 2)."""
    g = activity_coefficient('LiCl', m=6)  # 25°C
    assert round(g, 2) == 2.66
    # array of molalities works (via @make_array_method)
    gs = activity_coefficient('LiCl', m=[1, 6, 12])
    assert len(gs) == 3 and round(gs[1], 2) == 2.66
    # gamma increases strongly at high molality (ion association + Pitzer terms)
    assert gs[2] > gs[1] > gs[0]


def test_gamma_LiCl_infinite_dilution():
    assert activity_coefficient('LiCl', m=0) == 1.0
    assert round(activity_coefficient('LiCl', m=1e-6), 2) == 1.0


def test_gamma_LiCl_Table6_model2_saturation():
    """Lassin et al. (2015) Table 6, model 2, 298.15 K: gamma^s = 54.41 at
    m_sat ~ 20.2 mol/kg (stoichiometric mean coefficient, includes alpha)."""
    m_sat = solubility('LiCl,H2O', T=25)
    g = activity_coefficient('LiCl', m=m_sat)
    assert abs(g - 54.41) < 0.5


def test_gamma_LiCl_Pitzer_source_still_available():
    g = activity_coefficient('LiCl', m=6, source='Pitzer')  # Pitzer & Mayorga 1973
    assert np.isfinite(g) and g > 1.0


def test_gamma_LiCl_salt_activity_consistency():
    """a(LiCl) = (gamma_pm * m)^2 must equal (alpha m gamma_pm)^2 used in Ksp."""
    m = 12.0
    g = activity_coefficient('LiCl', m=m)
    m_sat = solubility('LiCl,H2O', T=25)
    aw = water_activity('LiCl', m=m_sat)
    # at saturation: (gamma*m)^2 * aw = Ksp  (monohydrate, n=1)
    g_sat = activity_coefficient('LiCl', m=m_sat)
    # logKsp(LiCl,H2O, 298.15 K) = 5.148 (Table 3, eq. 6); 2e-3 covers its rounding
    assert abs((g_sat * m_sat) ** 2 * aw / (10 ** 5.148) - 1) < 2e-3


# =========================== Test water activity ============================


def test_aw_1():
    aw = water_activity(x=0.1)  # a_w for a mole fraction of 0.1 of NaCl
    assert round(aw, 2) == 0.75


def test_aw_2():
    aw = water_activity(w=0.2)  # a_w for a mass fraction of 0.2 of NaCl
    assert round(aw, 2) == 0.84


def test_aw_3():
    aw = water_activity(c=5000)  # a_w for a molality of 5 mol/L of NaCl
    assert round(aw, 2) == 0.78


def test_aw_4():
    aw = water_activity(m=6)      # a_w for a molality of 6 mol/kg of NaCl
    assert round(aw, 2) == 0.76


def test_aw_LiCl_6m_25C():
    # LiCl default is now the BRGM model (Lassin et al. 2015, model 2)
    aw = water_activity('LiCl', m=6)  # LiCl, 6 mol/kg, 25°C
    assert round(aw, 2) == 0.68


def test_aw_LiCl_6m_70C():
    aw = water_activity('LiCl', m=6, T=70)  # LiCl, 6 mol/kg, 70°C
    assert round(aw, 2) == 0.70


def test_aw_LiCl_6m_293K():
    aw = water_activity('LiCl', 293, 'K', m=6)  # LiCl, 6 mol/kg, 293 K
    assert round(aw, 2) == 0.68


def test_aw_LiCl_temperature_unit_consistency():
    # 298.15 K and 25°C must give the same result
    aw_C = water_activity('LiCl', T=25, m=6)
    aw_K = water_activity('LiCl', 298.15, 'K', m=6)
    assert abs(aw_C - aw_K) < 1e-12


def test_aw_LiCl_infinite_dilution_raoult():
    """Raoult's law limit: a_w -> 1 at infinite dilution.

    Regression test: the former Conde (2004) LiCl formula gave a_w -> 0.9959
    instead of 1 at w -> 0. The BRGM Pitzer model is exact at dilution.
    """
    aw = water_activity('LiCl', m=1e-6)
    assert round(aw, 3) == 1.0


def test_aw_LiCl_1m_BRGM():
    """BRGM model 2 value at 1 mol/kg, 25°C (Lassin et al. 2015)."""
    aw = water_activity('LiCl', m=1)
    assert round(aw, 3) == 0.964


def test_aw_LiCl_monotonic_and_high_m():
    # a_w decreases monotonically with molality; very low at 40 mol/kg
    aws = water_activity('LiCl', m=[1, 6, 12, 20, 30])
    assert np.all(np.diff(aws) < 0)
    assert round(water_activity('LiCl', m=20), 2) == 0.12
    assert water_activity('LiCl', m=40) < 0.05


def test_aw_LiCl_250C_smoke():
    """High-temperature smoke test: a_w must stay finite and in (0, 1) at the
    upper validity limit of the model (250°C). Guards against numerical
    blow-up of the Pitzer terms / A_phi extrapolation."""
    aw = water_activity('LiCl', m=6, T=250)
    assert np.isfinite(aw)
    assert 0.0 < aw < 1.0


def test_aw_LiCl_m_c_consistency():
    """water_activity must be invariant under m -> c conversion (same density
    used both ways)."""
    m = 6.0
    c = convert(m, 'm', 'c', 'LiCl')
    aw_m = water_activity('LiCl', m=m)
    aw_c = water_activity('LiCl', c=c)
    assert abs(aw_m - aw_c) < 1e-4


def test_aw_CaCl2_50C_iterable():
    aw = water_activity(solute='CaCl2', T=50, m=[2, 4, 6])  # iterable conc.
    assert round(aw[2], 2) == 0.45


def test_aw_KCl_3m():
    aw = water_activity(solute='KCl', m=3)  # KCl
    assert round(aw, 2) == 0.90


def test_aw_Na2SO4_sources_consistent():
    """Check different formulas are consistent"""
    aw1 = water_activity(solute='Na2SO4', m=4, source='Clegg')
    aw2 = water_activity(solute='Na2SO4', m=4, source='Steiger 2005')
    aw3 = water_activity(solute='Na2SO4', m=4, source='Steiger 2008')
    assert round(aw1, 2) == 0.85
    assert round(aw2, 2) == 0.85
    assert round(aw3, 2) == 0.85


def test_aw_CaCl2_w01():
    """Check CaCl2"""
    aw = water_activity('CaCl2', w=0.1)  # CaCl2
    assert round(aw, 2) == 0.94


def test_aw_glycerol_w02_20C():
    """Check glycerol"""
    aw = water_activity('glycerol', w=0.2, T=20)
    assert round(aw, 3) == 0.947


# Test extensions of water activity ------------------------------------------


def test_osmotic_pressure():
    pi = osmotic_pressure(m=4)
    assert round(pi / 1e6, 1) == 22.1


def test_osmotic_coefficient():
    phi = osmotic_coefficient(w=0.27)
    assert round(phi, 1) == 1.3


def test_osmotic_coefficient_LiCl_aw_consistency():
    """For LiCl the osmotic coefficient must satisfy ln a_w = -2 m Mw phi."""
    m = 6.0
    phi = osmotic_coefficient('LiCl', m=m)
    aw = water_activity('LiCl', m=m)
    assert abs(-math.log(aw) / (2 * m * 0.01801528) - phi) < 1e-5


def test_aw_LiCl_arrays_m_and_T():
    """Concentration may be an array (via @make_array_method on calculate);
    like the rest of the package, m and T are not passed as arrays at the
    same time (array T is covered for solubility, see test_solubility_6)."""
    aw = water_activity('LiCl', m=[1, 6, 12], T=25)
    assert len(aw) == 3 and round(aw[1], 2) == 0.68
    # scalar == array element
    assert aw[1] == water_activity('LiCl', m=6, T=25)
    # temperature still works as scalar at several T (loop, not array)
    awT = [water_activity('LiCl', m=6, T=T) for T in [0, 25, 50, 70]]
    assert round(awT[1], 2) == 0.68 and round(awT[3], 2) == 0.70


# =============================== Test density ===============================


def test_rho_1():
    rho = density(w=0.1)  # NaCl solution, at mass fraction of 0.1 at 25°C.
    assert round(rho) == 1069


def test_rho_2():
    rho = density('LiCl', 300, 'K', m=6)  # LiCl solution at 300K, 6 mol/kg
    assert round(rho) == 1116


def test_rho_3():
    rho = density(source='Tang', x=0.23)  # supersaturatad NaCl, Tang equation
    assert round(rho) == 1419


def test_rho_4():
    rho = density(c=5000, relative=True)  # relative density of NaCl,  5 mol/L.
    assert round(rho, 2) == 1.19


def test_rho_5():
    rho = density(w=[0.05, 0.12, 0.25])  # iterable concentration
    assert round(rho[2]) == 1186


def test_rho_Na2SO4():
    rho = density('Na2SO4', w=0.5)
    assert round(rho) == 1549


def test_rho_MgCl2():
    rho = density('MgCl2', w=0.1)
    assert round(rho) == 1082


def test_rho_KI():
    rho = density('KI', w=0.1)
    assert round(rho) == 1074


def test_rho_KCl():
    rho = density('KCl', w=0.1)
    assert round(rho) == 1061


def test_rho_CaCl2():
    rho = density('CaCl2', w=0.1)
    assert round(rho) == 1082


def test_rho_glycerol():
    rho1 = density('glycerol', w=0.1)
    rho2 = density('glycerol', w=1, T=20)
    assert round(rho1) == 1020
    assert round(rho2 / 1000, 2) == 1.26


# =========================== Test surface tension ===========================


def test_sigma_1():
    s = surface_tension(x=0.09)  # NaCl at 25°C and a mole fraction of 9%
    assert round(s, 3) == 0.080


def test_sigma_2():
    s = surface_tension('LiCl', w=0.1)  # LiCl, 25°C and weight fract. of 10%
    assert round(s, 3) == 0.076


def test_sigma_3():
    s = surface_tension('CaCl2', 20, m=6.6666)  # CaCl2, 20°C, devil molality
    assert round(s, 3) == 0.096


def test_sigma_4():
    s = surface_tension('CaCl2', 353.15, 'K', c=5e3)  # CaCl2, 80°C, 5 mol/L
    assert round(s, 3) == 0.087


def test_sigma_5():
    s = surface_tension(x=[0.02, 0.04, 0.06, 0.08, 0.1], T=21)  # iterable conc.
    assert round(s[4], 3) == 0.082


# ========================== Test refractive index ===========================


def test_n_1():
    n = refractive_index(x=0.08)  # mole fraction of 0.08 of NaCl
    assert round(n, 2) == 1.37


def test_n_2():
    n = refractive_index(w=0.2)  # mass fraction of 0.2 of NaCl
    assert round(n, 2) == 1.37


def test_n_3():
    n = refractive_index(c=4321)  # molality of 4.321 mol/L of NaCl
    assert round(n, 2) == 1.37


def test_n_4():
    n = refractive_index(m=3)   # molality of 6 mol/kg of NaCl
    assert round(n, 2) == 1.36


def test_n_5():
    n = refractive_index('KCl', m=1.6)  # KCl, 1.6 mol/kg, 25°C
    assert round(n, 2) == 1.35


def test_n_6():
    n = refractive_index('KCl', m=1.9, T=40)  # KCl at 40°C, 1.9 mol/kg
    assert round(n, 2) == 1.35


def test_n_7():
    n = refractive_index('KCl', 312, 'K', m=1.9)  # KCl at 312K, 1.9 mol/kg
    assert round(n, 2) == 1.35


def test_n_8():
    n = refractive_index('KCl', T=22, w=[0.05, 0.1, 0.15])  # iterable conc.
    assert round(n[2], 2) == 1.36


def test_n_9():
    n = refractive_index('Na2SO4', w=0.7)
    assert round(n, 2) == 1.42


# ====================== Test electrical conductivity ========================


def test_conduc_concs():
    s1, s2, s3 = electrical_conductivity('KCl', m=[0.01, 0.1, 1])  # At 25°C
    assert round(s1, 4) == 0.1408
    assert round(s2, 3) == 1.282
    assert round(s3, 2) == 10.86


def test_conduc_temps():
    s_0, s_25, s_50 = electrical_conductivity('KCl', m=1, T=[0, 25, 50])
    assert round(s_0, 2) == 6.35
    assert round(s_25, 2) == 10.86
    assert round(s_50, 2) == 15.75


# ============================== Test viscosity ==============================


def test_viscosity_NaCl():
    nu0 = viscosity('NaCl', w=0)
    nu1 = viscosity('NaCl', w=0.25)
    assert round(nu0 * 1e3, 2) == 0.89
    assert round(nu1 * 1e3, 1) == 1.7


def test_viscosity_KCl():
    nu = viscosity('KCl', m=4.5)
    assert round(nu * 1e3, 1) == 1.0


def test_viscosity_LiCl():
    nu = viscosity('LiCl', w=0.4)
    assert round(nu * 1e3) == 8


def test_viscosity_glycerol():
    mu_20_78 = viscosity('glycerol', T=20, w=0.78)
    mu_20_91 = viscosity('glycerol', T=20, w=0.91)
    mu_40_60 = viscosity('glycerol', T=40, w=0.60)
    mu_80_78 = viscosity('glycerol', T=80, w=0.78)
    assert round(mu_20_78 * 100) == 5
    assert round(mu_20_91 * 100) == 25
    assert round(mu_40_60 * 1000) == 6
    assert round(mu_80_78 * 1000) == 6


# ============================= Test solubility ==============================


def test_solubility_1():
    m_sat = solubility()          # solubility (molality) of NaCl at 25°C
    assert round(m_sat, 2) == 6.15


def test_solubility_2():
    m_sat = solubility(T=40)      # solubility (molality) of NaCl at 40°C
    assert round(m_sat, 2) == 6.22


def test_solubility_3():
    x_sat = solubility(out='x')   # solubility (mole fraction) of NaCl at 25°C
    assert round(x_sat, 2) == 0.1


def test_solubility_4():
    c_sat = solubility(out='c')   # solubility (molarity) of NaCl at 25°C
    assert round(c_sat / 1000, 1) == 5.4


def test_solubility_6():
    m_sat = solubility(T=[10, 15, 20, 25, 30])     # iterables accepted too
    assert round(m_sat[-2], 2) == 6.15


def test_solubility_7():
    """Must correspond to CRC Handbook values"""
    m_sat_10 = solubility(T=10, source='CRC Handbook')
    m_sat_40 = solubility(T=40, source='CRC Handbook')
    assert round(m_sat_10, 2) == 6.11
    assert round(m_sat_40, 2) == 6.22


def test_solubility_LiCl_CRC():
    """LiCl solubility, CRC Handbook values (explicit source)"""
    m_sat_10 = solubility('LiCl', T=10, source='CRC Handbook')
    m_sat_25 = solubility('LiCl', T=25, source='CRC Handbook')
    assert round(m_sat_10, 3) == 19.296
    assert round(m_sat_25, 3) == 19.935


def test_solubility_LiCl_BRGM_phases():
    """LiCl solubility with the BRGM model (Lassin et al. 2015, model 2).

    There is no phase dispatcher in aquasol: the crystal phase must be stated
    explicitly. Plain 'LiCl' means anhydrous LiCl(cr) at any T.
    Model values: ~17.8 mol/kg at 10°C (LiCl.2H2O), ~20.2 mol/kg at 25°C
    (LiCl.H2O); experimental values are 17.4 and 19.9 mol/kg respectively.
    """
    m_sat_10 = solubility('LiCl,2H2O', T=10)  # explicit dihydrate phase
    m_sat_25 = solubility('LiCl,H2O', T=25)   # explicit monohydrate phase
    assert 17.0 < m_sat_10 < 18.5
    assert 20.0 < m_sat_25 < 21.0
    # plain 'LiCl' = anhydrous LiCl(cr), even below its stability zone
    assert 23.0 < solubility('LiCl', T=10) < 24.0


def test_solubility_LiCl_CRC_vs_BRGM():
    """CRC Handbook (experimental) vs Lassin BRGM model 2 solubility at 25°C.

    CRC gives 19.935 mol/kg; model 2 gives ~20.2 mol/kg (+1.2%), the expected
    offset of the fitted model (paper's solubility fit scatter sigma ~ 0.2).
    Lassin model 1 would give 19.93 m but is limited to < 37 mol/kg and
    < 220°C and its saturation a_w is ~13% below experiment (Table 6), so
    model 2 remains the default. Use source='CRC Handbook' when the
    experimental value is needed.
    """
    m_crc = solubility('LiCl', T=25, source='CRC Handbook')
    m_brgm = solubility('LiCl,H2O', T=25)  # explicit monohydrate phase
    assert round(m_crc, 3) == 19.935
    assert 20.0 < m_brgm < 21.0
    assert m_brgm > m_crc  # model 2 runs slightly high at 25°C


def test_aw_saturated_LiCl_vs_experimental_DRH():
    """Saturation a_w of LiCl at 25°C. Lassin Table 6 model 2 gives DRH =
    11.68% (a_w = 0.1168), experimental DRH is 11.05-11.3% (0.1105-0.113);
    this implementation reproduces the paper's model-2 value. Model 1 gives
    0.0958, further from experiment. For the measured value, use 0.1105-0.113.
    """
    aw = aw_saturated('LiCl,H2O', T=25)  # explicit monohydrate phase
    assert abs(aw - 0.1168) < 0.005  # paper Table 6, model 2
    assert 0.11 < aw < 0.13


def test_solubility_LiCl_hydrate_phase_transitions():
    """Phase transitions of LiCl hydrates. The formula domains use the actual
    meeting points of the implemented curves: 19.78°C / 19.88 mol/kg for
    LiCl.2H2O(cr) -> LiCl.H2O(cr) and 98.08°C / 30.14 mol/kg for
    LiCl.H2O(cr) -> LiCl(cr). References: calculated in Lassin et al. (2015)
    Table 4 (model 2): 20.94°C / 19.875 mol/kg and 96.97°C / 30.03 mol/kg;
    experimental (Kirgintsev et al. 1972): 19.4°C and 96.0°C.
    """
    # no dispatcher: each phase is requested explicitly (even outside its
    # stability zone). At the meeting point both phases give the same m_sat.
    T1 = 19.78
    s1 = solubility('LiCl,2H2O', T=T1)
    s2 = solubility('LiCl,H2O', T=T1)
    assert abs(s1 - s2) < 0.05
    assert abs(s1 - 19.88) < 0.05

    T2 = 98.08
    s3 = solubility('LiCl,H2O', T=T2)
    s4 = solubility('LiCl', T=T2)
    assert abs(s3 - s4) < 0.05
    assert abs(s4 - 30.14) < 0.05
    # anhydrous LiCl(cr) above the transition, m_sat ~ 33 mol/kg at 150°C
    assert 32.0 < solubility('LiCl', T=150) < 35.0


def test_solubility_LiCl_hydrate_values():
    """BRGM model 2 solubility of the individual hydrate phases."""
    assert 16.0 < solubility('LiCl,2H2O', T=0) < 17.5    # ~16.6 mol/kg
    assert 17.0 < solubility('LiCl,2H2O', T=10) < 18.5   # ~17.8 mol/kg
    assert 20.0 < solubility('LiCl,H2O', T=25) < 21.0    # ~20.2 mol/kg
    assert 21.5 < solubility('LiCl,H2O', T=50) < 22.5    # ~21.9 mol/kg
    assert 29.5 < solubility('LiCl', T=96.97) < 30.5     # ~30.1 mol/kg


def test_solubility_KCl():
    s1 = solubility('KCl', out='w', T=290, unit='K')
    s2 = solubility('KCl', out='m', T=45)
    assert round(s1, 2) == 0.25
    assert round(s2, 1) == 5.6


def test_solubility_Na2SO4():
    T = 32.38  # This is the point of equilibrium thenardite/mirabilite
    s1 = solubility('Na2SO4', out='m', T=T)
    s2 = solubility('Na2SO4,10H2O', out='m', T=T)
    assert round(s1, 2) == round(s2, 2) == 3.51


def test_solubility_Halite():
    T = 0.1  # This is the point of equilibrium halite/hydrohalite
    s1 = solubility('NaCl', out='m', T=T)
    s2 = solubility('NaCl,2H2O', out='m', T=T)
    assert round(s1, 2) == round(s2, 2) == 6.10


def test_solubility_LiBr():

    # solubiliity at 25°C
    assert round(solubility('LiBr,2H2O')) == 21

    # equilibrium dihydrate/trihydrate
    T = 5.7
    sa1 = solubility('LiBr,2H2O', T=T)
    sa2 = solubility('LiBr,3H2O', T=T)
    assert round(sa1, 1) == round(sa2, 1)

    # equilibrium dihydrate/monohydrate
    T = 34.6
    sb1 = solubility('LiBr,2H2O', T=T)
    sb2 = solubility('LiBr,H2O', T=T)
    assert round(sb1, 1) == round(sb2, 1)


# ------------------------- Extensions of solubility -------------------------


def test_aw_saturated_NaCl():
    aw_sat_25 = aw_saturated()     # NaCl at 25°C
    aw_sat_07 = aw_saturated(T=7)  # NaCl at 7°C
    assert round(100 * aw_sat_25, 1) == 75.3
    assert round(100 * aw_sat_07, 1) == 75.7


def test_aw_saturated_KCl():
    aw_sat_25 = aw_saturated('KCl')        # KCl at 25°C
    aw_sat_10 = aw_saturated('KCl', T=10)  # KCl at 10°C
    assert round(100 * aw_sat_25) == 84
    assert round(100 * aw_sat_10) == 87


def test_aw_saturated_LiCl_DRH_trend():
    """DRH of saturated LiCl has a minimum near the dihydrate/monohydrate
    transition (meeting point of the curves at 19.78°C; paper Table 4:
    20.94°C): model 2 values ~0.125 at 10°C, ~0.116 at 25°C,
    ~0.130 at 50°C, so it is NOT monotonic in T."""
    aw10 = aw_saturated('LiCl,2H2O', T=10)   # explicit dihydrate phase
    aw25 = aw_saturated('LiCl,H2O', T=25)    # explicit monohydrate phase
    aw50 = aw_saturated('LiCl,H2O', T=50)
    assert aw25 < aw10
    assert aw25 < aw50
    assert 0.11 < aw25 < 0.13


def test_aw_saturated_LiCl_BRGM():
    """LiCl saturated solution, BRGM model 2 default.

    Lassin et al. (2015) Table 6: model 2 DRH = 11.68% at 25°C
    (experimental: 11.05-11.3%); this implementation gives ~11.6%.
    """
    aw_sat_25 = aw_saturated('LiCl,H2O')        # LiCl.H2O at 25°C
    aw_sat_10 = aw_saturated('LiCl,2H2O', T=10)  # LiCl.2H2O at 10°C
    assert 0.11 < aw_sat_25 < 0.13
    assert 0.12 < aw_sat_10 < 0.14

    # consistency with water_activity at the solubility limit
    m_sat = solubility('LiCl,H2O', T=25)
    assert abs(aw_sat_25 - water_activity('LiCl', m=m_sat)) < 1e-6


# ============ Test Lassin BRGM formula module (formulas.solutions) ==========

from aquasol.formulas.solutions.lassin import (
    A_phi, logKsp, logK_LiCl0, Mw,
    phi_model1, aw_model1, aw_model2, speciation_model2, ln_gamma_pm,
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
    assert float(aw_model2(1e-6, 298.15)) > 0.9999     # Raoult limit
    assert phi_model1(0, 298.15) == 1.0                # m = 0 guard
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
        return ((a * m * np.exp(ln_gamma_pm(a * m, Tk))) ** 2
                * np.exp(-2 * Mw * m * phi) - K)

    m_sat = brentq(f, 1e-6, 45)
    phi, a = speciation_model2(m_sat, Tk)
    IAP = (a * m_sat * np.exp(ln_gamma_pm(a * m_sat, Tk))) ** 2 \
        * np.exp(-2 * Mw * m_sat * phi)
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


# =============================== Test convert ===============================


def test_convert_1():
    x = convert(0.4, 'w', 'x')  # mass fraction 0.4 into mole fraction for NaCl
    assert round(x, 2) == 0.17


def test_convert_2():
    w = convert(10, 'm', 'w')  # molality 10 mol/kg into mass fraction of NaCl
    assert round(w, 2) == 0.37


def test_convert_3():
    w = convert(17, 'm', 'w', 'LiCl')  # 10 mol/kg of LiCl into mass fraction
    assert round(w, 2) == 0.42


def test_convert_4():
    x = convert(5120, 'c', 'x')  # 5.12 mol/m^3 to mole fraction, NaCl, 25°C
    assert round(x, 3) == 0.094


def test_convert_5():
    x = convert(3300, 'c', 'x', T=30)  # 3.3 mol/m^3 to x at 30°C
    assert round(x, 3) == 0.060


def test_convert_6():
    x = convert(3300, 'c', 'x', T=300, unit='K')  # same but at 300 K
    assert round(x, 3) == 0.060


def test_convert_7():
    x = convert(3300, 'c', 'x', solute='LiCl')  # LiCl at 25°C
    assert round(x, 3) == 0.060


def test_convert_8():
    x = convert([3300, 4400], 'c', 'x', solute='NaCl', T=40)  # iterable ok
    assert round(x[1], 3) == 0.081


def test_convert_9():
    m = convert(5305, 'c', 'm', density_source='Tang')  # different source
    assert round(m, 2) == 6


def test_convert_LiCl_roundtrip():
    # m -> w -> m round trip for LiCl at high concentration
    m0 = 17.0
    w = convert(m0, 'm', 'w', 'LiCl')
    m1 = convert(w, 'w', 'm', 'LiCl')
    assert abs(m1 - m0) < 1e-8


# # ========================= Test Inverse Functions ===========================


def test_ac_1():                # in terms of weight fracton
    w = aw_to_conc(0.45)
    assert round(w, 2) == 0.46


def test_ac_2():                # in terms of molality
    m = aw_to_conc([0.5, 0.75], out='m')
    assert round(m[1], 1) == 6.2


def test_aw_to_conc_LiCl_aw011_50C():  # in terms of mass ratio, for LiCl, at 50°C
    # BRGM model 2: a_w = 0.11 at 50°C corresponds to m ~ 24 mol/kg,
    # i.e. a mass ratio r = m * M(LiCl) ~ 1.0 (near the solubility limit)
    r = aw_to_conc(0.11, 'r', 'LiCl', T=50)
    assert round(r, 1) == 1.0


def test_aw_to_conc_LiCl_roundtrip():
    # a_w -> m -> a_w round trip for LiCl with the BRGM model
    m0 = 8.0
    aw = water_activity('LiCl', m=m0)
    m1 = aw_to_conc(aw, out='m', solute='LiCl')
    assert abs(m1 - m0) < 1e-6


# ============================ Test Debye length =============================


def test_Debye_1():
    ldebye = debye_length(c=10)         # at 10mM
    assert round(ldebye / 1e-9) == 3    # 3 nm


def test_Debye_2():
    ldebye = debye_length(c=10e3, T=10)          # at 10M
    assert round(ldebye / 1e-9, 1) == 0.1        # 1 Angström


def test_Debye_3():
    ldebye = debye_length('Na2SO4', c=3000, T=10)  # sodium sulfate at 3M
    assert round(ldebye / 1e-9, 1) == 0.1          # 1 Angström


def test_Debye_LiCl():
    # Debye length decreases with concentration for LiCl too (c in mol/m^3)
    l1 = debye_length('LiCl', c=100)     # 0.1 M  -> ~1 nm
    l2 = debye_length('LiCl', c=1000)    # 1 M    -> ~0.3 nm
    l3 = debye_length('LiCl', c=0.1)     # 0.1 mM -> ~30 nm
    assert l2 < l1 < l3
    assert round(l1 / 1e-9, 0) == 1       # ~1 nm at 0.1 M
    assert round(l3 / 1e-9, 0) == 30      # ~30 nm at 0.1 mM


# ======================== Test solutions.pores module =======================


def test_aw_from_drop():
    a = pore_aw_from_drop_conc(
        w=0.185,
        solute='glycerol',
        drop_volume=1,
        pore_volume=0.2,
        T=25,
    )
    assert round(a, 2) == 0.5


def test_drop_conc_from_pore_aw():
    w = drop_conc_from_pore_aw(
        0.5,
        solute='glycerol',
        drop_volume=1,
        pore_volume=0.2,
        T=25,
        out='w',
    )
    assert round(w, 3) == 0.185
