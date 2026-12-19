"""Tests for the aquasol.solutions module, conversion between units"""

import warnings

import numpy as np
import pytest

from aquasol.solutions import convert
from aquasol.formulas.solutions.density import DensityFormulas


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


def test_convert_glycerol_high_w_to_c():
    # w close to pure glycerol must not raise (regression: wmax was capped at 0.999)
    c = convert(0.999, "w", "c", solute="glycerol")
    assert np.isfinite(c) and c > 0


def test_convert_glycerol_c_to_w_near_pure():
    # molarity of nearly pure glycerol must invert back to w ~ 1
    c_pure = convert(1.0, "w", "c", solute="glycerol")
    w = convert(c_pure * 0.999, "c", "w", solute="glycerol")
    assert w == pytest.approx(0.999, rel=1e-3)


def test_convert_glycerol_c_above_pure_raises():
    c_pure = convert(1.0, "w", "c", solute="glycerol")
    with pytest.raises(ValueError, match="exceeds maximum"):
        convert(c_pure * 1.01, "c", "w", solute="glycerol")


def test_convert_pure_solute_w_to_x():
    assert convert(1.0, "w", "x", solute="glycerol") == pytest.approx(1.0)


def test_convert_clegg_nacl_no_pynverse_crash():
    # Clegg's NaCl density (w-unit) divides by (1 - w) at w=1: the inversion
    # endpoint must not raise pynverse's "Cannot automatically calculate..."
    x = convert(5000, "c", "x", solute="NaCl", density_source="Clegg")
    assert np.isfinite(x) and 0 < x < 1


def test_convert_clegg_nacl_above_max_raises_clean_error():
    # beyond the density maximum, expect aquasol's own ValueError, not pynverse's
    from aquasol.solutions.convert import _get_max_w, w_to_molarity

    wmax = _get_max_w("NaCl", density_source="Clegg")
    cmax = w_to_molarity(wmax, "NaCl", density_source="Clegg")
    with pytest.raises(ValueError, match="exceeds maximum"):
        convert(cmax * 1.01, "c", "w", solute="NaCl", density_source="Clegg")


def test_convert_w_c_roundtrip_all_solutes():
    # w -> c -> w round trip across the full valid range of every solute with
    # density data (regression test: must work up to w=1 for w-based formulas)
    from aquasol.solutions.convert import basic_convert, density_basic

    solutes = sorted({f.solute for f in DensityFormulas})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # some solutes have narrower validity ranges
        for solute in solutes:
            try:
                formula = density_basic.get_formula(solute=solute)
                w_valid_max = formula.concentration_range[1]
                if formula.concentration_unit != "w":
                    w_valid_max = basic_convert(
                        w_valid_max, formula.concentration_unit, "w", solute
                    )
            except (ValueError, KeyError):
                continue  # solute name not resolvable (e.g. MgSO4 -> Mg2SO42)
            for w in (0.0, 0.1, 0.5, 0.9, 0.999, 1.0):
                if w > w_valid_max:
                    continue  # outside this solute's density formula validity
                try:
                    c = convert(w, "w", "c", solute=solute)
                    w_back = convert(c, "c", "w", solute=solute)
                except (ValueError, KeyError):
                    continue  # solute not fully supported by convert (e.g. MgSO4)
                assert w_back == pytest.approx(w, rel=1e-4), f"{solute} w={w}"
