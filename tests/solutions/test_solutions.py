"""Tests for the aquasol.solutions module, misc. functions and tools"""


from aquasol.solutions import density
from aquasol.solutions import surface_tension
from aquasol.solutions import refractive_index
from aquasol.solutions import electrical_conductivity

from aquasol.solutions import debye_length
from aquasol.solutions import convert

from aquasol.solutions.pores import drop_conc_from_pore_aw
from aquasol.solutions.pores import pore_aw_from_drop_conc

from aquasol.constants import molar_mass
from aquasol.constants import get_solute


# ============================== Test constants ==============================


def test_constants():
    solute = "Na2SO4"
    salt = get_solute(formula=solute)
    assert round(molar_mass(solute), 3) == 0.142  # kg / mol
    assert salt.charges == (1, -2)
    assert salt.stoichiometry == (2, 1)


# =============================== Test density ===============================


def test_rho_1():
    rho = density(w=0.1)  # NaCl solution, at mass fraction of 0.1 at 25°C.
    assert round(rho) == 1069


def test_rho_2():
    rho = density("LiCl", 300, "K", m=6)  # LiCl solution at 300K, 6 mol/kg
    assert round(rho) == 1116


def test_rho_3():
    rho = density(source="Tang", x=0.23)  # supersaturatad NaCl, Tang equation
    assert round(rho) == 1419


def test_rho_4():
    rho = density(c=5000, relative=True)  # relative density of NaCl,  5 mol/L.
    assert round(rho, 2) == 1.19


def test_rho_5():
    rho = density(w=[0.05, 0.12, 0.25])  # iterable concentration
    assert round(rho[2]) == 1186


def test_rho_Na2SO4():
    rho = density("Na2SO4", w=0.5)
    assert round(rho) == 1549


def test_rho_MgCl2():
    rho = density("MgCl2", w=0.1)
    assert round(rho) == 1082


def test_rho_KI():
    rho = density("KI", w=0.1)
    assert round(rho) == 1074


def test_rho_KCl():
    rho = density("KCl", w=0.1)
    assert round(rho) == 1061


def test_rho_CaCl2():
    rho = density("CaCl2", w=0.1)
    assert round(rho) == 1082


def test_rho_glycerol():
    rho1 = density("glycerol", w=0.1)
    rho2 = density("glycerol", w=1, T=20)
    assert round(rho1) == 1020
    assert round(rho2 / 1000, 2) == 1.26


# =========================== Test surface tension ===========================


def test_sigma_1():
    s = surface_tension(x=0.09)  # NaCl at 25°C and a mole fraction of 9%
    assert round(s, 3) == 0.080


def test_sigma_2():
    s = surface_tension("LiCl", w=0.1)  # LiCl, 25°C and weight fract. of 10%
    assert round(s, 3) == 0.076


def test_sigma_3():
    s = surface_tension("CaCl2", 20, m=6.6666)  # CaCl2, 20°C, devil molality
    assert round(s, 3) == 0.096


def test_sigma_4():
    s = surface_tension("CaCl2", 353.15, "K", c=5e3)  # CaCl2, 80°C, 5 mol/L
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
    n = refractive_index(m=3)  # molality of 6 mol/kg of NaCl
    assert round(n, 2) == 1.36


def test_n_5():
    n = refractive_index("KCl", m=1.6)  # KCl, 1.6 mol/kg, 25°C
    assert round(n, 2) == 1.35


def test_n_6():
    n = refractive_index("KCl", m=1.9, T=40)  # KCl at 40°C, 1.9 mol/kg
    assert round(n, 2) == 1.35


def test_n_7():
    n = refractive_index("KCl", 312, "K", m=1.9)  # KCl at 312K, 1.9 mol/kg
    assert round(n, 2) == 1.35


def test_n_8():
    n = refractive_index("KCl", T=22, w=[0.05, 0.1, 0.15])  # iterable conc.
    assert round(n[2], 2) == 1.36


def test_n_9():
    n = refractive_index("Na2SO4", w=0.7)
    assert round(n, 2) == 1.42


# ====================== Test electrical conductivity ========================


