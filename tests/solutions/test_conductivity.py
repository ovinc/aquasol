"""Tests for the aquasol.solutions electrical_conductivity module"""

import pytest
import numpy as np
from aquasol.solutions import electrical_conductivity
from aquasol.sources import get_source_info
from aquasol.formulas.solutions.electrical_conductivity.NaCl import (
    ElectricalConductivity_NaCl_Wadsworth,
)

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


# ============================ Wadsworth formula =============================

# Reference values from Wadsworth 2012, Eq. 8b (25 °C), kappa in mS/cm
REF_25C = {0.1: 10.68, 1.0: 85.70, 5.0: 247.5}  # mol/L -> mS/cm


def test_source_registered():
    infos = get_source_info("Wadsworth")
    assert len(infos) == 1 and infos[0].number is not None
    assert infos[0].citation.doi == "10.1007/s10953-012-9823-6"


def test_coefficients_at_25C():
    """S(25 °C) must be +97958 (paper Eq. 8b); printed Table 2 S row has sign typos."""
    f = ElectricalConductivity_NaCl_Wadsworth()
    co = f._coeffs(25.0)
    assert co["S"] == pytest.approx(97958, rel=1e-3)
    assert co["Lambda0"] == pytest.approx(126619, rel=1e-3)


@pytest.mark.parametrize("c_molL, ref_mScm", REF_25C.items())
def test_values_25C(c_molL, ref_mScm):
    """kappa at 25 °C vs paper Eq. 8b (c given in mol/m^3, as aquasol uses)."""
    f = ElectricalConductivity_NaCl_Wadsworth()
    kappa_Sm = f.calculate(c=c_molL * 1000.0, T=25.0)  # mol/m^3 -> S/m
    assert kappa_Sm == pytest.approx(ref_mScm / 10.0, rel=2e-3)  # mS/cm -> S/m


def test_property_call_and_array():
    # via the property object, c in mol/m^3: 1 M NaCl at 25 °C -> ~8.57 S/m
    k1 = electrical_conductivity("NaCl", c=1000.0, T=25, source="Wadsworth")
    assert k1 == pytest.approx(8.57, rel=2e-3)
    # array input
    ks = electrical_conductivity("NaCl", c=[100.0, 1000.0], T=25, source="Wadsworth")
    assert np.allclose(ks, [1.068, 8.57], rtol=2e-3)


def test_zero_concentration():
    f = ElectricalConductivity_NaCl_Wadsworth()
    assert f.calculate(c=0.0, T=25.0) == 0.0
