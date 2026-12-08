"""Tests for the aquasol.sources registry (Source class, register, lookups)."""

import pytest

from aquasol.sources import (
    Source,
    SOURCES,
    BY_NAME,
    BY_NUMBER,
    register,
    get_source_info,
    references,
    properties_using,
    LASSIN,
    LALIBERTE,
    CHENG,
    MARCOLLI,
    IAPWS_95,
    CONDE_WATER,
)


def test_source_is_str_subclass():
    """Source must behave as a plain string (dict keys, ==, source= kwarg)."""
    assert isinstance(LASSIN, str)
    assert LASSIN == "Lassin"
    assert hash(LASSIN) == hash("Lassin")
    assert {"Lassin": 1}[LASSIN] == 1


def test_source_fields():
    assert LASSIN.number == 26
    assert LASSIN.section == "solutions"
    assert LASSIN.year == 2015
    assert "Lassin" in LASSIN.citation
    assert LASSIN.doi == "10.2475/ajs.315.3.189"
    # optional fields default to None / ""
    s = Source("Tmp")
    assert s.number is None and s.doi == "" and s.year is None


def test_registry_counts():
    assert len(SOURCES) == 40
    assert len(references("water")) == 11
    assert len(references("solutions")) == 29
    assert [s.number for s in references("water")] == list(range(1, 12))
    assert [s.number for s in references("solutions")] == list(range(1, 30))


def test_by_number_lookup():
    assert BY_NUMBER[("solutions", 26)] is LASSIN
    assert BY_NUMBER[("water", 11)] is CONDE_WATER
    assert BY_NUMBER[("water", 1)] is IAPWS_95


def test_name_collisions():
    """Shared strings map to several papers, disambiguated by number."""
    assert [s.number for s in get_source_info("Tang")] == [4, 8, 10, 21]
    assert [s.number for s in get_source_info("IAPWS")] == [1, 4, 6, 9, 10]
    assert [s.number for s in get_source_info("Clegg")] == [2, 15]
    assert get_source_info("NoSuchSource") == []


def test_named_constants():
    assert MARCOLLI.number == 29 and CHENG.number == 28
    assert LALIBERTE.number == 27 and LALIBERTE == "Laliberte"
    assert IAPWS_95 == "IAPWS" and IAPWS_95.section == "water"


def test_all_formula_sources_are_registered():
    """Every source string used by water/solutions properties must be registered."""
    from aquasol import water, solutions

    water_props = (
        water.vapor_pressure,
        water.surface_tension,
        water.density_atm,
        water.density_sat,
        water.dielectric_constant,
        water.diffusivity_in_air,
        water.viscosity,
    )
    sol_props = (
        solutions.water_activity,
        solutions.activity_coefficient,
        solutions.solubility,
        solutions.density,
        solutions.surface_tension,
        solutions.refractive_index,
        solutions.electrical_conductivity,
        solutions.viscosity,
    )
    for ppty in water_props:
        for src in ppty.sources:
            assert src in BY_NAME, (ppty.quantity, src)
    for ppty in sol_props:
        for srcs in ppty.sources.values():
            for src in srcs:
                assert src in BY_NAME, (ppty.quantity, src)


def test_properties_using():
    assert properties_using("Lassin") == {
        "water activity": ["LiCl"],
        "activity coefficient": ["LiCl"],
        "solubility": ["LiCl", "LiCl,2H2O", "LiCl,H2O"],
    }
    # a source spanning both modules
    conde = properties_using("Conde")
    assert "density (sat.)" in conde  # water module
    assert "water activity" in conde  # solutions module
    assert properties_using("NoSuchSource") == {}


def test_register_roundtrip():
    s = Source("TmpTest", number=999, section="solutions", year=2000)
    register(s)
    try:
        assert get_source_info("TmpTest") == [s]
        assert BY_NUMBER[("solutions", 999)] is s
        assert s in SOURCES
    finally:
        SOURCES.remove(s)
        BY_NAME.pop("TmpTest")
        BY_NUMBER.pop(("solutions", 999))
    assert get_source_info("TmpTest") == []
