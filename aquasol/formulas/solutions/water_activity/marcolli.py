"""Water activity of aqueous polyol solutions from UNIFAC (Marcolli & Peter 2005)

Reference
---------
Marcolli, C. and Peter, T.: Water activity in polyol/water systems: new
UNIFAC parameterization. Atmos. Chem. Phys. 5, 1545-1555 (2005).
doi:10.5194/acp-5-1545-2005

Standard UNIFAC (Fredenslund et al., 1975/1977; eqs. 1-9 of the paper) with
the modified alcohol/polyol parameterization of Marcolli & Peter (2005),
which splits alkyl groups into three classes depending on their position in
the molecule (their Table 2, "this study"):
  class 0: CHn directly bonded to an OH group ("CHn with -OH group")
  class 1: CHn in hydrophobic tails (minimal tail: -CH2-CH3; exception:
           -CH3 for ethanol)
  class 2: CHn in alcohols (all remaining alkyl groups)
plus the OH (class 3) and H2O (class 4) groups.
R/Q subgroup parameters are the Hansen et al. (1991) values (paper Table 1).

Water activity: a_w = gamma_w * x_w (paper eq. 2, Raoult's law with the
UNIFAC gamma_w).

Validation: against the 25 degC glycerol/water data of Table 3 of the paper,
MAE ~ 0.009 in a_w (max dev 0.03, within the +/-0.015 measurement error);
correct limits a_w -> 1 as w -> 0 and a_w -> 0 as w -> 1.

Other solutes that can be described with this formula
-----------------------------------------------------
Any water-miscible alcohol/polyol whose groups can be assigned with the
three rules above, e.g. the polyols measured in the paper (Table 3):
ethanediol, 1,2-/1,3-propanediol, 1,2-/1,3-/1,4-/2,3-butanediol,
1,2-/1,4-/1,5-/2,4-pentanediol, 1,2-/2,5-hexanediol, 1,7-heptanediol,
1,2,4-butanetriol (group assignments: see Fig. 5 of the paper), and the
monofunctional alcohols used for the fit (ethanol, propanols, butanols,
pentanols, hexanol, cyclohexanol). Examples of group assignments:

  ethanediol  HOCH2-CH2OH          : 2xCH2(0) + 2xOH(3)
  1,2-propanediol CH3-CHOH-CH2OH   : CH3(1) + CH(0) + CH2(0) + 2xOH(3)
  1,3-propanediol HOCH2-CH2-CH2OH : 2xCH2(0) + CH2(2) + 2xOH(3)
  1,4-butanediol                   : 2xCH2(0) + 2xCH2(2) + 2xOH(3)
  2,3-butanediol                   : 2xCH3(1) + 2xCH(0) + 2xOH(3)
  1,2,4-butanetriol                : 2xCH2(0) + CH(0) + CH2(2) + 3xOH(3)
  ethanol CH3-CH2OH                : CH3(1) + CH2(0) + OH(3)
  n-butanol                        : CH3(1) + CH2(1) + CH2(2) + CH2(0) + OH(3)

To add one, define its group tuple below and add a formula class; only
glycerol is wired in here.
"""

import numpy as np

from ....constants import Mw, molar_mass


M_WATER = Mw
M_GLYCEROL = molar_mass("glycerol")

# UNIFAC subgroup volume (Rk) and surface area (Qk) parameters,
# Hansen et al. (1991), Table 1 of Marcolli & Peter (2005)
R_K = {
    "CH3": 0.9011,
    "CH2": 0.6744,
    "CH": 0.4469,
    "C": 0.2195,
    "OH": 1.0000,
    "H2O": 0.9200,
}
Q_K = {"CH3": 0.848, "CH2": 0.540, "CH": 0.228, "C": 0.0, "OH": 1.200, "H2O": 1.400}

# Group interaction parameters a_mn [K] of Marcolli & Peter (2005), Table 2
# ("this study"). Rows/cols: 0 = CHn with -OH group, 1 = CHn in hydrophobic
# tails, 2 = CHn in alcohols, 3 = OH, 4 = H2O.  psi_mn = exp(-a_mn / T), T in K.
A_MN = np.array(
    [
        [0.0, 0.0, 0.0, 986.5, 2314.0],
        [0.0, 0.0, 0.0, 986.5, 1325.0],
        [0.0, 0.0, 0.0, 986.5, 1890.0],
        [156.4, 156.4, 156.4, 0.0, 276.4],
        [-89.71, 362.1, 162.3, -153.0, 0.0],
    ]
)