def test_conduc_concs():
    s1, s2, s3 = electrical_conductivity("KCl", m=[0.01, 0.1, 1])  # At 25°C
    assert round(s1, 4) == 0.1408
    assert round(s2, 3) == 1.282
    assert round(s3, 2) == 10.86


def test_conduc_temps():
    s_0, s_25, s_50 = electrical_conductivity("KCl", m=1, T=[0, 25, 50])
    assert round(s_0, 2) == 6.35
    assert round(s_25, 2) == 10.86
    assert round(s_50, 2) == 15.75


# =============================== Test convert ===============================


def test_convert_1():
    x = convert(0.4, "w", "x")  # mass fraction 0.4 into mole fraction for NaCl
    assert round(x, 2) == 0.17


def test_convert_2():
    w = convert(10, "m", "w")  # molality 10 mol/kg into mass fraction of NaCl
    assert round(w, 2) == 0.37


def test_convert_3():
    w = convert(17, "m", "w", "LiCl")  # 10 mol/kg of LiCl into mass fraction
    assert round(w, 2) == 0.42


def test_convert_4():
    x = convert(5120, "c", "x")  # 5.12 mol/m^3 to mole fraction, NaCl, 25°C
    assert round(x, 3) == 0.094


def test_convert_5():
    x = convert(3300, "c", "x", T=30)  # 3.3 mol/m^3 to x at 30°C
    assert round(x, 3) == 0.060


def test_convert_6():
    x = convert(3300, "c", "x", T=300, unit="K")  # same but at 300 K
    assert round(x, 3) == 0.060


def test_convert_7():
    x = convert(3300, "c", "x", solute="LiCl")  # LiCl at 25°C
    assert round(x, 3) == 0.060


def test_convert_8():
    x = convert([3300, 4400], "c", "x", solute="NaCl", T=40)  # iterable ok
    assert round(x[1], 3) == 0.081


def test_convert_9():
    m = convert(5305, "c", "m", density_source="Tang")  # different source
    assert round(m, 2) == 6


def test_convert_LiCl_roundtrip():
    # m -> w -> m round trip for LiCl at high concentration
    m0 = 17.0
    w = convert(m0, "m", "w", "LiCl")
    m1 = convert(w, "w", "m", "LiCl")
    assert abs(m1 - m0) < 1e-8


# ============================ Test Debye length =============================


def test_Debye_1():
    ldebye = debye_length(c=10)  # at 10mM
    assert round(ldebye / 1e-9) == 3  # 3 nm


def test_Debye_2():
    ldebye = debye_length(c=10e3, T=10)  # at 10M
    assert round(ldebye / 1e-9, 1) == 0.1  # 1 Angström


def test_Debye_3():
    ldebye = debye_length("Na2SO4", c=3000, T=10)  # sodium sulfate at 3M
    assert round(ldebye / 1e-9, 1) == 0.1  # 1 Angström


def test_Debye_LiCl():
    # Debye length decreases with concentration for LiCl too (c in mol/m^3)
    l1 = debye_length("LiCl", c=100)  # 0.1 M  -> ~1 nm
    l2 = debye_length("LiCl", c=1000)  # 1 M    -> ~0.3 nm
    l3 = debye_length("LiCl", c=0.1)  # 0.1 mM -> ~30 nm
    assert l2 < l1 < l3
    assert round(l1 / 1e-9, 0) == 1  # ~1 nm at 0.1 M
    assert round(l3 / 1e-9, 0) == 30  # ~30 nm at 0.1 mM


# ======================== Test solutions.pores module =======================


def test_aw_from_drop():
    a = pore_aw_from_drop_conc(
        w=0.185,
        solute="glycerol",
        drop_volume=1,
        pore_volume=0.2,
        T=25,
    )
    assert round(a, 2) == 0.5


def test_drop_conc_from_pore_aw():
    w = drop_conc_from_pore_aw(
        0.5,
        solute="glycerol",
        drop_volume=1,
        pore_volume=0.2,
        T=25,
        out="w",
    )
    assert round(w, 3) == 0.185
