"""Registry of reference sources used by aquasol formulas.

Each formula class has a `source` attribute: a short string used as the
`source=` keyword (e.g. `'Lassin'`). This module connects those strings
to the full bibliographic references (`Source` objects), so that both the
code and the documentation (README tables) have a single source of truth.

Design notes
------------
- `Source` subclasses `str`, so it can be used anywhere a plain source
  string is expected (dict keys, `source=` comparisons, etc.). Formula
  classes may keep plain strings; registration is optional but recommended.
- Several source strings are shared by different papers (e.g. `'Tang'` is
  used for four different Tang papers, `'IAPWS'` for five IAPWS releases).
  Therefore `BY_NAME` maps each string to a *list* of `Source` objects,
  disambiguated by the property that uses them and by `number`.
- `number` is the reference number used in the README (each module --
  water / solutions -- has its own numbering, given by `section`).
- `used_for` is NOT stored here: it is derived from the property objects
  (see `properties_using` below), so it cannot drift out of sync.

Examples
--------
>>> from aquasol.sources import get_source_info, SOURCES, LASSIN
>>> get_source_info('Lassin')            # list of Source objects
>>> LASSIN.citation                      # full reference
>>> LASSIN.number                        # 26 (README number)
"""


class Source(str):
    """A source identifier (the `source=` string) carrying its reference.

    Parameters
    ----------
    name : str
        Short source string as used in the code, e.g. `'Lassin'`.
    number : int, optional
        Reference number in the README of the given `section`.
    section : str
        'water' or 'solutions' (each has its own numbering in the README).
    citation : str
        Full bibliographic reference.
    doi : str, optional
    year : int, optional
    note : str, optional
        Extra info (e.g. validity, aliases).
    """

    def __new__(
        cls,
        name,
        *,
        number=None,
        section="solutions",
        citation="",
        doi="",
        year=None,
        note="",
    ):
        obj = super().__new__(cls, name)
        obj.number = number
        obj.section = section
        obj.citation = citation
        obj.doi = doi
        obj.year = year
        obj.note = note
        return obj

    def __repr__(self):
        return f"Source({str(self)!r}, number={self.number}, section={self.section!r})"


SOURCES = []  # all registered Source objects, in registration order
BY_NAME = {}  # source string -> list of Source objects (collisions possible)
BY_NUMBER = {}  # (section, number) -> Source


def register(src):
    """Register a Source object in the global registry."""
    SOURCES.append(src)
    BY_NAME.setdefault(str(src), []).append(src)
    if src.number is not None:
        BY_NUMBER[(src.section, src.number)] = src
    return src


def get_source_info(name):
    """Return the list of Source objects registered under a source string."""
    return BY_NAME.get(name, [])


def references(section=None):
    """Return registered sources as a list, optionally filtered by section,
    ordered by README number (water and solutions have separate numberings)."""
    srcs = [s for s in SOURCES if section is None or s.section == section]
    return sorted(srcs, key=lambda s: (s.number is None, s.number))


def _default_properties():
    """All callable property objects of the package (lazy import to avoid
    circular imports)."""
    from . import water, solutions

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
    return water_props, sol_props


def properties_using(name, properties=None):
    """Return the properties (and solutes) that use a given source string.

    Derived live from the property objects, so it always matches the code.

    Parameters
    ----------
    name : str
        Source string, e.g. 'Lassin'.
    properties : tuple, optional
        (water_props, solution_props) to scan; by default all package
        properties are used.

    Returns
    -------
    dict
        {property quantity: [solutes]} ; for water properties the solute
        entry is '(pure water)'.
    """
    if properties is None:
        properties = _default_properties()
    water_props, sol_props = properties
    result = {}
    for ppty in water_props:
        if name in ppty.sources:
            result.setdefault(ppty.quantity, []).append("(pure water)")
    for ppty in sol_props:
        for solute, srcs in ppty.sources.items():
            if name in srcs:
                result.setdefault(ppty.quantity, []).append(solute)
    return {q: sorted(set(sols)) for q, sols in result.items()}


# ================================ WATER (1-11) ================================

