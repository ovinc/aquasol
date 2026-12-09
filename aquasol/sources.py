"""Registry of reference sources used by aquasol formulas.

Each formula class has a `source` attribute: a short string used as the
`source=` keyword (e.g. `'Lassin'`). This module connects those strings
to structured bibliographic references, so that both the code and the
documentation (README tables) have a single source of truth.

Design notes
------------
- `Citation` describes any literature reference with structured fields
  (authors, title, publication, volume, pages, year, doi, ...) and
  auto-formats itself to plain text (`str(cit)`) or markdown (`cit.md`,
  with the title in italics). `raw=` gives a full override for sources
  that don't fit the article mold (handbooks, IAPWS releases, reports).
  Citations are defined separately from sources (`x_citation = Citation(...)`),
  so a single citation can be shared by several sources (e.g. Conde is both
  water #11 and solutions #1).
- `Source` subclasses `str`: it is the in-code identifier and carries
  the README `number`/`section` plus its `Citation`. Being a `str`,
  it can be used anywhere a plain source string is expected (dict keys,
  `source=` comparisons, etc.). Its repr is compact, e.g.
  `Marcolli2005[Water activity in polyol/water…]` (truncated to
  `REPR_MAX_LEN` characters).
- Several source strings are shared by different papers (e.g. `'Tang'`,
  `'IAPWS'`, `'Clegg'`). Therefore `BY_NAME` maps each string to a
  *list* of `Source` objects, disambiguated by `number`.
- `number` is the reference number used in the README (each module --
  water / solutions -- has its own numbering, given by `section`).
- "used for" tags are NOT stored here: they are derived live from the
  property objects (see `properties_using`), so they cannot drift out of
  sync with the code.

Examples
--------
>>> from aquasol.sources import get_source_info, references, MARCOLLI
>>> get_source_info('Lassin')            # list of Source objects
>>> repr(MARCOLLI)                       # compact repr with truncated title
>>> references('solutions')[0].citation.md   # markdown citation of source #1
"""

REPR_MAX_LEN = 60  # max length of repr(Source)


class Citation:
    """A literature reference with structured fields, auto-formatted.

    Parameters
    ----------
    authors, title, publication, volume, pages, year, doi, note : str
        Bibliographic fields. `publication` is the journal/book/institution.
    raw : str, optional
        Full citation override, used as-is (for handbooks, reports, ...).
    **extra
        Any other field (edition, publisher, url, ...), appended at the end
        as 'key: value.'.
    """

    def __init__(
        self,
        authors="",
        title="",
        publication="",
        volume="",
        pages="",
        year=None,
        doi="",
        note="",
        raw="",
        **extra,
    ):
        self.authors = authors
        self.title = title
        self.publication = publication
        self.volume = volume
        self.pages = pages
        self.year = year
        self.doi = doi
        self.note = note
        self.raw = raw
        self.extra = extra

    def __str__(self):
        """Plain text: 'Authors, Title. Publication volume, pages (year).'"""
        if self.raw:
            return self.raw
        head = f"{self.authors}, {self.title}." if self.title else f"{self.authors}."
        pub = self.publication
        if self.volume:
            pub += f" {self.volume}"
        if self.pages:
            pub += f", {self.pages}"
        if self.year:
            pub += f" ({self.year})"
        tail = " ".join(f"{k}: {v}." for k, v in self.extra.items())
        out = f"{head} {pub}." if pub else head
        return " ".join(x for x in (out, tail) if x)

    @property
    def md(self):
        """Markdown version of the citation: title in italics."""
        s = str(self)
        if self.title and self.title in s:
            s = s.replace(self.title, f"*{self.title}*", 1)
        return s

    def __repr__(self):
        return f"Citation({str(self)!r})"


