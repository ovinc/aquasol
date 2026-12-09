General information
===================

This package computes useful thermodynamic quantities for water and aqueous solutions (undersaturated, saturated and supersaturated). Is is divided in two modules: **water** (properties of pure water) and **solutions** (properties of aqueous solutions), which provide various functions to calculate properties of interest. There is also a list of useful constants in the *constants.py* module.

It is also possible to just see plots of the properties by running the package directly from a shell console with
```bash
python -m aquasol
```
(with options to plot some solutes, see *Plotting properties* below)

The package is under CeCILL-2.1 license, which is equivalent to GNU-GPL (see license file and information below)

How to install:
```bash
pip install aquasol
```



WATER
=====

Properties
----------

The *water* module has the following functions(*), which return the respective properties of interest as a function of temperature:
- `density_sat()` for density on the liquid-vapor coexistence line (kg/m^3)
- `density_atm()` for density at ambient pressure 0.1 MPa (kg/m^3)
- `dielectric_constant()` for the dielectric constant at 0.1 MPa (-)
- `diffusivity_in_air()` for diffusivity of water vapor in air (m^2/s)
- `surface_tension()` for surface tension of pure water (N/m).
- `vapor_pressure()` for saturation vapor pressure of pure water (Pa),
- `viscosity()` for viscosity of liquid water (Pa.s)

The structure of the call for any property (replace *property* below by one of the function names above) is
```python
from aquasol.water import property

value = property(T=25, unit='C', source=None)
```
*Inputs*

- `T` (int, float, array, list, or tuple): temperature
- `unit` (str, default 'C'): 'C' for Celsius, 'K' for Kelvin
- `source` (str, default None) : Source for the used equation, if *None* then the default source for the particular property is used. A registered `Source` object (see *Sources* below) also works, since `Source` subclasses `str`.

*Output*

- Property in SI units, returned as numpy array if input is not a scalar.

*Note*

- See further below for `dewpoint()`, `kelvin_pressure()`, `kelvin_humidity()`, `kelvin_radius()` and `molar_volume()`, which work a bit differently.

(*) As of aquasol 1.5, the main functions (excluding `dewpoint` etc.) are now callable objects, which act as functions but have additional attributes, see *Attributes and Methods* below.


### Examples

(See docstrings for more details)

```python
from aquasol.water import vapor_pressure, surface_tension
from aquasol.water import density_atm, density_sat
from aquasol.water import diffusivity_in_air, viscosity

vapor_pressure()             # Saturation vapor pressure (Pa) at 25°C (3170 Pa)
vapor_pressure(298.15, 'K')        # same thing
vapor_pressure(source='Wexler')    # same thing, but according to Wexler
vapor_pressure(T=[5, 15, 25])          # psat at different temperatures in °C

surface_tension(T=[5, 15, 25])         # same, but for surface tension (N/m)

density_atm(4)               # density of water at atmospheric pressure at 4°C
density_sat(277.15, 'K')     # same thing, but on the coexistence line

diffusivity_in_air(27)  # Diffusivity of water vapor in air at 27°C

viscosity()         # Viscosity of liquid water at 25°C

dielectric_constant(T=20)   # Dielectric constant at 20°C ( = 80)
```

### Attributes & Methods

The properties listed above are in fact (since version 1.5) extended functions (i.e. callable objects), with additional attributes and methods that can be useful in various contexts; below are some examples using `vapor_pressure`.
```python
from aquasol.water import vapor_pressure

vapor_pressure()         # Saturation vapor pressure (Pa) at 25°C

vapor_pressure.sources         # all available sources
vapor_pressure.default_source  # source used by default if None is provided
vapor_pressure.get_source()          # return default source
vapor_pressure.get_source('Wexler')  # checks if source exists and returns it

vapor_pressure.quantity  # 'saturated vapor pressure'
vapor_pressure.unit      # '[Pa]'
```

It is also possible to access specific formulas (i.e. corresponding to a specific source), and get their properties.

```python
formula = vapor_pressure.get_formula('Wexler')  # default formula if no arg.

formula.source  # 'Wexler'
formula.temperature_range  # validity range of expression
formula.temperature_unit   # 'C' or 'K', varies across formulas

formula.calculate(T=300)  # Return value at given T (input in temperature_unit)
```


Inverse and other property functions
------------------------------------

Based on the functions above, some inverse and other properties are also provided:

- `dewpoint()`
- `kelvin_pressure()`
- `kelvin_radius()`
- `kelvin_humidity()`
- `molar_volume()`

### Examples

(See docstrings for more details)

```python
from aquasol.water import dewpoint, kelvin_radius, kelvin_humidity

dewpoint(p=1000)  # Dew point of a vapor at 1kPa
dewpoint(rh=50)  # Dew point at 50%RH and 25°C (default)
dewpoint('K', 300, rh=50)  # specify temperature
dewpoint(aw=[0.5, 0.7])     # It is possible to input lists, tuples, arrays

kelvin_pressure(rh=80)  # (liquid) Kelvin pressure corresponding to 80%RH
kelvin_pressure(aw=[0.5, 0.7, 0.9], T=20)  # at 20°C for 50%RH, 70%RH, 90%RH

kelvin_radius(aw=0.8)  # Kelvin radius at 80%RH and T=25°C
kelvin_radius(rh=80, ncurv=1)  # assume cylindrical meniscus instead of spherical

kelvin_humidity(r=4.7e-9)  # activity corresponding to Kelvin radius of 4.7 nm at 25°C
kelvin_humidity(r=4.7e-9, out='rh')  # same, but expressed in %RH instead of activity
kelvin_humidity(r=4.7e-9, ncurv=1, out='p')  # cylindrical interface, output as pressure
kelvin_humidity(P=[-30e6, -50e6])  # input can also be liquid pressure

molar_volume()  # molar volume of water at 25°C
molar_volume(T=30)  # at 30°C
molar_volume(condition='atm')  # using atmosph. density instead of sat.
```


