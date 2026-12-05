"""Core parameters and functions of the BRGM Pitzer model for LiCl-H2O.

Source
------
- Lassin, A., Christov, C., André, L. & Azaroual, M. A thermodynamic model of
  aqueous electrolyte solution behavior and solid-liquid equilibrium in the
  Li-H-Na-K-Cl-OH-H2O system to very high concentrations (40 molal) and from
  0 to 250 °C. American Journal of Science 315, 204-256 (2015).
  https://doi.org/10.2475/03.2015.02

Equation references
-------------------
- Ion-interaction parameters P(T): eq. (7), Table 2 (a4 = a7 = a8 = 0,
  footnote a; Model 1 uses alpha1 = 2, alpha2 = 1, footnote b).
- log K of LiCl0(aq) formation and log Ksp of LiCl.nH2O(cr) dissolution
  (LiCl.nH2O(cr) = Li+ + Cl- + n H2O(l)): eq. (6), Table 3, Model 2.
- Osmotic coefficient phi: single-electrolyte consequence of eqs. (1)-(2),
  phi - 1 = -A_phi*sqrt(I)/(1 + b*sqrt(I)) + m*B^phi + m^2*C^phi.
- Water activity: ln a_w = -nu*m*Mw*phi with nu = 2 (defining relation used
  for the DRH values of Table 6).
- Model 2 (with neutral LiCl0(aq)) is recommended; neutral-ion interaction
  parameters lambda and zeta are set to 0 (p. 216).

Strategy
--------
Pitzer specific-interaction formalism as formulated by Harvie & Weare (1980,
  Geochim. Cosmochim. Acta 44, 507-516) from Pitzer (1973, J. Phys. Chem. 77,
  2300); eqs. (1)-(2) of Lassin et al. are in that convention. Two binary
  parameterizations of LiCl-H2O are implemented: model 1 (fully dissociated,
  4 parameters incl. beta2, alpha1 = 2, alpha2 = 1) and model 2 (3 parameters
  plus the LiCl0(aq) contact ion pair, recommended by the paper). Model 2
  first solves the association equilibrium for the dissociated fraction
  alpha at the ionic strength I = alpha*m, then evaluates the osmotic
  coefficient and ln a_w = -2 m Mw phi. All temperature dependence enters
  through eq. (7) for the Pitzer parameters, eq. (6) for log K / log Ksp, and
  the tabulated A_phi(T). Solid solubilities are obtained elsewhere (see
  formulas/solutions/solubility/lassin.py) by solving Ksp(T) =
  (alpha m gamma_pm)^2 a_w^n for m.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

Mw = 0.01801528  # molar mass of water, kg/mol
B = 1.2  # Pitzer universal constant, kg^1/2 mol^-1/2
ALPHA1, ALPHA2 = 2.0, 1.0  # Table 2 footnote b (model 1: alpha2 = 1)

# Debye-Hueckel A_phi (kg^1/2 mol^-1/2) for water at saturation pressure.
# A_phi is exactly proportional to sqrt(rho_w) * (eps_r * T)^(-3/2); the
# tabulated values below are computed from reference dielectric-constant and
# density data (Bradley & Pitzer 1979 up to 100 C; Pitzer et al. 1984 / IAPWS
# values above) and anchored at A_phi(298.15 K) = 0.3915, as used in PhreeqC
# for Lassin et al. (2015). PCHIP interpolation keeps A_phi smooth/monotonic.
_A_PHI_T = np.array([273.15, 298.15, 323.15, 373.15, 523.15])  # K
_A_PHI_V = np.array([0.3770, 0.3915, 0.4089, 0.4636, 0.7307])
_A_PHI_INTERP = PchipInterpolator(_A_PHI_T, _A_PHI_V)


def A_phi(T):
    """Debye-Hueckel A_phi (kg^1/2 mol^-1/2), as used in the paper
    (Bradley & Pitzer 1979; Pitzer et al. 1984). A_phi(298.15 K) = 0.3915.
    Valid 273.15-523.15 K (0-250 C). T in K."""
    out = _A_PHI_INTERP(T)
    return out.item() if np.ndim(out) == 0 else out


def param_T(a, T):
    """Eq. (7); a4 = a7 = a8 = 0 (Table 2 footnote a). a = [a1, a2, a3, a5, a6]."""
    return a[0] + a[1] * T + a[2] * T**2 + a[3] / T + a[4] * np.log(T)


def logK_eq6(A, T):
    """Eq. (6): log10 K = A1 + A2*T + A3/T + A4*log10(T) + A5/T^2. T in K."""
    return A[0] + A[1] * T + A[2] / T + A[3] * np.log10(T) + A[4] / T**2


# ---- Table 2, LiCl-H2O binary interaction parameters ([a1, a2, a3, a5, a6]) ----
M1 = {
    "b0": [0.5015472, -2.206e-3, 2.349e-6, 45.28407, 0],
    "b1": [13.21831, -0.071394, 8.772e-5, 85.25804, 0],
    "b2": [-6.01484, 0.030441, -3.530e-5, 0, 0],
    "c": [-0.02991, 9.91e-5, -9.60e-8, 1.51258, 0],
}
M2 = {
    "b0": [0.2185836, -2.51e-4, 0, 9.696362, 0],
    "b1": [-0.583294, 2.165e-3, 0, 3.722014, 0],
    "c": [-0.01755, 1.64e-5, 0, 3.56052, 0],
}

# ---- Table 3, model 2 ----
LOGK_LICL0 = (-3.5869, 0.007566, -1254.4, 0, 0)  # Li+ + Cl- = LiCl0(aq), 0-250 C
KSP_COEFFS = {  # LiCl.nH2O(cr) = Li+ + Cl- + n H2O
    "LiCl,2H2O": (6.1532, -0.0064179, 0, 0, 0),  # 0-20 C
    "LiCl,H2O": (36.2702, 0.005655998, 2.696341, -13.2627354, 0),  # 0-110 C
    "LiCl": (29.9783, -0.004068, 1.15421, -9.05005, 0),  # 90-250 C
}


def logK_LiCl0(T):
    """log10 K of formation of LiCl0(aq), eq. (6), Table 3 model 2. T in K."""
    return logK_eq6(LOGK_LICL0, T)


def logKsp(crystal, T):
    """log10 Ksp of LiCl.nH2O(cr) dissolution, eq. (6), Table 3 model 2. T in K."""
    return logK_eq6(KSP_COEFFS[crystal], T)


def _fk(x):
    """g(x) = 2(1-(1+x)e^-x)/x^2, kernel for B^gamma; limit 1 at x=0."""
    x = np.asarray(x, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        g = np.where(np.abs(x) < 1e-8, 1.0 - x / 3.0,
                     2.0 * (1.0 - (1.0 + x) * np.exp(-x)) / x**2)
    return g.item() if g.ndim == 0 else g


def _gprime(x):
    """dg/dx for g = _fk; limit -2/3 at x=0 (series -2/3 + x/2 - x^2/5)."""
    x = np.asarray(x, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        gp = np.where(np.abs(x) < 1e-8, -2.0 / 3.0 + x / 2.0 - x**2 / 5.0,
                      2.0 * np.exp(-x) / x
                      - 4.0 * (1.0 - (1.0 + x) * np.exp(-x)) / x**3)
    return gp.item() if gp.ndim == 0 else gp


def _p(param_set, T):
    return {k: param_T(v, T) for k, v in param_set.items()}


# ---------------- Model 1: fully dissociated, 4-parameter Pitzer ----------------


def phi_model1(m, T):
    """Osmotic coefficient, model 1. Eqs. (1)-(2), single 1-1 electrolyte:
    phi - 1 = -A_phi*sqrt(I)/(1 + b*sqrt(I)) + m*B^phi + m^2*C^phi, I = m.
    m in mol/kg, T in K."""
    if m <= 0:
        return 1.0
    p = _p(M1, T)
    s = np.sqrt(m)
    Bphi = p["b0"] + p["b1"] * np.exp(-ALPHA1 * s) + p["b2"] * np.exp(-ALPHA2 * s)
    return 1 + (-A_phi(T) * m**1.5 / (1 + B * s)
                + m**2 * (Bphi + m * p["c"])) / m


def aw_model1(m, T):
    """Water activity, model 1: ln a_w = -nu m Mw phi, nu = 2.
    m in mol/kg, T in K."""
    m_arr = np.atleast_1d(np.asarray(m, dtype=float))
    out = np.array([1.0 if mi <= 0 else np.exp(-2 * mi * Mw * phi_model1(mi, T))
                    for mi in m_arr])
    return out[0] if np.asarray(m).ndim == 0 else out


# ------------- Model 2: Li+, Cl- + neutral LiCl0(aq) (recommended) -------------


def ln_gamma_pm(m_s, T, p=None):
    """log10-free ln of the mean ionic activity coefficient of the dissociated
    part at molality m_s, from eqs. (1)-(2): ln gamma_pm = F + 2 m B^gamma
    + 3 m^2 C^gamma with C^gamma = C^phi/2 (Table 2 lists C^phi).
    m_s in mol/kg, T in K."""
    if m_s <= 0:
        return 0.0
    if p is None:
        p = _p(M2, T)
    s = np.sqrt(m_s)
    x = ALPHA1 * s
    b = p["b0"] + p["b1"] * _fk(x)                       # B(I)
    bp = p["b1"] * _gprime(x) * ALPHA1 / (2 * s)          # dB/dI
    F = -A_phi(T) * (s / (1 + B * s) + (2 / B) * np.log(1 + B * s))
    F += m_s**2 * bp                                      # I^2 * B' term
    return F + 2 * m_s * b + 1.5 * m_s**2 * p["c"]


def alpha_assoc(m, T, p=None):
    """Dissociated fraction alpha. Solves K_f = (1-a)m / ((a m)^2 gamma_pm^2)
    for the associated fraction beta = 1-a in log space (robust at low m).
    K_f from eq. (6), Table 3 model 2. m in mol/kg, T in K."""
    if m <= 0:
        return 1.0
    if p is None:
        p = _p(M2, T)
    logKf = logK_LiCl0(T) * np.log(10.0)

    def resid(ln_beta):
        beta = np.exp(ln_beta)
        a = 1.0 - beta
        return (ln_beta + np.log(m) - 2.0 * np.log(a * m)
                - 2.0 * ln_gamma_pm(a * m, T, p)) - logKf

    ln_beta = brentq(resid, -690.0, -1e-12, xtol=1e-12, rtol=1e-13)
    return 1.0 - np.exp(ln_beta)


def speciation_model2(m, T):
    """Returns (phi, alpha). phi from eqs. (1)-(2) with I = alpha*m:
    phi - 1 = [-A_phi I^3/2/(1+b sqrt(I)) + I^2 (B^phi + 1.5 I C^phi)] / m.
    The 1.5 factor on the C^phi term (vs 1.0 in phi_model1) is required to
    reproduce Table 6 model 2 exactly (phi^s = 2.956, DRH = 11.68% at 298.15 K).
    m in mol/kg, T in K."""
    if m <= 0:
        return 1.0, 1.0
    p = _p(M2, T)
    a = alpha_assoc(m, T, p)
    I = a * m
    s = np.sqrt(I)
    Bphi = p["b0"] + p["b1"] * np.exp(-ALPHA1 * s)
    phi = 1 + (-A_phi(T) * I**1.5 / (1 + B * s)
               + I**2 * (Bphi + 1.5 * I * p["c"])) / m
    return phi, a


def aw_model2(m, T):
    """Water activity, model 2: ln a_w = -nu m Mw phi with nu = 2.
    m in mol/kg, T in K."""
    m_arr = np.atleast_1d(np.asarray(m, dtype=float))
    out = np.array([1.0 if mi <= 0
                    else np.exp(-2.0 * Mw * mi * speciation_model2(mi, T)[0])
                    for mi in m_arr])
    return out[0] if np.asarray(m).ndim == 0 else out
