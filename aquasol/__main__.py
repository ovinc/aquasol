"""Plot properties of water and solutions with matplotlib.

Command-line usage (all arguments optional; no arguments plots everything):

    python -m aquasol                            # water + all solutions + solubility
    python -m aquasol water                      # only water properties
    python -m aquasol solutions                  # only solutions (+ solubility)
    python -m aquasol solutions --properties density viscosity
    python -m aquasol solutions --solutes NaCl KCl
    python -m aquasol solutions --properties viscosity --solutes glycerol

The first positional argument selects the module: 'water', 'solutions' or
'all' (alias 'both'). Default: 'all'.

Property names for --properties are the property quantities with spaces
replaced by underscores, e.g. 'water_activity', 'activity_coefficient',
'surface_tension'. --properties and --solutes only apply when solutions
are plotted; --solutes also selects which solubility phase diagrams are shown.
"""

import argparse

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


npts = 120

TEMPERATURE_UNIT = "C"
CONCENTRATION_UNIT = "w"

# Temperature window (in TEMPERATURE_UNIT) for the combined solubility diagram
SOLUBILITY_T_RANGE = (-10, 50)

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

water_properties = (
    vapor_pressure,
    sigma_w,
    dielectric_constant,
    density_sat,
    density_atm,
    diffusivity_in_air,
    viscosity_w,
)


# ============================== SOLUTIONS ===================================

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


# ============================ COMMAND-LINE ARGS =============================


def prop_slug(ppty):
    """CLI-friendly name of a solution property: quantity with '_' for spaces."""
    return ppty.quantity.replace(" ", "_")


def parse_args(argv=None):
    """Parse command-line arguments for ``python -m aquasol``."""
    property_choices = [prop_slug(p) for p in solution_properties] + ["solubility"]
    solute_choices = sorted({s for p in solution_properties for s in p.solutes})

    parser = argparse.ArgumentParser(
        prog="python -m aquasol",
        description="Plot properties of water and aqueous solutions. "
        "With no arguments, everything is plotted.",
        epilog="--properties and --solutes only apply when solutions are "
        "plotted ('solutions' or 'all'); --solutes also selects which "
        "solubility phase diagrams are shown.",
    )
    parser.add_argument(
        "module",
        nargs="?",
        choices=("water", "solutions", "all", "both"),
        default="all",
        help="which module to plot: 'water', 'solutions', 'all' or 'both' "
        "(default: all)",
    )
    parser.add_argument(
        "--properties",
        nargs="+",
        metavar="PROPERTY",
        choices=property_choices,
        default=None,
        help="solution properties to plot, among: %(choices)s (default: all)",
    )
    parser.add_argument(
        "--solutes",
        nargs="+",
        metavar="SOLUTE",
        choices=solute_choices,
        default=None,
        help="solutes to plot, among: %(choices)s (default: all); also "
        "selects which solubility phase diagrams are shown",
    )
    return parser.parse_args(argv)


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
    ax.grid()

    ax.set_xlabel(f"concentration ({ctype})")
    if relative:
        ax.set_ylabel(f"{ppty.quantity.capitalize()} relative to water [-]")
    else:
        ax.set_ylabel(f"{ppty.quantity.capitalize()} {ppty.unit}")


# ============================== PLOT SECTIONS ===============================


def plot_water():
    """Plot all water properties in a single 2x3 figure."""
    faxs = plt.subplots(2, 3)
    fig_w, ((ax_w_psat, ax_w_sigma, ax_w_rho), (ax_w_diff, ax_w_visc, ax_w_eps)) = faxs

    fig_w.suptitle("Water")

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

    fig_w.tight_layout()
    return fig_w