IAPWS_95 = Source(
    "IAPWS",
    number=1,
    section="water",
    year=2002,
    citation="Wagner, W. & Pruß, A., The IAPWS Formulation 1995 for the "
    "Thermodynamic Properties of Ordinary Water Substance for General "
    "and Scientific Use. J. Phys. Chem. Ref. Data 31, 387-535 (2002).",
    doi="10.1063/1.1461289",
    note="The 'IAPWS' label is also used for other IAPWS releases: "
    "Pátek 2009 (density_atm, #4), IAPWS surface tension 2014 (#6), "
    "Huber 2009 (viscosity, #9), Archer & Wang 1990 (dielectric, #10).",
)
register(IAPWS_95)

WEXLER = Source(
    "Wexler",
    number=2,
    section="water",
    year=1971,
    citation="Wexler, A. & Greenspan, L., Vapor Pressure Equation for Water in "
    "the Range 0 to 100 °C. J. Res. NIST A 75A, 213-245 (1971).",
    doi="10.6028/jres.075A.026",
)
register(WEXLER)

BRIDGEMAN = Source(
    "Bridgeman",
    number=3,
    section="water",
    year=1964,
    citation="Bridgeman, O. C. & Aldrich, E. W., Vapor Pressure Tables for "
    "Water. J. Heat Transfer 86, 279-286 (1964).",
    doi="10.1115/1.3446825",
)
register(BRIDGEMAN)

IAPWS_ATM = Source(
    "IAPWS",
    number=4,
    section="water",
    year=2009,
    citation="Pátek, J., Hrubý, J., Klomfar, J., Součková, M. & Harvey, A. H., "
    "Reference Correlations for Thermophysical Properties of Liquid "
    "Water at 0.1 MPa. J. Phys. Chem. Ref. Data 38, 21-29 (2009).",
    doi="10.1063/1.3126689",
    note="density_atm (0.1 MPa).",
)
register(IAPWS_ATM)

KELL = Source(
    "Kell",
    number=5,
    section="water",
    year=1975,
    citation="Kell, G. S., Density, thermal expansivity, and compressibility "
    "of liquid water from 0 to 150 °C. J. Chem. Eng. Data 20, 97-105 (1975).",
    doi="10.1063/1.555567",
    note="density_atm.",
)
register(KELL)

IAPWS_SIGMA = Source(
    "IAPWS",
    number=6,
    section="water",
    year=2014,
    citation="IAPWS, Revised Release on the IAPWS Formulation for the Surface "
    "Tension of Ordinary Water Substance (2014).",
    note="surface_tension. https://iapws.org",
)
register(IAPWS_SIGMA)

MASSMAN = Source(
    "Massman",
    number=7,
    section="water",
    year=1998,
    citation="Massman, W. J., A review of the molecular diffusivities of H2O, "
    "CO2, CH4, CO, O3, SO2, NH3, N2O, NO, and NO2 in air, O2 and N2 "
    "near STP. Atmos. Environ. 32, 1111-1127 (1998).",
    doi="10.1016/S1352-2310(98)00109-7",
    note="diffusivity_in_air (default).",
)
register(MASSMAN)

MM72 = Source(
    "MM72",
    number=8,
    section="water",
    year=1972,
    citation="Marrero, T. R. & Mason, E. A., Gaseous diffusion coefficients. "
    "J. Phys. Chem. Ref. Data 1, 3-118 (1972).",
    doi="10.1063/1.1678408",
    note="diffusivity_in_air.",
)
register(MM72)

IAPWS_VISCOSITY = Source(
    "IAPWS",
    number=9,
    section="water",
    year=2009,
    citation="Huber, M. L. et al., New International Formulation for the "
    "Viscosity of H2O. J. Phys. Chem. Ref. Data 38, 101-125 (2009).",
    doi="10.1063/1.3159641",
    note="viscosity.",
)
register(IAPWS_VISCOSITY)

IAPWS_DIELECTRIC = Source(
    "IAPWS",
    number=10,
    section="water",
    year=1990,
    citation="Archer, D. G. & Wang, P., The Dielectric Constant of Water and "
    "Debye-Hückel Limiting Law Slopes. J. Phys. Chem. Ref. Data 19, "
    "371-411 (1990).",
    doi="10.1063/1.520328",
    note="dielectric_constant.",
)
register(IAPWS_DIELECTRIC)

