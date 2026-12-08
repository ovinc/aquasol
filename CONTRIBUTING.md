# Instructions for contributing

Contributing to *aquasol* is possible in several ways. Here we show how to add **formulas** (i.e., sources) to a given property, and how to add a new **property** for water or solutions.

## Add formula (to existing property)

Formulas are managed by the `aquasol.formulas` module.
All formulas are described by classes that inherit from `Formula`, defined in `aquasol.formulas.general`.

- Formulas for water are in `aquasol.formulas.water` and inherit from `WaterFormula`; they depend only on temperature (*T*)

- Formulas for solutions are in `aquasol.formulas.solutions` and inherit from `SolutionFormula` (dependence on *T* and concentration), or `SaturatedSolutionFormula` (dependence on *T* only)

**Important NOTE**: If the formula uses other formulas (e.g. a solution formula using a water quantity as reference), or conversions between concentration units (including `ionic_strength()`), only import from `aquasol.formulas` (including `basic_conversions` or `ionic` in `aquasol.formulas.solutions`), `aquasol.constants` or `aquasol.sources`; **DO NOT** import from `aquasol`, `aquasol.water` or `aquasol.solutions`. This keeps modules independent and prevents circular imports.

- **OK Examples**:
    ```python
    from aquasol.constants import R, Mw, Patm, Pc, Tc
    from aquasol.sources import IAPWS_95
    from aquasol.formulas.water.vapor_pressure import VaporPressure_IAPWS
    from aquasol.formulas.solutions.ionic import ionic_strength
    from aquasol.formulas.solutions.basic_conversions import basic_convert
    ```

- **NOT OK Examples**:
    ```python
    from aquasol import ps, dp, cv
    from aquasol.water import vapor_pressure
    from aquasol.solutions import ionic_strength
    from aquasol.solutions import convert
    ```

### Registering a new source (required for new papers)

- Add the reference in `aquasol/sources.py` (two-step style), then register it:

    ```python
    MYSOURCE = Source(
        "MySource",
        number=30,          # next free number for this section
        section="solutions",  # 'water' and 'solutions' have separate numberings
        year=2025,
        citation="Author, A., Title ... Journal ... (2025).",
        doi="10.xxxx/...",
    )
    register(MYSOURCE)
    ```

  `Source` subclasses `str`, so `source = MYSOURCE` is equivalent to `source = "MySource"`.

- The README *Sources* list and index tables can be generated from the registry (`references()`, `properties_using()`, `get_source_info()`), so the `used_for` tags never need to be maintained by hand.

### *Water* formula

- Go to the module of the property you want to extend (e.g. `aquasol/formulas/water/surface_tension.py`).

- Add a class inheriting from `WaterFormula`, with:

    - **Class attributes**:
        - `source`: short name of the source. Use a registered `Source` from `aquasol/sources.py` (e.g. `from ...sources import IAPWS_95`, then `source = IAPWS_95`) so the full citation is attached automatically; a plain string also works.
        - `temperature_range` [tuple of floats]: validity (Tmin, Tmax)
        - `temperature_unit` [str]: `'C'` or `'K'`

    - **Method** `calculate(self, T)`: takes temperature (in `temperature_unit`) and returns the property in SI units.

- Add the class to the tuple of formulas at the end of the property module file.

- Register the source in `aquasol/sources.py` (see *Registering a new source*).

### *Solutions* formula

Same strategy as for water, with a few extra steps.

- Go to the module of the property you want to extend (e.g. `aquasol/formulas/solutions/surface_tension`).

- Decide where to add the formula:

    - If it is for one specific solute, add it to the solute file (e.g. `aquasol/formulas/solutions/surface_tension/NaCl.py`)

    - If the solute file does not exist yet, create it using the *NaCl* file as a template.

    - If the formula can describe several solutes (same equation, different coefficients), prefer one shared file with all solute formulas, imported into each solute file (see e.g. `conde.py`, `LiCl.py`, `CaCl2.py` in `aquasol/formulas/solutions/surface_tension/`).

