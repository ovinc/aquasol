"""Gathers the formulas for the solubility of LiCl solutions.

Sources
-------
- CRC Handbook of Chemistry and Physics, 104th Edition
  Section: 4 | Solubility of Common Inorganic Salts as a Function of Temperature
  https://hbcp.chemnetbase.com/documents/04_29/04_29_0001.xhtml?dswid=7662

- Lassin, A., Christov, C., André, L. & Azaroual, M. American Journal of
  Science 315, 204-256 (2015). https://doi.org/10.2475/03.2015.02
  Table 3 (log Ksp, eq. 6); LiCl.nH2O(cr) = Li+ + Cl- + n H2O(l).
  Phase transitions in contact with solution (Kirigintsev et al. 1972):
  LiCl.2H2O(cr) -> LiCl.H2O(cr) at 292.55 K; LiCl.H2O(cr) -> LiCl(cr) at 369.15 K.
"""

"""Gathers the formulas for the solubility of LiCl solutions.

Sources
-------
* CRC Handbook ... (as before)

* Lassin, A., Christov, C., André, L. & Azaroual, M. ... Am. J. Sci. 315,
  204-256 (2015). https://doi.org/10.2475/03.2015.02
"""

from .crc_handbook import Solubility_LiCl_CRCHandbook_Base
from .lassin import (
    Solubility_LiCl_2H2O_BRGM_Base,
    Solubility_LiCl_H2O_BRGM_Base,
    Solubility_LiCl_BRGM_Base,
)


class Solubility_LiCl_CRCHandbook(Solubility_LiCl_CRCHandbook_Base):
    pass


class Solubility_LiCl_2H2O_BRGM(Solubility_LiCl_2H2O_BRGM_Base):
    default = True


class Solubility_LiCl_H2O_BRGM(Solubility_LiCl_H2O_BRGM_Base):
    default = True


class Solubility_LiCl_BRGM(Solubility_LiCl_BRGM_Base):
    default = True


SolubilityFormulas_LiCl = (
    Solubility_LiCl_2H2O_BRGM,
    Solubility_LiCl_H2O_BRGM,
    Solubility_LiCl_BRGM,
    Solubility_LiCl_CRCHandbook,
)
