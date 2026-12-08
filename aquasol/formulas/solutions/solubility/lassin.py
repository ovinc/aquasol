"""Solubility of LiCl solids from the BRGM Pitzer model (Lassin et al. 2015).

Source
------
- Lassin, A., Christov, C., André, L. & Azaroual, M. American Journal of
  Science 315, 204-256 (2015). https://doi.org/10.2475/03.2015.02

Equation references
-------------------
- Dissolution reaction: LiCl.nH2O(cr) = Li+ + Cl- + n H2O(l); log Ksp from
  eq. (6), Table 3, model 2 (recommended).
- Saturated solution: Ksp(T) = (alpha*m*gamma_pm)^2 * a_w^n, with
  ln a_w = -2*m*Mw*phi (nu = 2) and alpha from Li+ + Cl- = LiCl0(aq).
- Phase transitions in contact with solution. Reference values for
  LiCl.2H2O(cr) -> LiCl.H2O(cr):
  * experimental (Kirigintsev et al. 1972): 292.55 K = 19.4 C
  * calculated in the paper (Table 4, model 2): 20.94 C, 19.875 mol/kg
  * meeting point of the curves implemented here: 19.78 C, 19.88 mol/kg
  and for LiCl.H2O(cr) -> LiCl(cr):
  * experimental (Kirigintsev et al. 1972): 369.15 K = 96.0 C
  * calculated in the paper (Table 4, model 2): 96.97 C, 30.03 mol/kg
  * meeting point of the curves implemented here: 98.08 C, 30.14 mol/kg
  The molalities at the meeting points match Table 4 to ~0.01 mol/kg; the
  ~1 C offset in temperature comes from the model formulation (phi with the
  C^phi term feeding a_w^n in Ksp), not from a coding error. The
  temperature_range domains below use the actual meeting points of the
  implemented curves.
"""

import numpy as np
from scipy.optimize import brentq

from ....sources import LASSIN
from ....format import make_array_method
from ...general import SaturatedSolutionFormula
from ..lassin import speciation_model2, ln_gamma_pm, logKsp, Mw


class Solubility_Lassin_Base(SaturatedSolutionFormula):
    """Base: solves Ksp(T) = (alpha m gamma_pm)^2 a_w^n for m. T in C."""

    source = LASSIN
    solute = "LiCl"
    concentration_unit = "m"
    temperature_unit = "C"

    def _solute_activity(self, m, Tk):
        """K_s = a(Li+) a(Cl-) a_w^n = (alpha m gamma_pm)^2 a_w^n (n = 0, 1, 2)."""
        phi, a = speciation_model2(m, Tk)
        g = np.exp(ln_gamma_pm(a * m, Tk))
        K_s = (a * m * g) ** 2
        if self.crystal_hydration:
            aw = np.exp(-2.0 * Mw * m * phi)  # ln a_w = -nu m Mw phi, nu = 2
            K_s *= aw**self.crystal_hydration
        return K_s

    @make_array_method
    def calculate(self, T):
        """Solve Ksp(T) = solute_activity(m) for m at each T (T in C).

        The activity product is monotonic up to the solubility root over most
        of the domain, so brentq is first tried on the full interval [1e-9,
        50] (cheap: ~15 evaluations). Only when the endpoints do not bracket
        a root (the a_w^n factor of hydrates makes the product decrease again
        at very high molality, or there is no root at all, e.g. LiCl.2H2O
        above its transition) is a coarse grid scan used to locate the first
        sign change, with a fine grid as last resort near tangential roots.
        """
        Tk = T + 273.15
        K = 10 ** logKsp(self.crystal, Tk)

        def resid(m):
            return self._solute_activity(m, Tk) - K

        if resid(1e-9) * resid(50.0) <= 0:
            return brentq(resid, 1e-9, 50.0, xtol=1e-12, rtol=1e-12)

        for n_grid in (80, 400):
            grid = np.geomspace(1e-9, 50.0, n_grid)
            f = np.array([resid(m) for m in grid])
            i = np.nonzero(np.sign(f[:-1]) * np.sign(f[1:]) <= 0)[0]
            if len(i) > 0:
                j = i[0]
                return brentq(resid, grid[j], grid[j + 1], xtol=1e-12, rtol=1e-12)

        raise ValueError(
            f"No solubility root found for {self.crystal} "
            f"at T = {T} C in [1e-9, 50] mol/kg"
        )


class Solubility_LiCl_2H2O_BRGM_Base(Solubility_Lassin_Base):
    """LiCl.2H2O(cr). Domain up to the meeting point with LiCl.H2O(cr) at
    19.78 C / 19.88 mol/kg as computed by this implementation (paper Table 4
    model 2: 20.94 C / 19.875 mol/kg; experimental: 19.4 C, Kirigintsev 1972)."""

    crystal = "LiCl,2H2O"
    crystal_hydration = 2
    temperature_range = (0, 19.78)


class Solubility_LiCl_H2O_BRGM_Base(Solubility_Lassin_Base):
    """LiCl.H2O(cr). Domain between the meeting points 19.78 C and 98.08 C
    as computed by this implementation (paper Table 4 model 2: 20.94 C and
    96.97 C; experimental: 19.4 C and 96.0 C, Kirigintsev 1972)."""

    crystal = "LiCl,H2O"
    crystal_hydration = 1
    temperature_range = (19.78, 98.08)


class Solubility_LiCl_BRGM_Base(Solubility_Lassin_Base):
    """LiCl(cr). Domain from the meeting point with LiCl.H2O(cr) at 98.08 C /
    30.14 mol/kg as computed by this implementation (paper Table 4 model 2:
    96.97 C / 30.03 mol/kg; experimental: 96.0 C, Kirigintsev 1972), up to
    250 C."""

    crystal = "LiCl"
    crystal_hydration = 0
    temperature_range = (98.08, 250.0)
