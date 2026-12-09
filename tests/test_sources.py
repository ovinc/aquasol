"""Tests for the aquasol.sources registry (Source/Citation classes, registry)."""

import pytest

from aquasol.sources import (
    Citation,
    Source,
    SOURCES,
    BY_NAME,
    BY_NUMBER,
    REPR_MAX_LEN,
    register,
    get_source_info,
    references,
    properties_using,
    LASSIN,
    LALIBERTE,
    CHENG,
    MARCOLLI,
    IAPWS_95,
    IAPWS_SIGMA,
    CONDE,
    CONDE_WATER,
    conde_citation,
)

# (source constant, expected README number, section, expected source string)
NAMED_SOURCES = [
    (LASSIN, 24, "solutions", "Lassin"),
    (LALIBERTE, 25, "solutions", "Laliberte"),
    (CHENG, 26, "solutions", "Cheng"),
    (MARCOLLI, 27, "solutions", "Marcolli"),
    (IAPWS_95, 1, "water", "IAPWS"),
    (CONDE_WATER, 11, "water", "Conde"),
    (CONDE, 1, "solutions", "Conde"),
]


# ----------------------------- Source / str behavior -----------------------------

def test_source_is_str_subclass():
    """Source must behave as a plain string (dict keys, ==, source= kwarg)."""
    assert isinstance(LASSIN, str)
    assert LASSIN == "Lassin"
    assert hash(LASSIN) == hash("Lassin")
    assert {"Lassin": 1}[LASSIN] == 1


@pytest.mark.parametrize("src, number, section, string", NAMED_SOURCES)
def test_named_source_fields(src, number, section, string):
    assert src == string
    assert src.number == number
    assert src.section == section
    assert isinstance(src.citation, Citation)


def test_source_defaults():
    s = Source("Tmp")
    assert s.number is None and s.section == "solutions"
    assert isinstance(s.citation, Citation)
    assert s.citation.doi == "" and s.citation.year is None
    assert s.note == ""


# ----------------------------- Citation formatting -------------------------------

def test_citation_autoformat_article():
    c = Citation(
        authors="Marcolli, C. & Peter, T.",
        title="Water activity in polyol/water systems",
        publication="Atmospheric Chemistry and Physics",
        volume="5", pages="1545-1555", year=2005, doi="10.5194/acp-5-1545-2005",
    )
    assert str(c) == (
        "Marcolli, C. & Peter, T., Water activity in polyol/water systems. "
        "Atmospheric Chemistry and Physics 5, 1545-1555 (2005)."
    )
    assert str(c) != c.md
    assert "*Water activity in polyol/water systems*" in c.md


def test_citation_raw_and_extra():
    c = Citation(raw="CRC Handbook of Chemistry and Physics. (CRC Press, 2023).",
                 edition="103rd")
    assert str(c) == "CRC Handbook of Chemistry and Physics. (CRC Press, 2023)."
    assert c.md == str(c)  # no title -> no italics
    c2 = Citation(authors="X", title="T", publication="J", year=2000, url="http://x")
    assert str(c2).endswith("url: http://x.")


def test_citation_md_of_registered_source():
    assert LASSIN.citation_md == LASSIN.citation.md
    assert "Lassin" in str(LASSIN.citation)
    assert LASSIN.citation.doi == "10.2475/ajs.315.3.189"
    assert LASSIN.citation.year == 2015
    assert "*A thermodynamic model" in LASSIN.citation_md


def test_shared_citation():
    """One Citation object can be shared by several Source objects (Conde)."""
    assert CONDE.citation is CONDE_WATER.citation is conde_citation
    assert CONDE.number == 1 and CONDE_WATER.number == 11


# ----------------------------- repr ----------------------------------------------


@pytest.mark.parametrize("src, number, section, string", NAMED_SOURCES)
def test_source_repr(src, number, section, string):
    r = repr(src)
    assert r.startswith(f'"{string}" [{number}]{string}')
    assert len(r) <= REPR_MAX_LEN


def test_source_repr_truncates_title():
    r = repr(MARCOLLI)
    assert r == '"Marcolli" [27]Marcolli2005 (Water activity in polyol/wate…)'
    assert r.endswith("…)")


def test_source_repr_without_title():
    # raw citation (no title/year fields): just '"Name" [n]Name'
    assert repr(IAPWS_SIGMA) == '"IAPWS" [6]IAPWS'


# ----------------------------- registry ------------------------------------------


def test_registry_structure():
    """Invariants that hold however many sources are registered:
    numbers are contiguous from 1 and unique per section, every source has
    a section and a citation, and BY_NUMBER covers all numbered sources."""
    for section in ("water", "solutions"):
        nums = [s.number for s in references(section)]
        assert nums == list(range(1, len(nums) + 1)), section  # contiguous, unique
    assert len(references()) == len(SOURCES)
    assert len(BY_NUMBER) == sum(1 for s in SOURCES if s.number is not None)
    for s in SOURCES:
        assert s.section in ("water", "solutions")
        assert isinstance(s.citation, Citation) and str(s.citation)