class Source(str):
    """A source identifier within aquasol (the `source=` string) + its reference.

    Parameters
    ----------
    name : str
        Short source string as used in the code, e.g. `'Lassin'`.
    number : int, optional
        Reference number in the README of the given `section`.
    section : str
        'water' or 'solutions' (each has its own numbering in the README).
    citation : Citation
        The bibliographic reference.
    note : str, optional
        Extra info about usage in aquasol (e.g. validity, aliases, merges).
    """

    def __new__(cls, name, *, number=None, section="solutions", citation=None, note=""):
        obj = super().__new__(cls, name)
        obj.number = number
        obj.section = section
        obj.citation = citation if citation is not None else Citation()
        obj.note = note
        return obj

    @property
    def citation_md(self):
        """Markdown citation (title in italics), for README output."""
        return self.citation.md

    def __repr__(self):
        """Compact repr, e.g. '"Lassin" [24]Lassin2015 (A thermodynamic model…)'.

        Shows the source string used in aquasol (``source=``), the README
        number, name+year, and the title in parentheses. The title is
        truncated so that the whole repr does not exceed ``REPR_MAX_LEN``
        characters.
        """
        num = f" [{self.number}]" if self.number is not None else ""
        year = self.citation.year or ""
        head = f'"{self}"{num}{self}{year}'
        title = self.citation.title or ""
        if not title:
            return head
        max_title = REPR_MAX_LEN - len(head) - 3  # space + parentheses
        if len(title) > max_title:
            title = title[: max(0, max_title - 1)] + "…"
        return f"{head} ({title})"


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


def _source_match(name, src):
    """True if `src` is the same source as `name` (by number+section for
    Source objects, else by string)."""
    if isinstance(name, Source) and name.number is not None:
        return (isinstance(src, Source) and src.number == name.number
                and src.section == name.section)
    return str(name) == str(src)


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
        if any(_source_match(name, s) for s in ppty.sources):
            result.setdefault(ppty.quantity, []).append("(pure water)")
    for ppty in sol_props:
        for solute, srcs in ppty.sources.items():
            if any(_source_match(name, s) for s in srcs):
                result.setdefault(ppty.quantity, []).append(solute)
    return {q: sorted(set(sols)) for q, sols in result.items()}


# ================================== WATER ===================================

iapws_95_citation = Citation(
    authors="Wagner, W. & Pruß, A.",
    title="The IAPWS Formulation 1995 for the Thermodynamic Properties of "
    "Ordinary Water Substance for General and Scientific Use",
    publication="Journal of Physical and Chemical Reference Data",
    volume="31",
    pages="387-535",
    year=2002,
    doi="10.1063/1.1461289",
)
IAPWS_95 = Source(
    "IAPWS",
    number=1,
    section="water",
    citation=iapws_95_citation,
    note="The 'IAPWS' label is also used for other IAPWS releases: "
    "Pátek 2009 (density_atm, #4), IAPWS surface tension 2014 (#6), "
    "Huber 2009 (viscosity, #9), Archer & Wang 1990 (dielectric, #10).",
)
register(IAPWS_95)

wexler_citation = Citation(
    authors="Wexler, A. & Greenspan, L.",
    title="Vapor Pressure Equation for Water in the Range 0 to 100 °C",
    publication="Journal of Research of the National Bureau of Standards - A. "
    "Physics and Chemistry",
    volume="75A",
    pages="213-245",
    year=1971,
    doi="10.6028/jres.075A.026",
)
WEXLER = Source("Wexler", number=2, section="water", citation=wexler_citation)
register(WEXLER)

bridgeman_citation = Citation(
    authors="Bridgeman, O. C. & Aldrich, E. W.",
    title="Vapor Pressure Tables for Water",
    publication="Journal of Heat Transfer",
    volume="86",
    pages="279-286",
    year=1964,
    doi="10.1115/1.3446825",
)
BRIDGEMAN = Source("Bridgeman", number=3, section="water", citation=bridgeman_citation)
register(BRIDGEMAN)

iapws_atm_citation = Citation(
    authors="Pátek, J., Hrubý, J., Klomfar, J., Součková, M. & Harvey, A. H.",
    title="Reference Correlations for Thermophysical Properties of Liquid "
    "Water at 0.1 MPa",
    publication="Journal of Physical and Chemical Reference Data",
    volume="38",
    pages="21-29",
    year=2009,
    doi="10.1063/1.3126689",
)
IAPWS_ATM = Source(
    "IAPWS",
    number=4,
    section="water",
    citation=iapws_atm_citation,
    note="density_atm (0.1 MPa).",
)
register(IAPWS_ATM)

kell_citation = Citation(
    authors="Kell, G. S.",
    title="Density, thermal expansivity, and compressibility of liquid "
    "water from 0 to 150 °C",
    publication="Journal of Chemical and Engineering Data",
    volume="20",
    pages="97-105",
    year=1975,
)
KELL = Source(
    "Kell", number=5, section="water", citation=kell_citation, note="density_atm."
)
register(KELL)