CONDE_WATER = Source(
    "Conde",
    number=11,
    section="water",
    year=2004,
    citation="Conde, M. R., Properties of aqueous solutions of lithium and "
    "calcium chlorides: formulations for use in air conditioning "
    "equipment design. Int. J. Therm. Sci. 43, 367-382 (2004).",
    doi="10.1016/j.ijthermalsci.2003.10.007",
    note="density_sat only: same Wagner-Pruß form as #1 with slightly "
    "different coefficients (agrees within ~0.015%).",
)
register(CONDE_WATER)



# ============================== SOLUTIONS (1-29) ==============================

CONDE = Source(
    "Conde",
    number=1,
    section="solutions",
    year=2004,
    citation="Conde, M. R., Properties of aqueous solutions of lithium and "
    "calcium chlorides: formulations for use in air conditioning "
    "equipment design. Int. J. Therm. Sci. 43, 367-382 (2004).",
    doi="10.1016/j.ijthermalsci.2003.10.007",
)
register(CONDE)

CLEGG_1997 = Source(
    "Clegg",
    number=2,
    section="solutions",
    year=1997,
    citation="Clegg, S. L., Brimblecombe, P., Liang, Z. & Chan, C. K., "
    "Thermodynamic Properties of Aqueous Aerosols to High "
    "Supersaturation: II - A Model of the System Na+ Cl- NO3- SO42- "
    "H2O at 298.15 K. Aerosol Sci. Technol. 27, 345-366 (1997).",
    doi="10.1080/02786879708964464",
)
register(CLEGG_1997)

AL_GHAFRI = Source(
    "Al Ghafri",
    number=3,
    section="solutions",
    year=2012,
    citation="Al Ghafri, S., Maitland, G. C. & Trusler, J. P. M., Densities of "
    "Aqueous MgCl2(aq), CaCl2(aq), KI(aq), NaCl(aq), KCl(aq), "
    "AlCl3(aq) ... J. Chem. Eng. Data 57, 1288-1304 (2012).",
    doi="10.1021/je201687n",
)
register(AL_GHAFRI)

TANG_1996 = Source(
    "Tang",
    number=4,
    section="solutions",
    year=1996,
    citation="Tang, I. N., Chemical and size effects of hygroscopic aerosols "
    "on light scattering coefficients. J. Geophys. Res. Atmos. 101, "
    "19245-19250 (1996).",
    doi="10.1029/96JD01877",
    note="density.",
)
register(TANG_1996)

SIMION = Source(
    "Simion",
    number=5,
    section="solutions",
    year=2015,
    citation="Simion, A. I., Grigoras, C., Rosu, A.-M. & Gavrilă, L., "
    "Mathematical modelling of density and viscosity of NaCl aqueous "
    "solutions. J. Agroalimentary Process. Technol. 21, 41-52 (2015).",
)
register(SIMION)

DUTCHER = Source(
    "Dutcher",
    number=6,
    section="solutions",
    year=2010,
    citation="Dutcher, C. S., Wexler, A. S. & Clegg, S. L., Surface Tensions of "
    "Inorganic Multicomponent Aqueous Electrolyte Solutions and Melts. "
    "J. Phys. Chem. A 114, 12216-12230 (2010).",
    doi="10.1021/jp100606w",
)
register(DUTCHER)

TAN = Source(
    "Tan",
    number=7,
    section="solutions",
    year=2015,
    citation="Tan, C.-Y. & Huang, Y.-X., Dependence of Refractive Index on "
    "Concentration and Temperature in Electrolyte Solution ... "
    "J. Chem. Eng. Data 60, 2827-2833 (2015).",
    doi="10.1021/acs.jced.5b00033",
)
register(TAN)

TANG_1986 = Source(
    "Tang",
    number=8,
    section="solutions",
    year=1986,
    citation="Tang, I. N., Munkelwitz, H. R. & Wang, N., Water activity "
    "measurements with single suspended droplets: The NaCl-H2O and "
    "KCl-H2O systems. J. Colloid Interface Sci. 114, 409-415 (1986).",
    doi="10.1016/0021-9797(86)90127-7",
    note="aw / activity coeff. measurements.",
)
register(TANG_1986)

