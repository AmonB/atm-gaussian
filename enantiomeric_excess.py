import numpy
from decimal import Decimal, ROUND_HALF_UP


def ee(delta_G, temperature=298.15, r=1.987):
    boltzmann_p = numpy.exp(abs(delta_G*1000)/(r*temperature))
    e_more = boltzmann_p/(boltzmann_p+1)
    e_less = 1 - e_more
    e_e = Decimal((e_more-e_less)*100).quantize(Decimal('0.1'), ROUND_HALF_UP)
    e_r = Decimal(e_more/e_less).quantize(Decimal('0.1'), ROUND_HALF_UP)
    print("the enantiomeric ratio  is {}: 1".format(e_r))
    print("the enantiomeric excess is {}%".format(e_e))



