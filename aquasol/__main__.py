"""Plot properties of water and solutions."""

# General imports (non-standard)
import matplotlib.pyplot as plt
import numpy as np

# Local imports
from .format import format_temperature, format_concentration

from .water import vapor_pressure, surface_tension as sigma_w
from .water import density_atm, density_sat, dielectric_constant
from .water import diffusivity_in_air
from .water import viscosity as viscosity_w

from .solutions import water_activity
from .solutions import activity_coefficient
from .solutions import surface_tension as sigma_s
from .solutions import density
from .solutions import refractive_index, electrical_conductivity
from .solutions import solubility
from .solutions import viscosity as viscosity_s
from .solutions import convert


npts = 200

TEMPERATURE_UNIT = "C"
CONCENTRATION_UNIT = "w"

LINESTYLES = [
    "-",
    "--",
    "-.",
    ":",
    (5, (10, 3)),  # long dash with offset
    (0, (3, 1, 1, 1, 1, 1)),  # densely dashdotdotted
    (0, (3, 5, 1, 5, 1, 5)),  # dashdotdotted
]


# ================================ WATER =====================================


faxs = plt.subplots(2, 3)
fig_w, ((ax_w_psat, ax_w_sigma, ax_w_rho), (ax_w_diff, ax_w_visc, ax_w_eps)) = faxs

fig_w.suptitle("Water")

water_properties = (
    vapor_pressure,
    sigma_w,
    dielectric_constant,
    density_sat,
    density_atm,
    diffusivity_in_air,
    viscosity_w,
)

# General plotting functions -------------------------------------------------


def plot_all_sources(ppty, ax, norm=1):
    """Plot all available sources for a given property.

    Parameters
    ----------
    ppty : property object (callable)
        Property to plot, e.g. surface_tension, vapor_pressure.
    ax : matplotlib.axes.Axes
        Axes in which to plot the data.
    norm : float, optional
        Normalization factor applied to the data (default 1).
    """
    for source, linestyle in zip(ppty.sources, LINESTYLES):
        formula = ppty.get_formula(source)

        tmin, tmax = formula.temperature_range
        unit = formula.temperature_unit

        tt_raw = np.linspace(tmin, tmax, npts)
        tt = format_temperature(tt_raw, unit, TEMPERATURE_UNIT)

        data = ppty(T=tt, unit=TEMPERATURE_UNIT, source=source)
        ax.plot(tt, data * norm, ls=linestyle, label=source)

    ax.legend()
    ax.grid()
    ax.set_xlabel(f"T ({TEMPERATURE_UNIT})")
    ax.set_ylabel(f"{ppty.quantity.capitalize()} {ppty.unit}")


# Plots
plot_all_sources(vapor_pressure, ax_w_psat, norm=1e-3)
ax_w_psat.set_ylabel("Vapor pressure [kPa]")

plot_all_sources(sigma_w, ax_w_sigma, norm=1e3)
ax_w_sigma.set_ylabel("Surface tension [mN/m]")

plot_all_sources(density_sat, ax_w_rho)
plot_all_sources(density_atm, ax_w_rho)
ax_w_rho.set_ylabel("Density [kg / m^3]")

plot_all_sources(diffusivity_in_air, ax_w_diff)
plot_all_sources(viscosity_w, ax_w_visc)
plot_all_sources(dielectric_constant, ax_w_eps)

# # ============================== SOLUTIONS ===================================


solution_properties = (
    activity_coefficient,
    water_activity,
    density,
    sigma_s,
    refractive_index,
    viscosity_s,
    electrical_conductivity,
)

COLORS = {
    "AlCl3": "teal",
    "CaCl2": "orange",
    "K2SO4": "crimson",
    "KCl": "darkblue",
    "KI": "darkgreen",
    "KNO3": "indigo",
    "LiBr": "rebeccapurple",
    "LiCl": "lightblue",
    "MgCl2": "gold",
    "MgSO4": "olive",
    "Na2SO4": "brown",
    "NaCl": "cornflowerblue",
    "glycerol": "black",
}


# General plotting functions -------------------------------------------------