Sources
-------

Below are the sources for water vapor pressure (1, 2, 3), density (1, 4, 5, 11), surface tension (6), diffusivity in air (7, 8), viscosity (9), dielectric constant (10)

(1) Wagner, W. & Pruß, A., *The IAPWS Formulation 1995 for the Thermodynamic Properties of Ordinary Water Substance for General and Scientific Use*. Journal of Physical and Chemical Reference Data 31, 387-535 (2002). doi:10.1063/1.1461289 [*] [The 'IAPWS' label is also used for other IAPWS releases: Pátek 2009 (density_atm, #4), IAPWS surface tension 2014 (#6), Huber 2009 (viscosity, #9), Archer & Wang 1990 (dielectric, #10).]

(2) Wexler, A. & Greenspan, L., *Vapor Pressure Equation for Water in the Range 0 to 100 °C*. Journal of Research of the National Bureau of Standards - A. Physics and Chemistry 75A, 213-245 (1971). doi:10.6028/jres.075A.026

(3) Bridgeman, O. C. & Aldrich, E. W., *Vapor Pressure Tables for Water*. Journal of Heat Transfer 86, 279-286 (1964). doi:10.1115/1.3446825

(4) Pátek, J., Hrubý, J., Klomfar, J., Součková, M. & Harvey, A. H., *Reference Correlations for Thermophysical Properties of Liquid Water at 0.1 MPa*. Journal of Physical and Chemical Reference Data 38, 21-29 (2009). doi:10.1063/1.3126689 [*] [density_atm (0.1 MPa).]

(5) Kell, G. S., *Density, thermal expansivity, and compressibility of liquid water from 0 to 150 °C*. Journal of Chemical and Engineering Data 20, 97-105 (1975). [density_atm.]

(6) IAPWS, Revised Release on Surface Tension of Ordinary Water Substance. Moscow, Russia, June 2014. [*]

(7) Massman, W. J., *A review of the molecular diffusivities of H2O, CO2, CH4, CO, O3, SO2, NH3, N2O, NO, and NO2 in air, O2 and N2 near STP*. Atmospheric Environment 32, 1111-1127 (1998). doi:10.1016/S1352-2310(98)00109-7 [diffusivity_in_air (default).]

(8) Marrero, T. R. & Mason, E. A., *Gaseous diffusion coefficients*. Journal of Physical and Chemical Reference Data 1, 3-118 (1972). doi:10.1063/1.1678408 [diffusivity_in_air.]

(9) Huber, M. L. et al., *New International Formulation for the Viscosity of H2O*. Journal of Physical and Chemical Reference Data 38, 101-125 (2009). doi:10.1063/1.3159641 [*] [viscosity.]

(10) Archer, D. G. & Wang, P., *The Dielectric Constant of Water and Debye-Hückel Limiting Law Slopes*. Journal of Physical and Chemical Reference Data 19, 371-411 (1990). doi:10.1063/1.520328 [*] [dielectric_constant.]

(11) Conde, M. R., *Properties of aqueous solutions of lithium and calcium chlorides: formulations for use in air conditioning equipment design*. International Journal of Thermal Sciences 43, 367-382 (2004). doi:10.1016/j.ijthermalsci.2003.10.007 [density_sat only: same Wagner-Pruß form as #1 with slightly different coefficients (agrees within ~0.015%).]

[*] Recommended by IAPWS.

Here is how these sources are named when calling `source=` in the aquasol functions:

|  #   |   `source`  |   Used for  |
|:----:|:-----------:|:-----------:|
| (1)  |   `IAPWS`   | psat, ρ_sat |
| (2)  |   `Wexler`  |     psat    |
| (3)  | `Bridgeman` |     psat    |
| (4)  |   `IAPWS`   |    ρ_sat    |
| (5)  |    `Kell`   |    ρ_sat    |
| (6)  |   `IAPWS`   |      σ      |
| (7)  |  `Massman`  |      D      |
| (8)  |    `MM72`   |      D      |
| (9)  |   `IAPWS`   |      η      |
| (10) |   `IAPWS`   |      ε      |
| (11) |   `Conde`   |    ρ_sat    |

Info about sources can be accessed via the `aquasol.sources` module (see below).
These tables and citation lists are generated from that registry with
`python scripts/generate_readme_refs.py` (see `scripts/`), so they always match the code.


SOLUTIONS
=========

Properties
----------

The *solutions* module has the following functions(**), which return the respective properties of interest as a function of solute concentration and temperature (when available) of an aqueous solution.
- `density()` for absolute (kg / m^3) or relative density,
- `activity_coefficient()` for molal activity coefficient of solute (dimensionless)
- `water_activity()` for solvent activity (dimensionless, range 0-1),
- `surface_tension()` for absolute surface tension (N/m) or relative (normalized by that of pure water at the same temperature).
- `refractive_index()` (dimensionless)
- `electrical_conductivity()` (S/m)
- `solubility()` (output unit can be chosen)
- `viscosity()` for solution viscosity in Pa.s

The following functions, which are based on some of the ones above, are also defined:
- `osmotic_coefficient()`: $\phi$, calculated using `water_activity()`
- `osmotic_pressure()`: $\Pi$, calculated using `water_activity()`
- `aw_saturated()`: water activity of saturated solutions (i.e., equilibrium humidity)
- `debye_length()`: Debye length as a function of temperature and concentration

The structure of the call for any property (replace *property* below by one of the function names above) is
```python
data = property(solute='NaCl', T=25, unit='C', source=None, density_source=None, **concentration)
```
with an additional parameter `relative=False` where applicable.

Note that the solubility has a slightly different call:
```python
data = solubility(crystal='NaCl', T=25, unit='C', source=None, density_source=None, out='m')
```

*Inputs*

- `solute` (str): solute name, default 'NaCl'
- `crystal` (str, for `solubility` and `aw_saturated`): crystal name, default 'NaCl'. For salts with several
  crystalline phases (e.g. LiCl, LiBr, NaCl, Na2SO4), the phase must be named explicitly, e.g.
  `'LiCl,2H2O'`, `'LiCl,H2O'`, `'LiCl'`; there is no automatic phase dispatcher, even outside the
  phase's stability zone.
- `T` (float): temperature (default 25)
- `unit` (str, default 'C'): 'C' for Celsius, 'K' for Kelvin
- `source` (str, default None) : Source for the used equation, if None then
gets the default source for the particular solute (defined in submodules). Registered `Source` objects are accepted as well.
- `**concentration`: kwargs with any unit that is allowed by `convert()` (see below), e.g. `property(m=5.3)` for molality.
- when applicable: `relative` (bool, default False): True for relative density
- for solubility, the `out` parameter is the unit in which the solubility will be expressed (see `convert()` below)

*Output*

- Property in SI units, returned as numpy array if input is not a scalar.

Note: similarly to temperature, the values in `**concentration` can be an array, list or tuple, however if it's the case, temperature needs to be a scalar.

(**) As of aquasol 1.5, the main property functions (excluding `osmotic pressure` etc.) are now callable objects, which act as functions but have additional attributes, see *Attributes and Methods* below.*


### Examples

```python
from aquasol.solutions import water_activity, activity_coefficient
from aquasol.solutions import osmotic_pressure, osmotic_coefficient
from aquasol.solutions import density, surface_tension, refractive_index
from aquasol.solutions import solubility, aw_saturated
from aquasol.solutions import ionic_strength, debye_length

# Water activity (dimensionless, 'aw') ---------------------------------------
water_activity(x=0.1)            # NaCl solution, mole fraction 10%, 25°C
water_activity(r=0.3)           # solution when mixing 55g NaCl with 100g H2O
water_activity('LiCl', w=0.3, T=70)  # LiCl solution, 30% weight fraction, 70°C
water_activity('LiCl', m=6)     # 0.68 at 25°C, Lassin et al. 2015 model 2 (default for LiCl)
water_activity('LiCl', m=6, source='Conde')  # Conde 2004 fit, still available
water_activity(solute='CaCl2', m=[2, 4, 6])  # for several molalities (mol/kg)

# Other ways to express water activity:
osmotic_pressure(m=5)
osmotic_coefficient(x=0.1, solute='LiCl')

# Molal activity coefficient (dimensionless, 'gamma') ------------------------
activity_coefficient(m=6.1)            # ~ Saturated NaCl solution, 25°C
activity_coefficient(solute='Na2SO3', m=2.2)  # Na2SO3 at 2.2 mol/kg

# Density (absolute, kg / m^3, or relative) ----------------------------------
density(source='Tang', x=0.23)  # supersaturatad NaCl, 25°C, using Tang equation
density(c=5000, relative=True)  # relative density of NaCl, 5 mol/L.
density('LiCl', w=[0.11, 0.22, 0.51])  # for several weight fractions of LiCl

# Surface tension (N / m) ----------------------------------------------------
surface_tension(r=0.55)           # solution when mixing 55g NaCl with 100g H2O
surface_tension(c=5000, relative=True)  # sigma / sigma(H2O) at 5 mol/L of NaCl
surface_tension('CaCl2', 353, 'K', c=5e3)    # CaCl2, 300K, 5 mol/L
surface_tension(x=[0.02, 0.04, 0.08], T=21)  # iterable mole fraction

# Viscosity (Pa.s) ----------------------------------------------------------
viscosity('glycerol', w=0.5, T=20)                  # Takamura (default)
viscosity('glycerol', w=0.5, T=20, source='Cheng')  # Cheng 2008, ~6.0e-3 Pa.s
viscosity('NaCl', m=1)                              # Mao & Duan (default for NaCl)
viscosity('KNO3', w=0.1, source='Laliberte')        # Laliberte 2009

# Refractive index -----------------------------------------------------------
refractive_index(c=4321)  # concentration of 4.321 mol/L of NaCl, 25°C
refractive_index('KCl', T=22, r=[0.1, 0.175])  # various mass ratios of KCl

# Electrical conductivity ----------------------------------------------------
electrical_conductivity('KCl', m=0.1)  # molality of 0.1 mol/L of KCl, 25°C
electrical_conductivity('KCl', T=50, x=[0.01, 0.02])  # various mole fractions
electrical_conductivity('KCl', T=[0, 25, 50], m=1)  # various mole fractions

# Solubility -----------------------------------------------------------------
solubility()       # NaCl at 25°C
solubility(T=10)   # NaCl at 10°C
solubility('KCl')  # KCl, 25°C
solubility('Na2SO4,10H2O', T=10)  # Mirabilite at T=10°C

# LiCl hydrates: name the crystal phase explicitly (no dispatcher) -----------
solubility('LiCl,2H2O', T=10)   # dihydrate (Lassin), ~17.8 mol/kg
solubility('LiCl,H2O', T=25)    # monohydrate (Lassin), ~20.2 mol/kg
solubility('LiCl', T=25, source='CRC Handbook')  # experimental, 19.935 mol/kg
solubility('LiCl', T=150, source='Lassin')      # anhydrous LiCl(cr), ~33 mol/kg

# Other ways to express solubility:
aw_saturated()        # Activity of saturated NaCl solution = 0.753
aw_saturated('LiCl,H2O')  # DRH of saturated LiCl at 25°C, ~0.117 (Lassin, Table 6)

# Debye length and ionic strength
debye_length('Na2SO4', c=100)  # sodium sulfate at 100mM
ionic_strength('KCl', m=2)     # molal ionic strength
```

Note on the Lassin LiCl formulas (source 26): the solubility `temperature_range` of each
phase uses the meeting point of the implemented curves (19.78 °C and 98.08 °C). Reference
values: calculated in the paper (Table 4, model 2): 20.94 °C / 19.875 mol/kg and
96.97 °C / 30.03 mol/kg; experimental (Kirgintsev et al. 1972): 19.4 °C and 96.0 °C.
The LiCl water activity default is Lassin model 2 (Pitzer + LiCl0(aq) association), valid to
40 mol/kg and 250 °C; the older Conde (2004) fit remains available with `source='Conde'`
but is only reliable at low concentration.

### Attributes & Methods

Similarly to the `water` module, the properties listed above are in fact (since version 1.5) extended functions (i.e. callable objects), with additional attributes and methods that can be useful in various contexts; below are some examples using `density`.
```python
from aquasol.solutions import density

density(m=6)  # Density of an NaCl solution at 6 mol/kg

density.quantity  # 'density'
density.unit  #   # '[kg/m^3]'

density.solutes  # All solutes available for the given property
density.default_solute  # solute used by default if None provided
density.get_solute()  # get solute or defautl solute, see docstring

density.sources  # Dictionary of sources available for each solute
density.default_sources  # Dict of sources used by default if None provided
density.get_source()   # get source or default source, see docstring
```

It is also possible to access specific formulas (i.e. corresponding to a specific source and solute), and get their properties.

```python
formula = density.get_formula(solute='KCl', source='Krumgalz')

formula.source  # 'Krumgalz'
formula.temperature_range  # validity range of expression in temperature
formula.temperature_unit   # 'C' or 'K', varies across formulas
formula.solute             # solute of interest

formula.concentration_range  # validity range of expression in concentration
formula.concentration_unit   # 'm' 'w', 'x', etc., varies across formulas

formula.with_water_reference  # if true, returns a tuple with value at c=0 and value at c
formula.calculate(m=2.2)      # Value at given concentration (in concentration_unit)
```


Inverse property functions
--------------------------

The `aw_to_conc` calculates what concentration of solute is necessary to reach a specific water activity:
```python
aw_to_conc(a, out='w', solute='NaCl', T=25, unit='C', source=None, density_source=None):
```
For example:
```python
aw_to_conc(0.8)  # weight fraction of NaCl to have a humidity of 80%RH
aw_to_conc([0.6, 0.85], out='m')  # molality of NaCl to get 60%RH and 85%RH
aw_to_conc(0.33, 'r', 'LiCl', T=50)  # in terms of mass ratio, for LiCl at 50°C
```

Other functions
---------------

The *solutions* module also has a function to convert between concentration units:
```python
value_out = convert(value, unit_in, unit_out, solute='NaCl', density_source=None)
```
where unit_in and unit_out can be in the following list:
- *'m'* (molality, mol/kg)
- *'c'* (molarity, mol/m^3)
- *'x'* (mole fraction)
- *'w'* (weight fraction)
- *'r'* (ratio solute mass to solvent mass).

By default, solute is `'NaCl'`. When converting to/from molarity, one must also use a formula to calculate the density of the solution. It's possible to specify a formula different than the default one by providing an argument to the `density_source` argument.

**NOTE**: In case of issues such as `ValueError: Requested values higher than the higher limit of the image`, try playing with the `density_wmin` and `density_wmax` parameters in `convert()`.

One can access more elaborate quantities with the following functions:

```python
Iy = ionic_strength(solute, **concentration)
```
for ionic strength, which can be expressed in terms of molarity, molality or mole fraction. Which version is chosen among these three possibilities depend on the input parameters, e.g. *m=5.3* for molality, *x=0.08* for mole fraction, *c=5000* for molarity.

```python
y1, y2 = ion_quantities(solute, **concentration)
```
which calculate quantities of individual ions within the solution instead of considering the solute as a whole. Similarly, the result depends on the input unit, which can also be only among `m`, `c` or `x`.

*See docstrings for more details.*

The `solutions.pores` modules also contains convenience functions to evaluate water activities in pores after depositing a droplet of solution of a given volume and concentration into the pore space.
For example
```python
from aquasol.solutions.pores import pore_aw_from_drop_conc
from aquasol.solutions.pores import drop_conc_from_pore_aw

# Calculate drop concentration to achieve water activity of 0.8
drop_conc_from_pore_aw(0.8, drop_volume=1, pore_volume=0.2, out='m')

# Inverse function, i.e. what water activity is achieved with m=0.944
pore_aw_from_drop_conc(m=0.944, drop_volume=1, pore_volume=0.2)
```

## Available Solutes and Formulas

Solutes sorted by alphabetical order. When available, the sources are written in parentheses.
*Italics* indicate default source for that solute/property, if several are available.

|  Solute  |  Water Activity  | Activity Coeff. |  Solubility  |
|:--------:|:----------------:|:---------------:|:------------:|
|  AlCl3   |                  |                 |              |
|  CaCl2   |       (1)        |                 |              |
|  K2SO4   |                  |                 |              |
|   KCl    |     (8,*12*)     |     (8,*12*)    |     (12)     |
|    KI    |                  |                 |              |
|   KNO3   |                  |                 |              |
|   LiBr   |    (*18*,19)     |       (19)      |     (17)     |
|   LiCl   |  (1,18,19,*24*)  |    (19,*24*)    |  (16,*24*)   |
|  MgCl2   |                  |                 |              |
|  MgSO4   |                  |                 |              |
|  Na2SO4  |   (2,11,*12*)    |    (11,*12*)    |     (12)     |
|   NaCl   | (2,8,11,*12*,19) |  (8,11,*12*,19) | (*12*,15,16) |
| glycerol |    (*20*,27)     |                 |              |


|  Solute  |        Density        | Surface Tension | Refr. Index | Elec. Conduct. | Viscosity |
|:--------:|:---------------------:|:---------------:|:-----------:|:--------------:|:---------:|
|  AlCl3   |          (25)         |                 |             |                |    (25)   |
|  CaCl2   |     (1,*3*,13,25)     |     (1,*6*)     |     (7)     |                |    (25)   |
|  K2SO4   |          (25)         |                 |             |                |    (25)   |
|   KCl    |     (*3*,4,13,25)     |       (6)       |   (4,*7*)   |      (9)       | (*22*,25) |
|    KI    |      (*3*,13,25)      |                 |             |                |    (25)   |
|   KNO3   |          (25)         |                 |             |                |    (25)   |
|   LiBr   |                       |                 |             |                |           |
|   LiCl   |      (*1*,13,25)      |       (1)       |             |                | (*22*,25) |
|  MgCl2   |      (*3*,13,25)      |       (6)       |             |                |    (25)   |
|  MgSO4   |          (25)         |                 |             |                |    (25)   |
|  Na2SO4  |     (*4*,13,14,25)    |       (6)       |     (4)     |                |    (25)   |
|   NaCl   | (3,4,*5*,10,13,14,25) |     (*6*,10)    |   (4,*7*)   |      (28)      | (*22*,25) |
| glycerol |          (21)         |                 |             |                | (*23*,26) |


(*) Solutes with no density data cannot use conversion to/from molarity ('c') but all other conversions work. They are noted with - instead of X.

Sources
-------

The solute tables above refer to the sources below by number. Quick index
(`source` = string to pass in aquasol; property tags: aw = water
activity, γ = activity coeff., sol. = solubility, ρ = density, σ = surface
tension, n = refractive index, κ = conductivity, η = viscosity):

|  #   |    `source`    |   Used for  |
|:----:|:--------------:|:-----------:|
| (1)  |    `Conde`     |   aw, ρ, σ  |
| (2)  |    `Clegg`     |    aw, ρ    |
| (3)  |  `Al Ghafri`   |      ρ      |
| (4)  |     `Tang`     | aw, n, γ, ρ |
| (5)  |    `Simion`    |      ρ      |
| (6)  |   `Dutcher`    |      σ      |
| (7)  |     `Tan`      |      n      |
| (8)  |     `Tang`     | aw, n, γ, ρ |
| (9)  |    `McKee`     |      κ      |
| (10) |   `Steiger`    |     ρ, σ    |
| (11) | `Steiger 2005` |    aw, γ    |
| (12) | `Steiger 2008` | aw, sol., γ |
| (13) |   `Krumgalz`   |      ρ      |
| (14) |    `Clegg`     |    aw, ρ    |
| (15) |   `Sparrow`    |     sol.    |
| (16) | `CRC Handbook` |     sol.    |
| (17) |    `Duvall`    |     sol.    |
| (18) |    `Patil`     |      aw     |
| (19) |    `Pitzer`    |    aw, γ    |
| (20) |    `Zhang`     |      aw     |
| (21) |     `Volk`     |      ρ      |
| (22) |   `Mao&Duan`   |      η      |
| (23) |   `Takamura`   |      η      |
| (24) |    `Lassin`    | aw, sol., γ |
| (25) |  `Laliberte`   |     η, ρ    |
| (26) |    `Cheng`     |      η      |
| (27) |   `Marcolli`   |      aw     |
| (28) |  `Wadsworth`   |      κ      |

Full citations in numerical order:

(1) Conde, M. R., *Properties of aqueous solutions of lithium and calcium chlorides: formulations for use in air conditioning equipment design*. International Journal of Thermal Sciences 43, 367-382 (2004). doi:10.1016/j.ijthermalsci.2003.10.007

(2) Clegg, S. L., Brimblecombe, P., Liang, Z. & Chan, C. K., *Thermodynamic Properties of Aqueous Aerosols to High Supersaturation: II — A Model of the System Na+ Cl− NO3− SO42− H2O at 298.15 K*. Aerosol Science and Technology 27, 345-366 (1997). doi:10.1080/02786879708964464

(3) Al Ghafri, S., Maitland, G. C. & Trusler, J. P. M., *Densities of Aqueous MgCl2(aq), CaCl2(aq), KI(aq), NaCl(aq), KCl(aq), AlCl3(aq), and (0.964 NaCl + 0.136 KCl)(aq) at Temperatures Between (283 and 472) K, Pressures up to 68.5 MPa, and Molalities up to 6 mol·kg−1*. Journal of Chemical & Engineering Data 57, 1288-1304 (2012). doi:10.1021/je201687n

(4) Tang, I. N., *Thermodynamic and optical properties of mixed-salt aerosols of atmospheric importance*. Journal of Geophysical Research 102, 1883-1893 (1997). doi:10.1029/97JD01111 [Merged Tang papers: density of KCl/NaCl (orig. Tang 1996) and Na2SO4 (orig. Tang & Munkelwitz 1991), and refractive index, all from the Table I compilation of this paper. aw/gamma of KCl/NaCl use the separate Tang 1986 measurements (#8).]

(5) Simion, A. I., Grigoras, C., Rosu, A.-M. & Gavrilă, L., *Mathematical modelling of density and viscosity of NaCl aqueous solutions*. Journal of Agroalimentary Processing and Technologies 21, 41-52 (2015).

(6) Dutcher, C. S., Wexler, A. S. & Clegg, S. L., *Surface Tensions of Inorganic Multicomponent Aqueous Electrolyte Solutions and Melts*. Journal of Physical Chemistry A 114, 12216-12230 (2010). doi:10.1021/jp100606w

(7) Tan, C.-Y. & Huang, Y.-X., *Dependence of Refractive Index on Concentration and Temperature in Electrolyte Solution, Polar Solution, Nonpolar Solution, and Protein Solution*. Journal of Chemical and Engineering Data 60, 2827-2833 (2015). doi:10.1021/acs.jced.5b00033

(8) Tang, I. N., Munkelwitz, H. R. & Wang, N., *Water activity measurements with single suspended droplets: The NaCl-H2O and KCl-H2O systems*. Journal of Colloid and Interface Science 114, 409-415 (1986). doi:10.1016/0021-9797(86)90127-7 [aw / activity coeff. measurements.]

(9) McKee, C. B., *An Accurate Equation for the Electrolytic Conductivity of Potassium Chloride Solutions*. Journal of Solution Chemistry 38, 1155-1172 (2009). doi:10.1007/s10765-009-0564-8

(10) Talreja-Muthreja, T., Linnow, K., Enke, D. & Steiger, M., *Deliquescence of NaCl Confined in Nanoporous Silica*. Langmuir 38, 10963-10974 (2022). doi:10.1021/acs.langmuir.2c00745 [registered under the string 'Steiger'.]

(11) Steiger, M., *Crystal growth in porous materials—I: The crystallization pressure of large crystals*. Journal of Crystal Growth 282, 455-469 (2005). doi:10.1016/j.jcrysgro.2005.04.010

(12) Steiger, M., Kiekbusch, J. & Nicolai, *An improved model incorporating Pitzer's equations for calculation of thermodynamic properties of pore solutions implemented into an efficient program code*. Construction and Building Materials 22, 1841-1850 (2008). doi:10.1016/j.conbuildmat.2008.01.009

(13) Krumgalz, B. S., Pogorelsky, R. & Pitzer, K. S., *Volumetric Properties of Single Aqueous Electrolytes from Zero to Saturation Concentration at 298.15 K Represented by Pitzer's Ion-Interaction Equations*. Journal of Physical and Chemical Reference Data 25, 663-689 (1996). doi:10.1063/1.694540

(14) Clegg, S. L. & Wexler, A. S., *Densities and Apparent Molar Volumes of Atmospherically Important Electrolyte Solutions. 1. The Solutes H2SO4, HNO3, HCl, Na2SO4, NaNO3, NaCl, (NH4)2SO4, NH4NO3, and NH4Cl from 0 to 50 °C ...*. Journal of Physical Chemistry A 115, 3393-3460 (2011). doi:10.1021/jp204806k [same 'Clegg' string as #2.]

(15) Sparrow, B. S., *Empirical equations for the thermodynamic properties of aqueous sodium chloride*. Desalination 159, 161-170 (2003). doi:10.1016/S0008-4034(03)00062-9

(16) CRC Handbook of Chemistry and Physics: A Ready-Reference Book of Chemical and Physical Data. (CRC Press, Boca Raton, 2023).

(17) Duvall, K. N., Dirksen, J. A. & Ring, T. A., *Ostwald-Meyers Metastable Region in LiBr Crystallization—Comparison of Measurements with Predictions*. Journal of Colloid and Interface Science 239, 391-398 (2001). doi:10.1016/S0021-9797(01)00024-6

(18) Patil, K. R., Tripathi, A. D., Pathak, G. & Katti, S. S., *Thermodynamic Properties of Aqueous Electrolyte Solutions. 1. Vapor Pressure of Aqueous Solutions of LiCl, LiBr, and LiI*. Journal of Chemical and Engineering Data 35, 166-168 (1990). doi:10.1021/je00061a033

(19) Pitzer, K. S. & Mayorga, G., *Thermodynamics of electrolytes. II. Activity and osmotic coefficients for strong electrolytes with one or both ions univalent*. Journal of Physical Chemistry 77, 2300-2308 (1973). doi:10.1021/j100352a027

(20) Zhang, L., Grace, P. M. & Sun, D.-W., *An accurate water activity model for glycerol solutions and its implementation on moisture sorption isotherm determination*. Drying Technology 40, 2404-2413 (2022). doi:10.1080/02786826.2021.2019884

(21) Volk, A. & Kähler, C. J., *Density model for aqueous glycerol solutions*. Experiments in Fluids 59, 75 (2018). doi:10.1007/s00397-018-1081-2

(22) Mao, S. & Duan, Z., *The Viscosity of Aqueous Alkali-Chloride Solutions up to 623 K, 1,000 bar, and High Ionic Strength*. International Journal of Thermophysics 30, 1510-1523 (2009). doi:10.1007/s10765-009-0603-3

(23) Takamura, K., Fischer, H. & Morrow, N. R., *Physical properties of aqueous glycerol solutions*. Journal of Petroleum Science and Engineering 98-99, 50-60 (2012). doi:10.1016/j.jpetrolsci.2011.11.004

(24) Lassin, A., Christov, C., André, L. & Azaroual, M., *A thermodynamic model of aqueous electrolyte solution behavior and solid-liquid equilibrium in the Li-H-Na-K-Cl-OH-H2O system to very high concentrations (40 molal) and from 0 to 250 °C*. American Journal of Science 315, 189-214 (2015). doi:10.2475/ajs.315.3.189

(25) Laliberté, M., *A Model for Calculating the Heat Capacity of Aqueous Solutions, with Updated Density and Viscosity Data*. Journal of Chemical and Engineering Data 54, 1725-1760 (2009). doi:10.1021/je8008123

(26) Cheng, N.-S., *Formula for the Viscosity of a Glycerol-Water Mixture*. Industrial & Engineering Chemistry Research 47, 3285-3288 (2008). doi:10.1021/ie071349z

(27) Marcolli, C. & Peter, T., *Water activity in polyol/water systems: new UNIFAC parameterization*. Atmospheric Chemistry and Physics 5, 1545-1555 (2005). doi:10.5194/acp-5-1545-2005

(28) Wadsworth, J. C., *The Statistical Description of Precision Conductivity Data for Aqueous Sodium Chloride*. Journal of Solution Chemistry 41, 715-729 (2012). doi:10.1007/s10953-012-9823-6

Info about sources can be accessed via the `aquasol.sources` module (see below).
These tables and citation lists are generated from that registry with
`python scripts/generate_readme_refs.py` (see `scripts/`), so they always match the code.


Sources
=======

The `aquasol.sources` module allows programmatic interaction with the
literature sources of the water and solutions modules. Every formula's
`source` string (e.g. `'Lassin'`) is registered in `aquasol/sources.py` as a
`Source` object carrying a structured `Citation`, the README reference
`number` and `section`:

```python
from aquasol.sources import (
    Source, Citation, SOURCES, BY_NAME, BY_NUMBER,
    register, get_source_info, references, properties_using,
    LASSIN, MARCOLLI,  # ... one named Source object per paper
)

LASSIN                        # the string 'Lassin' (Source subclasses str)
repr(LASSIN)                  # '"Lassin" [24]Lassin2015 (A thermodynamic model of…)'
LASSIN.number, LASSIN.section # 24, 'solutions' (separate numbering per module)
str(LASSIN.citation)          # full plain-text citation
LASSIN.citation.md            # markdown citation, title in italics
LASSIN.citation.doi           # '10.2475/ajs.315.3.189'
LASSIN.note                   # extra usage notes, if any

get_source_info('Tang')       # list of Source objects sharing the 'Tang' string
                              # -> [4] Tang 1997 (density, n), [8] Tang 1986 (aw, γ)
references('solutions')       # all solution sources, ordered by number
references()                  # all sources (water + solutions)
properties_using('Lassin')    # properties/solutes using 'Lassin', derived live
                              # from the code, e.g. {'water activity': ['LiCl'],
                              # 'activity coefficient': ['LiCl'], 'solubility': [...]}
BY_NUMBER[('solutions', 24)]  # Source object for solutions reference #24
SOURCES                       # all registered Source objects, in registration order
```

In formula classes, use the named objects (`source = LASSIN`); since `Source`
subclasses `str`, `source='Lassin'` keeps working, and the `source=` argument of
all property functions accepts either form.

### Source-related attributes and methods of the property objects

| object | attribute / method | meaning |
|:-------|:-------------------|:--------|
| water property | `.sources` | list of all `source=` strings |
| | `.default_source` | source used when `source=None` |
| | `.get_source(source=None)` | validated source (default if None) |
| | `.get_formula(source=None)` | formula class for that source |
| solution property | `.solutes` | list of available solutes |
| | `.sources` | dict solute -> tuple of sources |
| | `.default_sources` | dict solute -> default source |
| | `.get_solute(solute=None)` | validated solute (default if None) |
| | `.get_source(solute=None, source=None)` | validated source for a solute |
| | `.get_formula(solute=None, source=None)` | formula class for solute+source |
| formula class (any) | `.source` | source string / `Source` object |
| | `.calculate(...)` | raw calculation (T for water, c & T for solutions) |

For example `density.sources['NaCl']` lists the sources of NaCl density,
`solubility.get_formula(crystal='LiCl,H2O', source='Lassin')` returns the
formula object, and `water_activity.sources['LiCl'][0].citation.md` gives the
markdown citation of that source directly.

The solute tables, index tables and citation lists of this README are
generated from the registry:

```bash
python scripts/generate_readme_refs.py                          # everything, to stdout
python scripts/generate_readme_refs.py --what all --out refs.md # everything, to refs.md
python scripts/generate_readme_refs.py --what tables            # just the two solute tables
python scripts/generate_readme_refs.py --what tables --out tables.md
python scripts/generate_readme_refs.py --what index --out index.md
python scripts/generate_readme_refs.py --what citations --out citations.md
python scripts/generate_readme_refs.py --help                   # usage + valid --what choices
```


Constants
=========

The *constants.py* file includes useful values including critical point data, molecular weights of species, dissociation numbers etc. Use the function `molar_mass` to get the molar mass (in kg/mol) of a specific solute from the available solutes, e.g.:

```python
from aquasol.constants import Mw           # molar mass of water (kg/mol)
from aquasol.constants import molar_mass   # molar mass of specific solute
from aquasol.constants import get_solute   # returns solute object with info

Na2SO4 = get_solute('Na2SO4')

molar_mass('Na2SO4')            # 0.142 kg/mol
Na2SO4.molar_mass               # same
Na2SO4.molecular_weight         # same but in Daltons (142)

z_m, z_x = Na2SO4.charges          # (1, -2) for Na(1+), SO4(2-)
nu_m, nu_x = Na2SO4.stoichiometry   # (2, 1) for Na(2) SO4(1)
```


Shortcut functions
==================

For rapid calculations without much typing, the following shortcuts are provided:

|       original function       | shortcut |
|:-----------------------------:|:--------:|
| `water.vapor_pressure()`      |  `ps()`  |
| `water.dewpoint()`            |  `dp()`  |
| `water.kelvin_pressure()`     |  `kp()`  |
| `water.kelvin_radius()`       |  `kr()`  |
| `water.kelvin_humidity()`     |  `kh()`  |
| `water.molar_volume()`        |  `vm()`  |
| `solutions.water_activity()`  |  `aw()`  |
| `solutions.aw_to_conc()`      |  `ac()`  |
| `solutions.convert()`         |  `cv()`  |

For example, the two following imports are equivalent:
```python
from aquasol.solutions import water_activity as aw
from aquasol import aw
```

Plotting properties
===================

Running the package as a module opens matplotlib figures of available properties
(requires `matplotlib`, e.g. `pip install aquasol[plot]`):

```bash
python -m aquasol
```

This plots the water properties (one 2x3 figure), each solution property vs.
concentration (one figure per property, all solutes and sources), and
solubility phase diagrams (one combined figure).

The module to plot is selected with a positional argument [`water`, `solutions`
or `all` (alias `both`; default `all`)] and the solution plots can be restricted
to specific properties and/or solutes:

```bash
python -m aquasol water                                      # only water
python -m aquasol solutions                                  # only solutions + solubility
python -m aquasol solutions --properties density viscosity   # only these properties
python -m aquasol solutions --solutes NaCl KCl               # only these solutes
python -m aquasol solutions --properties viscosity --solutes glycerol
```

Property names are the property quantities with spaces replaced by underscores:
`water_activity`, `activity_coefficient`, `density`, `surface_tension`,
`refractive_index`, `viscosity`, `electrical_conductivity`. Solute names are the
usual ones (`NaCl`, `LiCl`, `glycerol`, ...). `--solutes` also selects which
curves appear on the solubility diagram. Invalid names are rejected with the
list of valid choices; `python -m aquasol --help` shows the full usage.

**Tip**: plotting everything takes a few seconds; selecting a module, property or
solute as above is much faster when you only need a specific figure.


Scripts
=======

The `aquasol/scripts` folder contains two useful scripts:

- `generate_readme_refs.py`, to generate the tables of sources and properties for the present README file (see *Sources*, above, for details)

- `wrap_markdown.py`, to fit markdown files to 80 characters wide, Code blocks, markdown tables and citation entries are never wrapped (tables/citations must stay on one line).
To wrap a file in place (preview first with `--dry-run`):

  ```bash
  python scripts/wrap_markdown.py README.md --dry-run
  python scripts/wrap_markdown.py README.md
  ```




Information
===========

Package requirements
--------------------
- numpy
- pynverse
- [optional] matplotlib (only if running the package directly as a main file to plot the properties)

Python requirements
-------------------
Python : >= 3.8

Author
------

Olivier Vincent

(ovinc.py@gmail.com)

Contributors
------------
- Marine Poizat (2019)
- Léo Martin (2020)
- Hugo Bellezza (2023)
- Julien Besombes (2025)


License
-------

CeCILL v.2.1 (equivalent to GNU GPL). The full license text is in the `LICENSE` file
of this repository, and at https://cecill.info/

Copyright Olivier Vincent (2020-2026)
(ovinc.py@gmail.com)
