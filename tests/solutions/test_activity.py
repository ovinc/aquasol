"""Tests for the aquasol.solutions module, related to water and salt activities"""

import math

import numpy as np

from aquasol.solutions import activity_coefficient
from aquasol.solutions import water_activity
from aquasol.solutions import solubility

from aquasol.solutions import osmotic_coefficient, osmotic_pressure
from aquasol.solutions import aw_to_conc
from aquasol.solutions import convert


# =========================== Test activity coeff ============================


def test_gamma_1():
    gamma = activity_coefficient(m=[6.1, 10])  # around saturation for NaCl
    assert round(gamma[0], 2) == 1.0


def test_gamma_2():
    gamma = activity_coefficient(m=0)  # at infinite dilution
    assert round(gamma, 2) == 1.0


def test_gamma_3():
    gamma = activity_coefficient(m=0, solute="KCl")  # at infinite dilution
    assert round(gamma, 2) == 1.0


def test_gamma_KCl():
    kwargs = {"c": 2000, "solute": "KCl"}
    g1 = activity_coefficient(source="Tang", **kwargs)
    g2 = activity_coefficient(source="Steiger 2008", **kwargs)
    assert round(g1, 2) == round(g2, 2) == 0.57


def test_gamma_KCl_supersaturated():
    g1 = activity_coefficient("KCl", T=5, m=6)
    g2 = activity_coefficient("KCl", T=45, m=6)
    assert round(np.log(g1), 2) == -0.56
    assert round(np.log(g2), 2) == -0.46


def test_gamma_Na2SO4():
    kwargs = {"m": 10, "solute": "Na2SO4"}
    g1 = activity_coefficient(source="Steiger 2005", **kwargs)
    g2 = activity_coefficient(source="Steiger 2008", **kwargs)
    assert round(g1, 2) == round(g2, 2) == 0.16


def test_gamma_NaCl():
    kwargs = {"x": 0.15, "solute": "NaCl"}
    g1 = activity_coefficient(source="Steiger 2005", **kwargs)
    g2 = activity_coefficient(source="Steiger 2008", **kwargs)
    g3 = activity_coefficient(source="Tang", **kwargs)
    assert round(g1, 1) == round(g2, 1) == round(g3, 1) == 1.5


def test_gamma_LiCl_BRGM_default():
    """LiCl default is now the BRGM model (Lassin et al. 2015, model 2)."""
    g = activity_coefficient("LiCl", m=6)  # 25°C
    assert round(g, 2) == 2.66
    # array of molalities works (via @make_array_method)
    gs = activity_coefficient("LiCl", m=[1, 6, 12])
    assert len(gs) == 3 and round(gs[1], 2) == 2.66
    # gamma increases strongly at high molality (ion association + Pitzer terms)
    assert gs[2] > gs[1] > gs[0]


def test_gamma_LiCl_infinite_dilution():
    assert activity_coefficient("LiCl", m=0) == 1.0
    assert round(activity_coefficient("LiCl", m=1e-6), 2) == 1.0


def test_gamma_LiCl_Table6_model2_saturation():
    """Lassin et al. (2015) Table 6, model 2, 298.15 K: gamma^s = 54.41 at
    m_sat ~ 20.2 mol/kg (stoichiometric mean coefficient, includes alpha)."""
    m_sat = solubility("LiCl,H2O", T=25)
    g = activity_coefficient("LiCl", m=m_sat)
    assert abs(g - 54.41) < 0.5


def test_gamma_LiCl_Pitzer_source_still_available():
    g = activity_coefficient("LiCl", m=6, source="Pitzer")  # Pitzer & Mayorga 1973
    assert np.isfinite(g) and g > 1.0


def test_gamma_LiCl_salt_activity_consistency():
    """a(LiCl) = (gamma_pm * m)^2 must equal (alpha m gamma_pm)^2 used in Ksp."""
    m = 12.0
    g = activity_coefficient("LiCl", m=m)
    m_sat = solubility("LiCl,H2O", T=25)
    aw = water_activity("LiCl", m=m_sat)
    # at saturation: (gamma*m)^2 * aw = Ksp  (monohydrate, n=1)
    g_sat = activity_coefficient("LiCl", m=m_sat)
    # logKsp(LiCl,H2O, 298.15 K) = 5.148 (Table 3, eq. 6); 2e-3 covers its rounding
    assert abs((g_sat * m_sat) ** 2 * aw / (10**5.148) - 1) < 2e-3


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
    aw = water_activity(m=6)  # a_w for a molality of 6 mol/kg of NaCl
    assert round(aw, 2) == 0.76