MCKEE = Source(
    "McKee",
    number=9,
    section="solutions",
    year=2009,
    citation="McKee, C. B., An Accurate Equation for the Electrolytic "
    "Conductivity of Potassium Chloride Solutions. J. Solution Chem. "
    "38, 1155-1172 (2009).",
    doi="10.1007/s10765-009-0564-8",
)
register(MCKEE)

TANG_1991 = Source(
    "Tang",
    number=10,
    section="solutions",
    year=1991,
    citation="Tang, I. N. & Munkelwitz, H. R., Simultaneous Determination of "
    "Refractive Index and Density of an Evaporating Aqueous Solution "
    "Droplet. Aerosol Sci. Technol. 15, 201-207 (1991).",
    doi="10.1080/10407829108014036",
    note="density.",
)
register(TANG_1991)

STEIGER_2022 = Source(
    "Steiger",
    number=11,
    section="solutions",
    year=2022,
    citation="Talreja-Muthreja, T., Linnow, K., Enke, D. & Steiger, M., "
    "Deliquescence of NaCl Confined in Nanoporous Silica. Langmuir 38, "
    "10963-10974 (2022).",
    doi="10.1021/acs.langmuir.2c00745",
    note="registered under the string 'Steiger'.",
)
register(STEIGER_2022)

STEIGER_2005 = Source(
    "Steiger 2005",
    number=12,
    section="solutions",
    year=2005,
    citation="Steiger, M., Crystal growth in porous materials-I: The "
    "crystallization pressure of large crystals. J. Crystal Growth "
    "282, 455-469 (2005).",
    doi="10.1016/j.jcrysgro.2005.04.010",
)
register(STEIGER_2005)

STEIGER_2008 = Source(
    "Steiger 2008",
    number=13,
    section="solutions",
    year=2008,
    citation="Steiger, M., Kiekbusch, J. & Nicolai, An improved model "
    "incorporating Pitzer's equations ... Construction and Building "
    "Materials 22, 1841-1850 (2008).",
    doi="10.1016/j.conbuildmat.2008.01.009",
)
register(STEIGER_2008)

KRUMGALZ = Source(
    "Krumgalz",
    number=14,
    section="solutions",
    year=1996,
    citation="Krumgalz, B. S., Pogorelsky, R. & Pitzer, K. S., Volumetric "
    "Properties of Single Aqueous Electrolytes ... J. Phys. Chem. "
    "Ref. Data 25, 663-689 (1996).",
    doi="10.1063/1.694540",
)
register(KRUMGALZ)

CLEGG_2011 = Source(
    "Clegg",
    number=15,
    section="solutions",
    year=2011,
    citation="Clegg, S. L. & Wexler, A. S., Densities and Apparent Molar "
    "Volumes of Atmospherically Important Electrolyte Solutions. 1. "
    "J. Phys. Chem. A 115, 3393-3460 (2011).",
    doi="10.1021/jp204806k",
    note="same 'Clegg' string as #2.",
)
register(CLEGG_2011)

SPARROW = Source(
    "Sparrow",
    number=16,
    section="solutions",
    year=2003,
    citation="Sparrow, B. S., Empirical equations for the thermodynamic "
    "properties of aqueous sodium chloride. Desalination 159, 161-170 "
    "(2003).",
    doi="10.1016/S0008-4034(03)00062-9",
)
register(SPARROW)

CRC_HANDBOOK = Source(
    "CRC Handbook",
    number=17,
    section="solutions",
    year=2023,
    citation="CRC Handbook of Chemistry and Physics: A Ready-Reference Book of "
    "Chemical and Physical Data. (CRC Press, 2023).",
)
register(CRC_HANDBOOK)

DUVALL = Source(
    "Duvall",
    number=18,
    section="solutions",
    year=2001,
    citation="Duvall, K. N., Dirksen, J. A. & Ring, T. A., Ostwald-Meyers "
    "Metastable Region in LiBr Crystallization. J. Colloid Interface "
    "Sci. 239, 391-398 (2001).",
    doi="10.1016/S0021-9797(01)00024-6",
)
register(DUVALL)

PATIL = Source(
    "Patil",
    number=19,
    section="solutions",
    year=1990,
    citation="Patil, K. R., Tripathi, A. D., Pathak, G. & Katti, S. S., "
    "Thermodynamic Properties of Aqueous Electrolyte Solutions. 1. "
    "Vapor Pressure of Aqueous Solutions of LiCl, LiBr, and LiI. "
    "J. Chem. Eng. Data 35, 166-168 (1990).",
    doi="10.1021/je00061a033",
)
register(PATIL)