iapws_sigma_citation = Citation(
    raw="IAPWS, Revised Release on Surface Tension of Ordinary Water "
    "Substance. Moscow, Russia, June 2014.",
    note="surface tension. https://iapws.org",
)
IAPWS_SIGMA = Source("IAPWS", number=6, section="water", citation=iapws_sigma_citation)
register(IAPWS_SIGMA)

massman_citation = Citation(
    authors="Massman, W. J.",
    title="A review of the molecular diffusivities of H2O, CO2, CH4, CO, "
    "O3, SO2, NH3, N2O, NO, and NO2 in air, O2 and N2 near STP",
    publication="Atmospheric Environment",
    volume="32",
    pages="1111-1127",
    year=1998,
    doi="10.1016/S1352-2310(98)00109-7",
)
MASSMAN = Source(
    "Massman",
    number=7,
    section="water",
    citation=massman_citation,
    note="diffusivity_in_air (default).",
)
register(MASSMAN)

mm72_citation = Citation(
    authors="Marrero, T. R. & Mason, E. A.",
    title="Gaseous diffusion coefficients",
    publication="Journal of Physical and Chemical Reference Data",
    volume="1",
    pages="3-118",
    year=1972,
    doi="10.1063/1.1678408",
)
MM72 = Source(
    "MM72",
    number=8,
    section="water",
    citation=mm72_citation,
    note="diffusivity_in_air.",
)
register(MM72)

iapws_viscosity_citation = Citation(
    authors="Huber, M. L. et al.",
    title="New International Formulation for the Viscosity of H2O",
    publication="Journal of Physical and Chemical Reference Data",
    volume="38",
    pages="101-125",
    year=2009,
    doi="10.1063/1.3159641",
)
IAPWS_VISCOSITY = Source(
    "IAPWS",
    number=9,
    section="water",
    citation=iapws_viscosity_citation,
    note="viscosity.",
)
register(IAPWS_VISCOSITY)

iapws_dielectric_citation = Citation(
    authors="Archer, D. G. & Wang, P.",
    title="The Dielectric Constant of Water and Debye-Hückel Limiting Law Slopes",
    publication="Journal of Physical and Chemical Reference Data",
    volume="19",
    pages="371-411",
    year=1990,
    doi="10.1063/1.520328",
)
IAPWS_DIELECTRIC = Source(
    "IAPWS",
    number=10,
    section="water",
    citation=iapws_dielectric_citation,
    note="dielectric_constant.",
)
register(IAPWS_DIELECTRIC)

conde_citation = Citation(
    authors="Conde, M. R.",
    title="Properties of aqueous solutions of lithium and calcium chlorides: "
    "formulations for use in air conditioning equipment design",
    publication="International Journal of Thermal Sciences",
    volume="43",
    pages="367-382",
    year=2004,
    doi="10.1016/j.ijthermalsci.2003.10.007",
)
CONDE_WATER = Source(
    "Conde",
    number=11,
    section="water",
    citation=conde_citation,
    note="density_sat only: same Wagner-Pruß form as #1 with slightly "
    "different coefficients (agrees within ~0.015%).",
)
register(CONDE_WATER)


# ================================ SOLUTIONS ================================

CONDE = Source("Conde", number=1, section="solutions", citation=conde_citation)
register(CONDE)

clegg_1997_citation = Citation(
    authors="Clegg, S. L., Brimblecombe, P., Liang, Z. & Chan, C. K.",
    title="Thermodynamic Properties of Aqueous Aerosols to High "
    "Supersaturation: II — A Model of the System Na+ Cl− NO3− SO42− "
    "H2O at 298.15 K",
    publication="Aerosol Science and Technology",
    volume="27",
    pages="345-366",
    year=1997,
    doi="10.1080/02786879708964464",
)
CLEGG_1997 = Source(
    "Clegg", number=2, section="solutions", citation=clegg_1997_citation
)
register(CLEGG_1997)

al_ghafri_citation = Citation(
    authors="Al Ghafri, S., Maitland, G. C. & Trusler, J. P. M.",
    title="Densities of Aqueous MgCl2(aq), CaCl2(aq), KI(aq), NaCl(aq), KCl(aq), "
    "AlCl3(aq), and (0.964 NaCl + 0.136 KCl)(aq) at Temperatures Between "
    "(283 and 472) K, Pressures up to 68.5 MPa, and Molalities up to "
    "6 mol·kg−1",
    publication="Journal of Chemical & Engineering Data",
    volume="57",
    pages="1288-1304",
    year=2012,
    doi="10.1021/je201687n",
)
AL_GHAFRI = Source(
    "Al Ghafri", number=3, section="solutions", citation=al_ghafri_citation
)
register(AL_GHAFRI)

