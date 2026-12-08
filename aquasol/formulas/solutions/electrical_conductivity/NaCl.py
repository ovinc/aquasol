"""Gathers the formulas for the electrical conductivity of NaCl solutions.

Note
----
When adding source, make sure to make a function that has two parameters:
- w (weight fraction), range 0-1 or other concentration quantity
- T (temperature), in K
and returns one parameter
- sigma, electrical conductivity, in S/m
Also, add the name of the function to the formulas dictionary at the end of the
file.

Sources
-------
"""

from ...general import SolutionFormula


# ========================== WRAP-UP OF FORMULAS =============================

ElectricalConductivity_NaCl_Formulas = ()