PITZER = Source(
    "Pitzer",
    number=20,
    section="solutions",
    year=1973,
    citation="Pitzer, K. S. & Mayorga, G., Thermodynamics of electrolytes. II. "
    "Activity and osmotic coefficients for strong electrolytes ... "
    "J. Phys. Chem. 77, 2300-2308 (1973).",
    doi="10.1021/j100352a027",
)
register(PITZER)

TANG_1997 = Source(
    "Tang",
    number=21,
    section="solutions",
    year=1997,
    citation="Tang, I. N., Thermodynamic and optical properties of mixed-salt "
    "aerosols of atmospheric importance. J. Geophys. Res. 102, "
    "1883-1893 (1997).",
    doi="10.1029/97JD01111",
    note="refractive index.",
)
register(TANG_1997)

ZHANG = Source(
    "Zhang",
    number=22,
    section="solutions",
    year=2022,
    citation="Zhang, L., Grace, P. M. & Sun, D.-W., An accurate water activity "
    "model for glycerol solutions ... Drying Technology 40, 2404-2413 "
    "(2022).",
    doi="10.1080/02786826.2021.2019884",
)
register(ZHANG)

VOLK = Source(
    "Volk",
    number=23,
    section="solutions",
    year=2018,
    citation="Volk, A. & Kähler, C. J., Density model for aqueous glycerol "
    "solutions. Exp. Fluids 59, 75 (2018).",
    doi="10.1007/s00397-018-1081-2",
)
register(VOLK)

MAO_DUAN = Source(
    "Mao&Duan",
    number=24,
    section="solutions",
    year=2009,
    citation="Mao, S. & Duan, Z., The Viscosity of Aqueous Alkali-Chloride "
    "Solutions up to 623 K, 1,000 bar, and High Ionic Strength. "
    "Int. J. Thermophys. 30, 1510-1523 (2009).",
    doi="10.1007/s10765-009-0603-3",
)
register(MAO_DUAN)

TAKAMURA = Source(
    "Takamura",
    number=25,
    section="solutions",
    year=2012,
    citation="Takamura, K., Fischer, H. & Morrow, N. R., Physical properties of "
    "aqueous glycerol solutions. J. Petrol. Sci. Eng. 98-99, 50-60 "
    "(2012).",
    doi="10.1016/j.jpetrolsci.2011.11.004",
)
register(TAKAMURA)

LASSIN = Source(
    "Lassin",
    number=26,
    section="solutions",
    year=2015,
    citation="Lassin, A., Christov, C., André, L. & Azaroual, M., A "
    "thermodynamic model of aqueous electrolyte solution behavior and "
    "solid-liquid equilibrium in the Li-H-Na-K-Cl-OH-H2O system ... "
    "Am. J. Sci. 315, 189-214 (2015).",
    doi="10.2475/ajs.315.3.189",
)
register(LASSIN)

LALIBERTE = Source(
    "Laliberte",
    number=27,
    section="solutions",
    year=2009,
    citation="Laliberté, M., A Model for Calculating the Heat Capacity of "
    "Aqueous Solutions, with Updated Density and Viscosity Data. "
    "J. Chem. Eng. Data 54, 1725-1760 (2009).",
    doi="10.1021/je8008123",
)
register(LALIBERTE)

CHENG = Source(
    "Cheng",
    number=28,
    section="solutions",
    year=2008,
    citation="Cheng, N.-S., Formula for the Viscosity of a Glycerol-Water "
    "Mixture. Ind. Eng. Chem. Res. 47, 3285-3288 (2008).",
    doi="10.1021/ie071349z",
)
register(CHENG)

MARCOLLI = Source(
    "Marcolli",
    number=29,
    section="solutions",
    year=2005,
    citation="Marcolli, C. & Peter, T., Water activity in polyol/water systems: "
    "new UNIFAC parameterization. Atmos. Chem. Phys. 5, 1545-1555 "
    "(2005).",
    doi="10.5194/acp-5-1545-2005",
)
register(MARCOLLI)