tang_1997_citation = Citation(
    authors="Tang, I. N.",
    title="Thermodynamic and optical properties of mixed-salt aerosols of "
    "atmospheric importance",
    publication="Journal of Geophysical Research",
    volume="102",
    pages="1883-1893",
    year=1997,
    doi="10.1029/97JD01111",
)
TANG_1997 = Source(
    "Tang",
    number=4,
    section="solutions",
    citation=tang_1997_citation,
    note="Merged Tang papers: density of KCl/NaCl (orig. Tang 1996) and "
    "Na2SO4 (orig. Tang & Munkelwitz 1991), and refractive index, all "
    "from the Table I compilation of this paper. aw/gamma of KCl/NaCl "
    "use the separate Tang 1986 measurements (#8).",
)
register(TANG_1997)

simion_citation = Citation(
    authors="Simion, A. I., Grigoras, C., Rosu, A.-M. & Gavrilă, L.",
    title="Mathematical modelling of density and viscosity of NaCl aqueous solutions",
    publication="Journal of Agroalimentary Processing and Technologies",
    volume="21",
    pages="41-52",
    year=2015,
)
SIMION = Source("Simion", number=5, section="solutions", citation=simion_citation)
register(SIMION)

dutcher_citation = Citation(
    authors="Dutcher, C. S., Wexler, A. S. & Clegg, S. L.",
    title="Surface Tensions of Inorganic Multicomponent Aqueous Electrolyte "
    "Solutions and Melts",
    publication="Journal of Physical Chemistry A",
    volume="114",
    pages="12216-12230",
    year=2010,
    doi="10.1021/jp100606w",
)
DUTCHER = Source("Dutcher", number=6, section="solutions", citation=dutcher_citation)
register(DUTCHER)

tan_citation = Citation(
    authors="Tan, C.-Y. & Huang, Y.-X.",
    title="Dependence of Refractive Index on Concentration and Temperature in "
    "Electrolyte Solution, Polar Solution, Nonpolar Solution, and "
    "Protein Solution",
    publication="Journal of Chemical and Engineering Data",
    volume="60",
    pages="2827-2833",
    year=2015,
    doi="10.1021/acs.jced.5b00033",
)
TAN = Source("Tan", number=7, section="solutions", citation=tan_citation)
register(TAN)

tang_1986_citation = Citation(
    authors="Tang, I. N., Munkelwitz, H. R. & Wang, N.",
    title="Water activity measurements with single suspended droplets: The "
    "NaCl-H2O and KCl-H2O systems",
    publication="Journal of Colloid and Interface Science",
    volume="114",
    pages="409-415",
    year=1986,
    doi="10.1016/0021-9797(86)90127-7",
)
TANG_1986 = Source(
    "Tang",
    number=8,
    section="solutions",
    citation=tang_1986_citation,
    note="aw / activity coeff. measurements.",
)
register(TANG_1986)

mckee_citation = Citation(
    authors="McKee, C. B.",
    title="An Accurate Equation for the Electrolytic Conductivity of "
    "Potassium Chloride Solutions",
    publication="Journal of Solution Chemistry",
    volume="38",
    pages="1155-1172",
    year=2009,
    doi="10.1007/s10765-009-0564-8",
)
MCKEE = Source("McKee", number=9, section="solutions", citation=mckee_citation)
register(MCKEE)

steiger_2022_citation = Citation(
    authors="Talreja-Muthreja, T., Linnow, K., Enke, D. & Steiger, M.",
    title="Deliquescence of NaCl Confined in Nanoporous Silica",
    publication="Langmuir",
    volume="38",
    pages="10963-10974",
    year=2022,
    doi="10.1021/acs.langmuir.2c00745",
)
STEIGER_2022 = Source(
    "Steiger",
    number=10,
    section="solutions",
    citation=steiger_2022_citation,
    note="registered under the string 'Steiger'.",
)
register(STEIGER_2022)

steiger_2005_citation = Citation(
    authors="Steiger, M.",
    title="Crystal growth in porous materials—I: The crystallization pressure "
    "of large crystals",
    publication="Journal of Crystal Growth",
    volume="282",
    pages="455-469",
    year=2005,
    doi="10.1016/j.jcrysgro.2005.04.010",
)
STEIGER_2005 = Source(
    "Steiger 2005", number=11, section="solutions", citation=steiger_2005_citation
)
register(STEIGER_2005)

