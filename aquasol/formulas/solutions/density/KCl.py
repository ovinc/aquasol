"""Gathers the formulas for the density of KCl solutions.

see al_ghafri.py, krumgalz.py, tang.py moduled for more info

References
----------
- Laliberté, M. A
  Model for Calculating the Heat Capacity of Aqueous Solutions,
  with Updated Density and Viscosity Data.
  J. Chem. Eng. Data 54, 1725-1760 (2009).
  doi:10.1021/je8008123
"""

from .al_ghafri import Density_KCl_AlGhafri_Base
from .krumgalz import Density_KCl_Krumgalz_Base
from .tang import Density_KCl_Tang_Base
from ..laliberte import Density_Laliberte_Base


class Density_KCl_AlGhafri(Density_KCl_AlGhafri_Base):
    """Already defined in Al Ghafri module"""

    default = True


class Density_KCl_Krumgalz(Density_KCl_Krumgalz_Base):
    """Already defined in Krumgalz module and not default here"""

    pass


class Density_KCl_Tang(Density_KCl_Tang_Base):
    """Already defined in Tang module and not default here"""

    pass


class Density_KCl_Laliberte(Density_Laliberte_Base):
    solute = "KCl"
    coeffs = (
        -0.855928945959145,
        6.04073571306402,
        2.81787416217166,
        0.0253924645877338,
        2681.61723465886,
    )
    temperature_range = (5, 125)
    concentration_range = (0, 0.264280379722009)


# ========================== WRAP-UP OF FORMULAS =============================

Density_KCl_Formulas = (
    Density_KCl_AlGhafri,
    Density_KCl_Krumgalz,
    Density_KCl_Tang,
    Density_KCl_Laliberte,
)
