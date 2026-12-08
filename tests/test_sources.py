"""Tests for the aquasol.sources registry (Source class, register, lookups)."""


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
    assert LASSIN.number == 24
    assert LASSIN.section == "solutions"
    assert LASSIN.year == 2015
    assert "Lassin" in LASSIN.citation
    assert LASSIN.doi == "10.2475/ajs.315.3.189"
    # optional fields default to None / ""
    s = Source("Tmp")
    assert s.number is None and s.doi == "" and s.year is None


def test_registry_counts():
    assert len(SOURCES) == 38
    assert len(references("water")) == 11
    assert len(references("solutions")) == 27
    assert [s.number for s in references("water")] == list(range(1, 12))
    assert [s.number for s in references("solutions")] == list(range(1, 28))


def test_by_number_lookup():
    assert BY_NUMBER[("solutions", 24)] is LASSIN
    assert BY_NUMBER[("water", 11)] is CONDE_WATER
    assert BY_NUMBER[("water", 1)] is IAPWS_95


def test_name_collisions():
    """Shared strings map to several papers, disambiguated by number."""
    assert [s.number for s in get_source_info("Tang")] == [4, 8]
    assert [s.number for s in get_source_info("IAPWS")] == [1, 4, 6, 9, 10]
    assert [s.number for s in get_source_info("Clegg")] == [2, 14]
    assert get_source_info("NoSuchSource") == []


def test_named_constants():
    assert MARCOLLI.number == 27 and CHENG.number == 26
    assert LALIBERTE.number == 25 and LALIBERTE == "Laliberte"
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


def test_lassin_classes_use_source_objects():
    """Lassin formula classes must use the LASSIN Source object (not a plain string),
    so that e.g. solubility.sources['LiCl,H2O'] entries carry .citation/.number."""
    from aquasol.solutions import water_activity, activity_coefficient, solubility

    for ppty, key in [
        (water_activity, "LiCl"),
        (activity_coefficient, "LiCl"),
        (solubility, "LiCl"),
        (solubility, "LiCl,H2O"),
        (solubility, "LiCl,2H2O"),
    ]:
        srcs = ppty.sources[key]
        assert LASSIN in srcs, (ppty.quantity, key)
        src = next(s for s in srcs if s == "Lassin")
        assert isinstance(src, Source)
        assert src.number == 24 and "Lassin" in src.citation and src.doi


def test_source_object_and_string_are_interchangeable():
    """source=LASSIN and source='Lassin' must give identical results (Source is a str)."""
    from aquasol.solutions import water_activity, solubility

    a1 = water_activity("LiCl", m=6, source="Lassin")
    a2 = water_activity("LiCl", m=6, source=LASSIN)
    assert a1 == a2
    s1 = solubility("LiCl,H2O", T=25, source="Lassin")
    s2 = solubility("LiCl,H2O", T=25, source=LASSIN)
    assert s1 == s2
    # default_sources still compares equal to the plain string
    assert water_activity.default_sources["LiCl"] == "Lassin"


LALIBERTE_SOLUTES = (
    "AlCl3",
    "CaCl2",
    "K2SO4",
    "KCl",
    "KI",
    "KNO3",
    "LiCl",
    "MgCl2",
    "MgSO4",
    "Na2SO4",
    "NaCl",
)


def test_laliberte_classes_use_source_objects():
    """Laliberte formula classes must use the LALIBERTE Source object for all
    11 solutes, in both density and viscosity."""
    from aquasol.solutions import density, viscosity

    for solute in LALIBERTE_SOLUTES:
        for ppty in (density, viscosity):
            srcs = ppty.sources[solute]
            assert LALIBERTE in srcs, (ppty.quantity, solute)
            src = next(s for s in srcs if s == "Laliberte")
            assert isinstance(src, Source)
            assert src.number == 25 and "Lalibert" in src.citation and src.doi


def test_laliberte_source_object_and_string_interchangeable():
    """source=LALIBERTE and source='Laliberte' give identical results."""
    from aquasol.solutions import density, viscosity

    for ppty, kw in [(density, dict(w=0.1, T=25)), (viscosity, dict(w=0.1, T=25))]:
        v1 = ppty("NaCl", source="Laliberte", **kw)
        v2 = ppty("NaCl", source=LALIBERTE, **kw)
        assert v1 == v2
    assert "Laliberte" in density.sources["NaCl"]
    assert density.default_sources["NaCl"] in density.sources["NaCl"]