def test_aw_LiCl_6m_25C():
    # LiCl default is now the BRGM model (Lassin et al. 2015, model 2)
    aw = water_activity("LiCl", m=6)  # LiCl, 6 mol/kg, 25°C
    assert round(aw, 2) == 0.68


def test_aw_LiCl_6m_70C():
    aw = water_activity("LiCl", m=6, T=70)  # LiCl, 6 mol/kg, 70°C
    assert round(aw, 2) == 0.70


def test_aw_LiCl_6m_293K():
    aw = water_activity("LiCl", 293, "K", m=6)  # LiCl, 6 mol/kg, 293 K
    assert round(aw, 2) == 0.68


def test_aw_LiCl_temperature_unit_consistency():
    # 298.15 K and 25°C must give the same result
    aw_C = water_activity("LiCl", T=25, m=6)
    aw_K = water_activity("LiCl", 298.15, "K", m=6)
    assert abs(aw_C - aw_K) < 1e-12


def test_aw_LiCl_infinite_dilution_raoult():
    """Raoult's law limit: a_w -> 1 at infinite dilution.

    Regression test: the former Conde (2004) LiCl formula gave a_w -> 0.9959
    instead of 1 at w -> 0. The BRGM Pitzer model is exact at dilution.
    """
    aw = water_activity("LiCl", m=1e-6)
    assert round(aw, 3) == 1.0


def test_aw_LiCl_1m_BRGM():
    """BRGM model 2 value at 1 mol/kg, 25°C (Lassin et al. 2015)."""
    aw = water_activity("LiCl", m=1)
    assert round(aw, 3) == 0.964


def test_aw_LiCl_monotonic_and_high_m():
    # a_w decreases monotonically with molality; very low at 40 mol/kg
    aws = water_activity("LiCl", m=[1, 6, 12, 20, 30])
    assert np.all(np.diff(aws) < 0)
    assert round(water_activity("LiCl", m=20), 2) == 0.12
    assert water_activity("LiCl", m=40) < 0.05


def test_aw_LiCl_250C_smoke():
    """High-temperature smoke test: a_w must stay finite and in (0, 1) at the
    upper validity limit of the model (250°C). Guards against numerical
    blow-up of the Pitzer terms / A_phi extrapolation."""
    aw = water_activity("LiCl", m=6, T=250)
    assert np.isfinite(aw)
    assert 0.0 < aw < 1.0


def test_aw_LiCl_m_c_consistency():
    """water_activity must be invariant under m -> c conversion (same density
    used both ways)."""
    m = 6.0
    c = convert(m, "m", "c", "LiCl")
    aw_m = water_activity("LiCl", m=m)
    aw_c = water_activity("LiCl", c=c)
    assert abs(aw_m - aw_c) < 1e-4


def test_aw_CaCl2_50C_iterable():
    aw = water_activity(solute="CaCl2", T=50, m=[2, 4, 6])  # iterable conc.
    assert round(aw[2], 2) == 0.45


def test_aw_KCl_3m():
    aw = water_activity(solute="KCl", m=3)  # KCl
    assert round(aw, 2) == 0.90


def test_aw_Na2SO4_sources_consistent():
    """Check different formulas are consistent"""
    aw1 = water_activity(solute="Na2SO4", m=4, source="Clegg")
    aw2 = water_activity(solute="Na2SO4", m=4, source="Steiger 2005")
    aw3 = water_activity(solute="Na2SO4", m=4, source="Steiger 2008")
    assert round(aw1, 2) == 0.85
    assert round(aw2, 2) == 0.85
    assert round(aw3, 2) == 0.85


def test_aw_CaCl2_w01():
    """Check CaCl2"""
    aw = water_activity("CaCl2", w=0.1)  # CaCl2
    assert round(aw, 2) == 0.94


def test_aw_glycerol_w02_20C():
    """Check glycerol"""
    aw = water_activity("glycerol", w=0.2, T=20)
    assert round(aw, 3) == 0.947


# ------------------ More tests on glycerol water activity -------------------


# Reference: Table 3 of Marcolli & Peter (2005), glycerol/water at 25 degC,
# given as (mole fraction of water x_H2O, measured a_w).