steiger_2008_citation = Citation(
    authors="Steiger, M., Kiekbusch, J. & Nicolai",
    title="An improved model incorporating Pitzer's equations for calculation "
    "of thermodynamic properties of pore solutions implemented into an "
    "efficient program code",
    publication="Construction and Building Materials",
    volume="22",
    pages="1841-1850",
    year=2008,
    doi="10.1016/j.conbuildmat.2008.01.009",
)
STEIGER_2008 = Source(
    "Steiger 2008", number=12, section="solutions", citation=steiger_2008_citation
)
register(STEIGER_2008)

krumgalz_citation = Citation(
    authors="Krumgalz, B. S., Pogorelsky, R. & Pitzer, K. S.",
    title="Volumetric Properties of Single Aqueous Electrolytes from Zero to "
    "Saturation Concentration at 298.15 K Represented by Pitzer's "
    "Ion-Interaction Equations",
    publication="Journal of Physical and Chemical Reference Data",
    volume="25",
    pages="663-689",
    year=1996,
    doi="10.1063/1.694540",
)
KRUMGALZ = Source(
    "Krumgalz", number=13, section="solutions", citation=krumgalz_citation
)
register(KRUMGALZ)

clegg_2011_citation = Citation(
    authors="Clegg, S. L. & Wexler, A. S.",
    title="Densities and Apparent Molar Volumes of Atmospherically Important "
    "Electrolyte Solutions. 1. The Solutes H2SO4, HNO3, HCl, Na2SO4, "
    "NaNO3, NaCl, (NH4)2SO4, NH4NO3, and NH4Cl from 0 to 50 °C ...",
    publication="Journal of Physical Chemistry A",
    volume="115",
    pages="3393-3460",
    year=2011,
    doi="10.1021/jp204806k",
)
CLEGG_2011 = Source(
    "Clegg",
    number=14,
    section="solutions",
    citation=clegg_2011_citation,
    note="same 'Clegg' string as #2.",
)
register(CLEGG_2011)

sparrow_citation = Citation(
    authors="Sparrow, B. S.",
    title="Empirical equations for the thermodynamic properties of aqueous "
    "sodium chloride",
    publication="Desalination",
    volume="159",
    pages="161-170",
    year=2003,
    doi="10.1016/S0008-4034(03)00062-9",
)
SPARROW = Source("Sparrow", number=15, section="solutions", citation=sparrow_citation)
register(SPARROW)

crc_handbook_citation = Citation(
    raw="CRC Handbook of Chemistry and Physics: A Ready-Reference Book of "
    "Chemical and Physical Data. (CRC Press, Boca Raton, 2023)."
)
CRC_HANDBOOK = Source(
    "CRC Handbook", number=16, section="solutions", citation=crc_handbook_citation
)
register(CRC_HANDBOOK)

duvall_citation = Citation(
    authors="Duvall, K. N., Dirksen, J. A. & Ring, T. A.",
    title="Ostwald-Meyers Metastable Region in LiBr Crystallization—Comparison "
    "of Measurements with Predictions",
    publication="Journal of Colloid and Interface Science",
    volume="239",
    pages="391-398",
    year=2001,
    doi="10.1016/S0021-9797(01)00024-6",
)
DUVALL = Source("Duvall", number=17, section="solutions", citation=duvall_citation)
register(DUVALL)

patil_citation = Citation(
    authors="Patil, K. R., Tripathi, A. D., Pathak, G. & Katti, S. S.",
    title="Thermodynamic Properties of Aqueous Electrolyte Solutions. 1. Vapor "
    "Pressure of Aqueous Solutions of LiCl, LiBr, and LiI",
    publication="Journal of Chemical and Engineering Data",
    volume="35",
    pages="166-168",
    year=1990,
    doi="10.1021/je00061a033",
)
PATIL = Source("Patil", number=18, section="solutions", citation=patil_citation)
register(PATIL)

pitzer_citation = Citation(
    authors="Pitzer, K. S. & Mayorga, G.",
    title="Thermodynamics of electrolytes. II. Activity and osmotic "
    "coefficients for strong electrolytes with one or both ions univalent",
    publication="Journal of Physical Chemistry",
    volume="77",
    pages="2300-2308",
    year=1973,
    doi="10.1021/j100352a027",
)
PITZER = Source("Pitzer", number=19, section="solutions", citation=pitzer_citation)
register(PITZER)

