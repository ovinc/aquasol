"""Tests for the aquasol.solutions module."""


from aquasol.solutions import water_activity
from aquasol.solutions import solubility
from aquasol.solutions import aw_saturated



def test_solubility_1():
    m_sat = solubility()  # solubility (molality) of NaCl at 25°C
    assert round(m_sat, 2) == 6.15


def test_solubility_2():
    m_sat = solubility(T=40)  # solubility (molality) of NaCl at 40°C
    assert round(m_sat, 2) == 6.22


def test_solubility_3():
    x_sat = solubility(out="x")  # solubility (mole fraction) of NaCl at 25°C
    assert round(x_sat, 2) == 0.1


def test_solubility_4():
    c_sat = solubility(out="c")  # solubility (molarity) of NaCl at 25°C
    assert round(c_sat / 1000, 1) == 5.4


def test_solubility_6():
    m_sat = solubility(T=[10, 15, 20, 25, 30])  # iterables accepted too
    assert round(m_sat[-2], 2) == 6.15


def test_solubility_7():
    """Must correspond to CRC Handbook values"""
    m_sat_10 = solubility(T=10, source="CRC Handbook")
    m_sat_40 = solubility(T=40, source="CRC Handbook")
    assert round(m_sat_10, 2) == 6.11
    assert round(m_sat_40, 2) == 6.22


def test_solubility_LiCl_CRC():
    """LiCl solubility, CRC Handbook values (explicit source)"""
    m_sat_10 = solubility("LiCl", T=10, source="CRC Handbook")
    m_sat_25 = solubility("LiCl", T=25, source="CRC Handbook")
    assert round(m_sat_10, 3) == 19.296
    assert round(m_sat_25, 3) == 19.935


def test_solubility_LiCl_BRGM_phases():
    """LiCl solubility with the BRGM model (Lassin et al. 2015, model 2).

    There is no phase dispatcher in aquasol: the crystal phase must be stated
    explicitly. Plain 'LiCl' means anhydrous LiCl(cr) at any T.
    Model values: ~17.8 mol/kg at 10°C (LiCl.2H2O), ~20.2 mol/kg at 25°C
    (LiCl.H2O); experimental values are 17.4 and 19.9 mol/kg respectively.
    """
    m_sat_10 = solubility("LiCl,2H2O", T=10)  # explicit dihydrate phase
    m_sat_25 = solubility("LiCl,H2O", T=25)  # explicit monohydrate phase
    assert 17.0 < m_sat_10 < 18.5
    assert 20.0 < m_sat_25 < 21.0
    # plain 'LiCl' = anhydrous LiCl(cr), even below its stability zone
    assert 23.0 < solubility("LiCl", T=10) < 24.0


def test_solubility_LiCl_CRC_vs_BRGM():
    """CRC Handbook (experimental) vs Lassin BRGM model 2 solubility at 25°C.

    CRC gives 19.935 mol/kg; model 2 gives ~20.2 mol/kg (+1.2%), the expected
    offset of the fitted model (paper's solubility fit scatter sigma ~ 0.2).
    Lassin model 1 would give 19.93 m but is limited to < 37 mol/kg and
    < 220°C and its saturation a_w is ~13% below experiment (Table 6), so
    model 2 remains the default. Use source='CRC Handbook' when the
    experimental value is needed.
    """
    m_crc = solubility("LiCl", T=25, source="CRC Handbook")
    m_brgm = solubility("LiCl,H2O", T=25)  # explicit monohydrate phase
    assert round(m_crc, 3) == 19.935
    assert 20.0 < m_brgm < 21.0
    assert m_brgm > m_crc  # model 2 runs slightly high at 25°C


def test_aw_saturated_LiCl_vs_experimental_DRH():
    """Saturation a_w of LiCl at 25°C. Lassin Table 6 model 2 gives DRH =
    11.68% (a_w = 0.1168), experimental DRH is 11.05-11.3% (0.1105-0.113);
    this implementation reproduces the paper's model-2 value. Model 1 gives
    0.0958, further from experiment. For the measured value, use 0.1105-0.113.
    """
    aw = aw_saturated("LiCl,H2O", T=25)  # explicit monohydrate phase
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
    s1 = solubility("LiCl,2H2O", T=T1)
    s2 = solubility("LiCl,H2O", T=T1)
    assert abs(s1 - s2) < 0.05
    assert abs(s1 - 19.88) < 0.05

    T2 = 98.08
    s3 = solubility("LiCl,H2O", T=T2)
    s4 = solubility("LiCl", T=T2)
    assert abs(s3 - s4) < 0.05
    assert abs(s4 - 30.14) < 0.05
    # anhydrous LiCl(cr) above the transition, m_sat ~ 33 mol/kg at 150°C
    assert 32.0 < solubility("LiCl", T=150) < 35.0