MARCOLLI_TABLE3 = [
    (0.1078, 0.113), (0.3189, 0.255), (0.5171, 0.448), (0.6880, 0.636),
    (0.8094, 0.783), (0.9204, 0.929), (0.9479, 0.956), (0.9864, 0.988),
]


def _w_from_xwater(x_w):
    """Convert water mole fraction to glycerol mass fraction."""
    from aquasol.constants import Mw, molar_mass
    x_g = 1.0 - x_w
    mg = molar_mass('glycerol')
    return x_g * mg / (x_g * mg + x_w * Mw)


def test_aw_glycerol_Marcolli_paper_Table3():
    """UNIFAC (Marcolli) must reproduce the paper's Table 3 a_w values (+/-0.03)."""
    for x_w, a_ref in MARCOLLI_TABLE3:
        w = _w_from_xwater(x_w)
        aw = water_activity('glycerol', w=w, T=25, source='Marcolli')
        assert abs(aw - a_ref) < 0.03, (x_w, aw, a_ref)


def test_aw_glycerol_Marcolli_limits():
    """a_w -> 1 for pure water, a_w -> 0 for pure glycerol."""
    assert water_activity('glycerol', w=0, T=25, source='Marcolli') == 1.0
    assert water_activity('glycerol', w=1, T=25, source='Marcolli') == 0.0


def test_aw_glycerol_Marcolli_array_and_monotonic():
    """w can be an array (T scalar); a_w decreases with glycerol content, in (0, 1]."""
    ws = [0.1, 0.3, 0.5, 0.7, 0.9]
    aws = water_activity('glycerol', w=ws, T=25, source='Marcolli')
    assert len(aws) == 5
    scalars = [water_activity('glycerol', w=w, T=25, source='Marcolli') for w in ws]
    assert np.allclose(aws, scalars)
    assert np.all(np.diff(aws) < 0)
    assert np.all((aws > 0) & (aws <= 1))


def test_aw_glycerol_Marcolli_vs_Zhang():
    """Marcolli (UNIFAC) and Zhang 2022 (default) agree within 5% at 25 degC."""
    for w in [0.1, 0.3, 0.5, 0.7, 0.9]:
        m = water_activity('glycerol', w=w, T=25, source='Marcolli')
        z = water_activity('glycerol', w=w, T=25, source='Zhang')
        assert abs(m / z - 1) < 0.05, (w, m, z)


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
    phi = osmotic_coefficient("LiCl", m=m)
    aw = water_activity("LiCl", m=m)
    assert abs(-math.log(aw) / (2 * m * 0.01801528) - phi) < 1e-5


def test_aw_LiCl_arrays_m_and_T():
    """Concentration may be an array (via @make_array_method on calculate);
    like the rest of the package, m and T are not passed as arrays at the
    same time (array T is covered for solubility, see test_solubility_6)."""
    aw = water_activity("LiCl", m=[1, 6, 12], T=25)
    assert len(aw) == 3 and round(aw[1], 2) == 0.68
    # scalar == array element
    assert aw[1] == water_activity("LiCl", m=6, T=25)
    # temperature still works as scalar at several T (loop, not array)
    awT = [water_activity("LiCl", m=6, T=T) for T in [0, 25, 50, 70]]
    assert round(awT[1], 2) == 0.68 and round(awT[3], 2) == 0.70


# ========================= Test Inverse Functions ===========================


def test_ac_1():  # in terms of weight fracton
    w = aw_to_conc(0.45)
    assert round(w, 2) == 0.46


def test_ac_2():  # in terms of molality
    m = aw_to_conc([0.5, 0.75], out="m")
    assert round(m[1], 1) == 6.2


def test_aw_to_conc_LiCl_aw011_50C():  # in terms of mass ratio, for LiCl, at 50°C
    # BRGM model 2: a_w = 0.11 at 50°C corresponds to m ~ 24 mol/kg,
    # i.e. a mass ratio r = m * M(LiCl) ~ 1.0 (near the solubility limit)
    r = aw_to_conc(0.11, "r", "LiCl", T=50)
    assert round(r, 1) == 1.0


def test_aw_to_conc_LiCl_roundtrip():
    # a_w -> m -> a_w round trip for LiCl with the BRGM model
    m0 = 8.0
    aw = water_activity("LiCl", m=m0)
    m1 = aw_to_conc(aw, out="m", solute="LiCl")
    assert abs(m1 - m0) < 1e-6