def plot_solutions(properties=None, solutes=None):
    """Plot solution properties vs. concentration, one figure per property.

    Parameters
    ----------
    properties : sequence of property objects, optional
        Properties to plot (default: all in ``solution_properties``).
    solutes : sequence of str, optional
        Restrict to these solutes (default: all solutes of each property).
    """
    if properties is None:
        properties = solution_properties

    for ppty in properties:
        selected = [s for s in ppty.solutes if solutes is None or s in solutes]
        if not selected:
            continue

        fig, ax = plt.subplots()
        fig.suptitle("Solutions")
        for solute in selected:
            kwargs = {"ctype": CONCENTRATION_UNIT, "ax": ax, "norm": 1}
            if ppty.quantity == "viscosity":
                kwargs.update({"relative": True})
            if ppty.quantity in ("activity coefficient", "viscosity"):
                kwargs.update({"logy": True})
            plot_all_sources_conc(ppty, solute, **kwargs)
            if ppty.quantity == "electrical conductivity":
                plot_all_sources_conc(ppty, solute, T=0, linestyle=":", **kwargs)
                plot_all_sources_conc(ppty, solute, T=50, linestyle="--", **kwargs)

        # Legend once per figure. With many entries, place it outside the
        # axes (right) and reserve space with subplots_adjust: tight_layout
        # would otherwise shrink the axes to a thin strip to fit the legend.
        if len(ax.lines) > 8:
            ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0),
                      fontsize="small", borderaxespad=0.0)
            fig.subplots_adjust(right=0.68)
        else:
            ax.legend(fontsize="small")
            fig.tight_layout()


def plot_solubility(solutes=None):
    """Plot solubility phase diagrams (m_sat vs T) of all solutes on one figure.

    All crystal phases (e.g. 'LiCl', 'LiCl,H2O', 'LiCl,2H2O') and all their
    sources are drawn together, each over its own validity range clipped to
    ``SOLUBILITY_T_RANGE``. If ``solutes`` is given, only these solutes are
    plotted.
    """
    crystals = solubility.crystals
    if solutes is not None:
        crystals = [c for c in crystals if c.split(",")[0] in solutes]

    fig, ax = plt.subplots()
    fig.suptitle("Solubility")

    win_lo, win_hi = SOLUBILITY_T_RANGE
    for crystal in crystals:
        color = COLORS.get(crystal.split(",")[0])
        for source, ls in zip(solubility.sources[crystal], LINESTYLES):
            formula = solubility.get_formula(crystal=crystal, source=source)
            fmin, fmax = formula.temperature_range
            # convert formula range to display unit, then clip to the window
            lo = format_temperature(fmin, formula.temperature_unit, TEMPERATURE_UNIT)
            hi = format_temperature(fmax, formula.temperature_unit, TEMPERATURE_UNIT)
            lo, hi = max(lo, win_lo), min(hi, win_hi)
            if lo >= hi:
                continue
            tt = np.linspace(lo, hi, npts)
            ss = solubility(crystal=crystal, T=tt, unit=TEMPERATURE_UNIT, source=source)
            ax.plot(tt, ss, ls=ls, c=color, label=f"{crystal} ({source})")

    ax.set_xlabel(f"T ({TEMPERATURE_UNIT})")
    ax.set_ylabel("$m_{sat}$ [mol/kg]")
    ax.set_xlim(*SOLUBILITY_T_RANGE)
    ax.grid()
    ax.legend()
    fig.tight_layout()
    return fig, ax


# ================================ MAIN ======================================


def main(argv=None):
    """Entry point for ``python -m aquasol``."""
    args = parse_args(argv)
    module = "all" if args.module == "both" else args.module

    if module in ("water", "all"):
        plot_water()

    if module in ("solutions", "all"):
        properties = solution_properties
        show_solubility = True
        if args.properties is not None:
            properties = tuple(
                p for p in properties if prop_slug(p) in args.properties
            )
            show_solubility = "solubility" in args.properties
        plot_solutions(properties, solutes=args.solutes)
        if show_solubility:
            plot_solubility(solutes=args.solutes)

    plt.show()


if __name__ == "__main__":
    main()
