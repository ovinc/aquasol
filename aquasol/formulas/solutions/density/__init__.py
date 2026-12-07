"""Density of solutions"""

from .AlCl3 import Density_AlCl3_Formulas
from .CaCl2 import Density_CaCl2_Formulas
from .K2SO4 import Density_K2SO4_Formulas
from .KCl import Density_KCl_Formulas
from .KI import Density_KI_Formulas
from .KNO3 import Density_KNO3_Formulas
from .LiCl import Density_LiCl_Formulas
from .MgCl2 import Density_MgCl2_Formulas
from .MgSO4 import Density_MgSO4_Formulas
from .Na2SO4 import Density_Na2SO4_Formulas
from .NaCl import Density_NaCl_Formulas
from .glycerol import Density_Glycerol_Formulas


DensityFormulas = (
    Density_AlCl3_Formulas
    + Density_CaCl2_Formulas
    + Density_K2SO4_Formulas
    + Density_KCl_Formulas
    + Density_KI_Formulas
    + Density_KNO3_Formulas
    + Density_LiCl_Formulas
    + Density_MgCl2_Formulas
    + Density_MgSO4_Formulas
    + Density_Na2SO4_Formulas
    + Density_NaCl_Formulas
    + Density_Glycerol_Formulas
    + ()
)
