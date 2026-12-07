"""Viscosity of solutions"""


from .AlCl3 import ViscosityFormulas_AlCl3
from .CaCl2 import ViscosityFormulas_CaCl2
from .K2SO4 import ViscosityFormulas_K2SO4
from .KCl import ViscosityFormulas_KCl
from .KI import ViscosityFormulas_KI
from .KNO3 import ViscosityFormulas_KNO3
from .LiCl import ViscosityFormulas_LiCl
from .MgCl2 import ViscosityFormulas_MgCl2
from .MgSO4 import ViscosityFormulas_MgSO4
from .Na2SO4 import ViscosityFormulas_Na2SO4
from .NaCl import ViscosityFormulas_NaCl
from .glycerol import ViscosityFormulas_Glycerol


ViscosityFormulas = (
    ViscosityFormulas_AlCl3
    + ViscosityFormulas_CaCl2
    + ViscosityFormulas_K2SO4
    + ViscosityFormulas_KCl
    + ViscosityFormulas_KI
    + ViscosityFormulas_KNO3
    + ViscosityFormulas_LiCl
    + ViscosityFormulas_MgCl2
    + ViscosityFormulas_MgSO4
    + ViscosityFormulas_Na2SO4
    + ViscosityFormulas_NaCl
    + ViscosityFormulas_Glycerol
    + ()
)