def test_by_number_lookup():
    assert BY_NUMBER[("solutions", 24)] is LASSIN
    assert BY_NUMBER[("water", 11)] is CONDE_WATER
    assert BY_NUMBER[("water", 1)] is IAPWS_95
    assert BY_NUMBER[("solutions", 1)] is CONDE


def test_name_collisions():
    """Shared strings map to several papers, disambiguated by number."""
    assert [s.number for s in get_source_info("Tang")] == [4, 8]
    assert [s.number for s in get_source_info("IAPWS")] == [1, 4, 6, 9, 10]
    assert [s.number for s in get_source_info("Clegg")] == [2, 14]
    assert get_source_info("NoSuchSource") == []


def test_register_roundtrip():
    s = Source("TmpTest", number=999, section="solutions",
               citation=Citation(year=2000))
    register(s)
    try:
        assert get_source_info("TmpTest") == [s]
        assert BY_NUMBER[("solutions", 999)] is s
        assert s in SOURCES
        assert s.citation.year == 2000
    finally:
        SOURCES.remove(s)
        BY_NAME.pop("TmpTest")
        BY_NUMBER.pop(("solutions", 999))
    assert get_source_info("TmpTest") == []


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


def test_all_formula_sources_are_registered():
    """Every source string used by water/solutions properties must be registered."""
    from aquasol import water, solutions

    water_props = (
        water.vapor_pressure, water.surface_tension, water.density_atm,
        water.density_sat, water.dielectric_constant,
        water.diffusivity_in_air, water.viscosity,
    )
    sol_props = (
        solutions.water_activity, solutions.activity_coefficient,
        solutions.solubility, solutions.density, solutions.surface_tension,
        solutions.refractive_index, solutions.electrical_conductivity,
        solutions.viscosity,
    )
    for ppty in water_props:
        for src in ppty.sources:
            assert src in BY_NAME, (ppty.quantity, src)
    for ppty in sol_props:
        for srcs in ppty.sources.values():
            for src in srcs:
                assert src in BY_NAME, (ppty.quantity, src)


# ------------- formula classes use Source objects (needs migrated package) -------

LALIBERTE_SOLUTES = (
    "AlCl3", "CaCl2", "K2SO4", "KCl", "KI", "KNO3",
    "LiCl", "MgCl2", "MgSO4", "Na2SO4", "NaCl",
)


@pytest.mark.parametrize(
    "ppty_name, key, source_obj, number",
    [
        ("water_activity", "LiCl", LASSIN, 24),
        ("activity_coefficient", "LiCl", LASSIN, 24),
        ("solubility", "LiCl", LASSIN, 24),
        ("solubility", "LiCl,H2O", LASSIN, 24),
        ("solubility", "LiCl,2H2O", LASSIN, 24),
    ]
    + [("density", s, LALIBERTE, 25) for s in LALIBERTE_SOLUTES]
    + [("viscosity", s, LALIBERTE, 25) for s in LALIBERTE_SOLUTES],
)
def test_formula_classes_use_source_objects(ppty_name, key, source_obj, number):
    """Formula classes must use the Source object (not a plain string), so that
    e.g. solubility.sources['LiCl,H2O'] entries carry .citation/.number."""
    from aquasol import solutions

    ppty = getattr(solutions, ppty_name)
    srcs = ppty.sources[key]
    assert source_obj in srcs, (ppty.quantity, key)
    src = next(s for s in srcs if s == source_obj)
    assert isinstance(src, Source)
    assert src.number == number
    assert isinstance(src.citation, Citation) and src.citation.doi


@pytest.mark.parametrize(
    "ppty_name, call_kwargs",
    [
        ("water_activity", dict(solute="LiCl", m=6)),
        ("solubility", dict(crystal="LiCl,H2O", T=25)),
        ("density", dict(solute="NaCl", w=0.1, T=25)),
        ("viscosity", dict(solute="NaCl", w=0.1, T=25)),
    ],
)
def test_source_object_and_string_interchangeable(ppty_name, call_kwargs):
    """source=SOURCE and source='string' must give identical results."""
    from aquasol import solutions

    ppty = getattr(solutions, ppty_name)
    solute = call_kwargs.get("solute") or call_kwargs.get("crystal")
    string = ppty.default_sources[solute]
    v1 = ppty(source=string, **call_kwargs)
    v2 = ppty(source=next(s for s in ppty.sources[solute] if s == string), **call_kwargs)
    assert v1 == v2