def plot_all_sources_conc(
    ppty,
    solute,
    T=25,
    unit="C",
    ctype="m",
    ax=None,
    norm=1,
    relative=False,
    logy=False,
    linestyle=None,
    color=None,
):
    """Plot all available sources for a given property/solute vs. concentration.

    Parameters
    ----------
    ppty : property object (callable)
        Property to plot, e.g. surface_tension, density.
    solute : str
        Name of solute (e.g. 'NaCl').
    T : float, optional
        Temperature (default 25).
    unit : str, optional
        Temperature unit, 'C' or 'K' (default 'C').
    ctype : str, optional
        Concentration unit to plot, e.g. 'x', 'm', 'c', 'w', 'r' (default 'm').
    ax : matplotlib.axes.Axes, optional
        Axes in which to plot the data.
    norm : float, optional
        Normalization factor applied to the data (default 1).
    relative : bool, optional
        If True, use the relative option of the property when applicable
        (default False).
    logy : bool, optional
        If True, use a logarithmic y-axis (default False).
    linestyle, color : optional
        If not None, override the default LINESTYLES / COLORS.
    """
    for source, ls in zip(ppty.sources[solute], LINESTYLES):
        formula = ppty.get_formula(solute=solute, source=source)

        cmin, cmax = formula.concentration_range
        cunit = formula.concentration_unit

        # The 0.999... is to avoid rounding making data out of range
        if source == "Clegg" and ppty.quantity == "density":
            c_max = cmax * 0.75
        else:
            c_max = cmax * 0.999

        c_min = cmin if cmin == 0 else 1.001 * cmin

        cc_raw = np.linspace(c_min, c_max, npts)

        cc = format_concentration(
            concentration={cunit: cc_raw},
            unit_out=ctype,
            solute=solute,
            converter=convert,
            density_source=None,
        )

        kwargs = {
            "solute": solute,
            "T": T,
            "unit": unit,
            "source": source,
            "relative": relative,
            ctype: cc,
        }

        data = ppty(**kwargs)

        name = f"{solute}, {source} (T={T})"

        plot_kwargs = {"label": name}
        plot_kwargs["color"] = COLORS[solute] if color is None else color
        plot_kwargs["ls"] = ls if linestyle is None else linestyle

        ax.plot(cc, data * norm, **plot_kwargs)

    if logy:
        ax.set_yscale("log")
    ax.legend()
    ax.grid()
    ax.set_xlabel(f"concentration ({ctype})")
    if relative:
        ax.set_ylabel(f"{ppty.quantity.capitalize()} relative to water [-]")
    else:
        ax.set_ylabel(f"{ppty.quantity.capitalize()} {ppty.unit}")


for ppty in solution_properties:
    fig, ax = plt.subplots()
    fig.suptitle("Solutions")
    for solute in ppty.solutes:
        kwargs = {"ctype": CONCENTRATION_UNIT, "ax": ax, "norm": 1}
        if ppty.quantity == "viscosity":
            kwargs.update({"relative": True})
        if ppty.quantity in ("activity coefficient", "viscosity"):
            kwargs.update({"logy": True})
        plot_all_sources_conc(ppty, solute, **kwargs)
        if ppty.quantity == "electrical conductivity":
            plot_all_sources_conc(ppty, solute, T=0, linestyle=":", **kwargs)
            plot_all_sources_conc(ppty, solute, T=50, linestyle="--", **kwargs)
    fig.tight_layout()


# ---------------------------- Solubility diagrams ---------------------------

fig, ax = plt.subplots()


# KCl and LiCl --------------

T_KCl = np.linspace(0, 50)
T_LiCl = np.linspace(10, 25)

sol_KCl = solubility("KCl", T=T_KCl)
sol_LiCl_handbook = solubility("LiCl", T=T_LiCl, source="CRC Handbook")

ax.plot(T_KCl, sol_KCl, "-", c=COLORS["KCl"], label="KCl")
ax.plot(T_LiCl, sol_LiCl_handbook, "--", c=COLORS["LiCl"], label="LiCl (CRC Handbook)")

crystals = "LiCl,2H2O", "LiCl,H2O", "LiCl"
symbols = ":", "-", ":"

for crystal, symbol in zip(crystals, symbols):
    Tmin, Tmax = solubility.formulas[crystal]["Lassin"].temperature_range
    TT = np.linspace(Tmin, Tmax)
    ss = solubility(crystal=crystal, T=TT, source="Lassin")
    ax.plot(TT, ss, symbol, c=COLORS["LiCl"], label=f"{crystal} (Lassin)")


# NaCl --------------

T_hydrohalite = np.linspace(-10, 0.1)
T_halite = np.linspace(0.1, 50)

sol_hydrohalite = solubility("NaCl,2H2O", T=T_hydrohalite)
sol_halite = solubility("NaCl", T=T_halite)

c = COLORS["NaCl"]

ax.plot(T_hydrohalite, sol_hydrohalite, "--", c=c, label="NaCl,2H2O (hydrohalite)")
ax.plot(T_halite, sol_halite, "-", c=c, label="NaCl (halite)")


# Na2SO4 ----------

T_mirabilite = np.linspace(0, 32.38)
T_thenardite = np.linspace(0, 50)

sol_mirabilite = solubility("Na2SO4,10H2O", T=T_mirabilite)
sol_thenardite = solubility("Na2SO4", T=T_thenardite)

c = COLORS["Na2SO4"]

ax.plot(T_mirabilite, sol_mirabilite, "--", c=c, label="Na2SO4,10H2O (mirabilite)")
ax.plot(T_thenardite, sol_thenardite, "-", c=c, label="Na2SO4 (thenardite)")


# LiBr ------------

T3 = np.linspace(-25, 5.7)
T2 = np.linspace(5.7, 34.6)
T1 = np.linspace(34.6, 50)

sol1 = solubility("LiBr,H2O", T=T1)
sol2 = solubility("LiBr,2H2O", T=T2)
sol3 = solubility("LiBr,3H2O", T=T3)

c = COLORS["LiBr"]

ax.plot(T1, sol1, "--", c=c, label="LiBr,H2O")
ax.plot(T2, sol2, "-", c=c, label="LiBr,2H2O")
ax.plot(T3, sol3, ":", c=c, label="LiBr,3H2O")


# -----------------

ax.set_xlabel("T (°C)")
ax.set_ylabel("$m_\mathrm{sat}$ [mol/kg]")
ax.set_xlim(-10, 50)
ax.grid()
ax.legend()


# ================================ FINAL =====================================


fig_w.tight_layout()
plt.show()