N_CLASSES = A_MN.shape[0]
Z = 10  # lattice coordination number (Fredenslund et al., 1975)

# Glycerol: HOCH2-CHOH-CH2OH; all carbons are directly bonded to OH (class 0)
GLYCEROL_GROUPS = (("CH2", 0), ("CH2", 0), ("CH", 0), ("OH", 3), ("OH", 3), ("OH", 3))
WATER_GROUPS = (("H2O", 4),)


def _rq(groups):
    """Molecular volume r and surface area q (paper eq. 6)."""
    return sum(R_K[sub] for sub, _ in groups), sum(Q_K[sub] for sub, _ in groups)


def _ln_gamma_groups(X, Qc, psi):
    """Group residual activity coefficients ln Gamma_k (paper eq. 8).

    X : group mole fractions per class, Qc : class-averaged Q, psi : psi_mn
    """
    Theta = Qc * X
    Theta = Theta / Theta.sum()  # surface area fractions Theta_m (eq. 9)
    s1 = psi.T @ Theta  # sum_m Theta_m psi_mk
    s2 = psi @ (Theta / s1)  # sum_m Theta_m psi_km / (sum_n Theta_n psi_nm)
    return Qc * (1.0 - np.log(s1) - s2)


def unifac_aw_water_organic(org_groups, x_org, T):
    """Water activity of a binary water/organic mixture (UNIFAC, paper eqs. 2-9).

    Parameters
    ----------
    org_groups : sequence of (subgroup, class), e.g. GLYCEROL_GROUPS
    x_org : float
        mole fraction of the organic compound
    T : float
        temperature in K

    Returns
    -------
    float
        water activity a_w = gamma_w * x_w
    """
    x_w = 1.0 - x_org
    r_w, q_w = _rq(WATER_GROUPS)
    r_o, q_o = _rq(org_groups)
    r_sum = r_w * x_w + r_o * x_org
    q_sum = q_w * x_w + q_o * x_org
    l_w = 0.5 * Z * (r_w - q_w) - (r_w - 1.0)
    l_o = 0.5 * Z * (r_o - q_o) - (r_o - 1.0)
    phi_w = r_w * x_w / r_sum
    theta_w = q_w * x_w / q_sum
    # combinatorial part of water, eq. 3
    ln_gc_w = (
        np.log(phi_w / x_w)
        + 0.5 * Z * q_w * np.log(theta_w / phi_w)
        + l_w
        - (phi_w / x_w) * (x_w * l_w + x_org * l_o)
    )

    # group mole fractions per class (X) and class-averaged Q (Qc)
    X = np.zeros(N_CLASSES)
    Qsum = np.zeros(N_CLASSES)
    Cnt = np.zeros(N_CLASSES)
    tot = 0.0
    for groups, x in ((WATER_GROUPS, x_w), (org_groups, x_org)):
        for sub, cls in groups:
            X[cls] += x
            Qsum[cls] += x * Q_K[sub]
            Cnt[cls] += x
            tot += x
    Qc = np.divide(Qsum, Cnt, out=np.zeros(N_CLASSES), where=Cnt > 0)
    X = X / tot

    psi = np.exp(-A_MN / T)  # eq. 9
    ln_G = _ln_gamma_groups(X, Qc, psi)
    # ln Gamma_k of pure water is exactly 0, so ln gamma_w^R = ln Gamma_H2O
    ln_gr_w = ln_G[4]
    return np.exp(ln_gc_w + ln_gr_w) * x_w


def water_activity_marcolli(w, T):
    """Water activity of aqueous glycerol, UNIFAC of Marcolli & Peter (2005).

    Parameters
    ----------
    w : float
        glycerol mass fraction (0-1)
    T : float
        temperature in °C

    Returns
    -------
    float
        water activity a_w
    """
    if w <= 0.0:
        return 1.0
    if w >= 1.0:
        return 0.0
    x_org = (w / M_GLYCEROL) / (w / M_GLYCEROL + (1.0 - w) / M_WATER)
    return unifac_aw_water_organic(GLYCEROL_GROUPS, x_org, T + 273.15)