- Add a class inheriting from `SolutionFormula` or `SaturatedSolutionFormula`, with:

    - **Class attributes**:
        - `source`, `temperature_range`, `temperature_unit` (same as for water)
        - `concentration_range` [tuple of floats]: validity (c_min, c_max)
        - `concentration_unit` [str]: any unit accepted by `aquasol.convert()` (e.g. `'m'`, `'w'`)
        - if the formula returns both the value and the zero-concentration reference, set `with_water_reference = True`.

    - **Method** `calculate(self, c, T)`: takes concentration and temperature (in the units above), returns the property in SI units; if `with_water_reference`, return a tuple `(v0, v)`.

- Add the class to the tuple of formulas at the end of each solute file (e.g. `.../surface_tension/NaCl.py`).

- If adding solutes not yet documented for this property, also add their tuple in the property module's `__init__.py` (e.g. `aquasol/formulas/solutions/surface_tension/__init__.py`).

- Register the source in `aquasol/sources.py` (see *Registering a new source*).

### Final steps for both *water* and *solutions* formulas

- Register the source in `aquasol/sources.py` if not done yet (see *Registering a new source*).

- Update **README.md**: add the entry in the *Sources* list (or generate it from `aquasol.sources.references()`), add crosses in the *Available Solutes* table (default source in *italics*), and update the index table (`source` strings + property tags, generatable via `properties_using()`).

- Add tests in the **tests** folder and run `pytest` from the project root to make sure nothing is broken.


## Create new property

### Water property

#### 1. Define new formulas in `aquasol.formulas`

- Create a new file in `aquasol.formulas.water` for the new property.

- Add the formulas (see *Add formula* above); set `default = True` on one formula class.

- Create a tuple with all formula classes at the end of the file, e.g. in the `vapor_pressure` module:
    ```python
    VaporPressureFormulas = (
        VaporPressure_IAPWS,
        VaporPressure_Wexler,
        VaporPressure_Bridgeman,
    )
    ```

#### 2. Define the new property in `aquasol.water`

- Create a class inheriting from `WaterProperty` in `aquasol/water/properties.py`, then go to *Final steps* below.

### Solution property

#### 1. Define new formulas in `aquasol.formulas`

- Create a new folder in `aquasol.formulas.solutions` with an empty `__init__.py`; it will contain all formulas for the new property.

- In that folder, create one file per solute (e.g. `NaCl.py`).

- Add the formulas (see *Add formula* above); set `default = True` on one formula class per solute file.

- Create a tuple with the formula classes at the end of each solute file, e.g. in `aquasol/formulas/solutions/density/NaCl.py`:
    ```python
    Density_NaCl_Formulas = (
        Density_NaCl_Simion,
        Density_NaCl_Tang,
        Density_NaCl_AlGhafri,
    )
    ```

- In the property module's `__init__.py`, import all solute tuples and combine them, e.g. in `aquasol/formulas/solutions/density/__init__.py`:
    ```python
    from .KCl import Density_KCl_Formulas
    from .LiCl import Density_LiCl_Formulas
    from .NaCl import Density_NaCl_Formulas

    DensityFormulas = (
        Density_KCl_Formulas +
        Density_LiCl_Formulas +
        Density_NaCl_Formulas
    )
    ```

#### 2. Define the new property in `aquasol.solutions`

- Create a class inheriting from `SolutionProperty` (or equivalent, e.g. `SolubilityProperty`) in `aquasol/solutions/properties.py`, then go to *Final steps* below.

### Final steps for both *water* and *solutions* properties

- In the new property class, define:
    - `quantity` [str]: short title of the property
    - `unit` [str]: SI unit
    - `Formulas` [tuple]: the tuple of formulas defined above, e.g. `Formulas = VaporPressureFormulas`

- Add a docstring to the class with a one-liner and examples; the generic input/output docstring is added automatically by the `Property` base classes.

- Instantiate the class at the end of `properties.py`; this object is the user-facing "function" for the property(*).

- Import that object in the module's `__init__.py` (`water` or `solutions`) so users can do `from aquasol.water import ...` / `from aquasol.solutions import ...`.

- Update **README.md** with the new property and examples.

- Add a plot of the new property in `aquasol/__main__.py`.

- From the project root, run `pytest` and `python -m aquasol` (requires pytest / matplotlib) to make sure nothing is broken.

(*) These objects are not true functions but callable class instances, which act as functions with extra attributes, e.g. `.sources` lists all available sources.