def test_solubility_LiCl_hydrate_values():
    """BRGM model 2 solubility of the individual hydrate phases."""
    assert 16.0 < solubility("LiCl,2H2O", T=0) < 17.5  # ~16.6 mol/kg
    assert 17.0 < solubility("LiCl,2H2O", T=10) < 18.5  # ~17.8 mol/kg
    assert 20.0 < solubility("LiCl,H2O", T=25) < 21.0  # ~20.2 mol/kg
    assert 21.5 < solubility("LiCl,H2O", T=50) < 22.5  # ~21.9 mol/kg
    assert 29.5 < solubility("LiCl", T=96.97) < 30.5  # ~30.1 mol/kg


def test_solubility_KCl():
    s1 = solubility("KCl", out="w", T=290, unit="K")
    s2 = solubility("KCl", out="m", T=45)
    assert round(s1, 2) == 0.25
    assert round(s2, 1) == 5.6


def test_solubility_Na2SO4():
    T = 32.38  # This is the point of equilibrium thenardite/mirabilite
    s1 = solubility("Na2SO4", out="m", T=T)
    s2 = solubility("Na2SO4,10H2O", out="m", T=T)
    assert round(s1, 2) == round(s2, 2) == 3.51


def test_solubility_Halite():
    T = 0.1  # This is the point of equilibrium halite/hydrohalite
    s1 = solubility("NaCl", out="m", T=T)
    s2 = solubility("NaCl,2H2O", out="m", T=T)
    assert round(s1, 2) == round(s2, 2) == 6.10


def test_solubility_LiBr():
    # solubiliity at 25°C
    assert round(solubility("LiBr,2H2O")) == 21

    # equilibrium dihydrate/trihydrate
    T = 5.7
    sa1 = solubility("LiBr,2H2O", T=T)
    sa2 = solubility("LiBr,3H2O", T=T)
    assert round(sa1, 1) == round(sa2, 1)

    # equilibrium dihydrate/monohydrate
    T = 34.6
    sb1 = solubility("LiBr,2H2O", T=T)
    sb2 = solubility("LiBr,H2O", T=T)
    assert round(sb1, 1) == round(sb2, 1)


# ------------------------- Extensions of solubility -------------------------


def test_aw_saturated_NaCl():
    aw_sat_25 = aw_saturated()  # NaCl at 25°C
    aw_sat_07 = aw_saturated(T=7)  # NaCl at 7°C
    assert round(100 * aw_sat_25, 1) == 75.3
    assert round(100 * aw_sat_07, 1) == 75.7


def test_aw_saturated_KCl():
    aw_sat_25 = aw_saturated("KCl")  # KCl at 25°C
    aw_sat_10 = aw_saturated("KCl", T=10)  # KCl at 10°C
    assert round(100 * aw_sat_25) == 84
    assert round(100 * aw_sat_10) == 87


def test_aw_saturated_LiCl_DRH_trend():
    """DRH of saturated LiCl has a minimum near the dihydrate/monohydrate
    transition (meeting point of the curves at 19.78°C; paper Table 4:
    20.94°C): model 2 values ~0.125 at 10°C, ~0.116 at 25°C,
    ~0.130 at 50°C, so it is NOT monotonic in T."""
    aw10 = aw_saturated("LiCl,2H2O", T=10)  # explicit dihydrate phase
    aw25 = aw_saturated("LiCl,H2O", T=25)  # explicit monohydrate phase
    aw50 = aw_saturated("LiCl,H2O", T=50)
    assert aw25 < aw10
    assert aw25 < aw50
    assert 0.11 < aw25 < 0.13


def test_aw_saturated_LiCl_BRGM():
    """LiCl saturated solution, BRGM model 2 default.

    Lassin et al. (2015) Table 6: model 2 DRH = 11.68% at 25°C
    (experimental: 11.05-11.3%); this implementation gives ~11.6%.
    """
    aw_sat_25 = aw_saturated("LiCl,H2O")  # LiCl.H2O at 25°C
    aw_sat_10 = aw_saturated("LiCl,2H2O", T=10)  # LiCl.2H2O at 10°C
    assert 0.11 < aw_sat_25 < 0.13
    assert 0.12 < aw_sat_10 < 0.14

    # consistency with water_activity at the solubility limit
    m_sat = solubility("LiCl,H2O", T=25)
    assert abs(aw_sat_25 - water_activity("LiCl", m=m_sat)) < 1e-6