zhang_citation = Citation(
    authors="Zhang, L., Grace, P. M. & Sun, D.-W.",
    title="An accurate water activity model for glycerol solutions and its "
    "implementation on moisture sorption isotherm determination",
    publication="Drying Technology",
    volume="40",
    pages="2404-2413",
    year=2022,
    doi="10.1080/02786826.2021.2019884",
)
ZHANG = Source("Zhang", number=20, section="solutions", citation=zhang_citation)
register(ZHANG)

volk_citation = Citation(
    authors="Volk, A. & Kähler, C. J.",
    title="Density model for aqueous glycerol solutions",
    publication="Experiments in Fluids",
    volume="59",
    pages="75",
    year=2018,
    doi="10.1007/s00397-018-1081-2",
)
VOLK = Source("Volk", number=21, section="solutions", citation=volk_citation)
register(VOLK)

mao_duan_citation = Citation(
    authors="Mao, S. & Duan, Z.",
    title="The Viscosity of Aqueous Alkali-Chloride Solutions up to 623 K, "
    "1,000 bar, and High Ionic Strength",
    publication="International Journal of Thermophysics",
    volume="30",
    pages="1510-1523",
    year=2009,
    doi="10.1007/s10765-009-0603-3",
)
MAO_DUAN = Source(
    "Mao&Duan", number=22, section="solutions", citation=mao_duan_citation
)
register(MAO_DUAN)

takamura_citation = Citation(
    authors="Takamura, K., Fischer, H. & Morrow, N. R.",
    title="Physical properties of aqueous glycerol solutions",
    publication="Journal of Petroleum Science and Engineering",
    volume="98-99",
    pages="50-60",
    year=2012,
    doi="10.1016/j.jpetrolsci.2011.11.004",
)
TAKAMURA = Source(
    "Takamura", number=23, section="solutions", citation=takamura_citation
)
register(TAKAMURA)

lassin_citation = Citation(
    authors="Lassin, A., Christov, C., André, L. & Azaroual, M.",
    title="A thermodynamic model of aqueous electrolyte solution behavior and "
    "solid-liquid equilibrium in the Li-H-Na-K-Cl-OH-H2O system to very "
    "high concentrations (40 molal) and from 0 to 250 °C",
    publication="American Journal of Science",
    volume="315",
    pages="189-214",
    year=2015,
    doi="10.2475/ajs.315.3.189",
)
LASSIN = Source("Lassin", number=24, section="solutions", citation=lassin_citation)
register(LASSIN)

laliberte_citation = Citation(
    authors="Laliberté, M.",
    title="A Model for Calculating the Heat Capacity of Aqueous Solutions, "
    "with Updated Density and Viscosity Data",
    publication="Journal of Chemical and Engineering Data",
    volume="54",
    pages="1725-1760",
    year=2009,
    doi="10.1021/je8008123",
)
LALIBERTE = Source(
    "Laliberte", number=25, section="solutions", citation=laliberte_citation
)
register(LALIBERTE)

cheng_citation = Citation(
    authors="Cheng, N.-S.",
    title="Formula for the Viscosity of a Glycerol-Water Mixture",
    publication="Industrial & Engineering Chemistry Research",
    volume="47",
    pages="3285-3288",
    year=2008,
    doi="10.1021/ie071349z",
)
CHENG = Source("Cheng", number=26, section="solutions", citation=cheng_citation)
register(CHENG)

marcolli_citation = Citation(
    authors="Marcolli, C. & Peter, T.",
    title="Water activity in polyol/water systems: new UNIFAC parameterization",
    publication="Atmospheric Chemistry and Physics",
    volume="5",
    pages="1545-1555",
    year=2005,
    doi="10.5194/acp-5-1545-2005",
)
MARCOLLI = Source(
    "Marcolli", number=27, section="solutions", citation=marcolli_citation
)
register(MARCOLLI)

wadsworth_citation = Citation(
    authors="Wadsworth, J. C.",
    title=(
        "The Statistical Description of Precision Conductivity Data for "
        "Aqueous Sodium Chloride"
    ),
    publication="Journal of Solution Chemistry",
    volume="41",
    pages="715-729",
    year=2012,
    doi="10.1007/s10953-012-9823-6",
)
WADSWORTH = Source(
    "Wadsworth", number=28, section="solutions", citation=wadsworth_citation
)
register(WADSWORTH)
