"""Concrete modular-power check for the printed example on Volume I scan 64."""
def period(a, modulus):
    values = []
    value = 1
    for exponent in range(1, modulus + 1):
        value = value * a % modulus
        values.append(value)
        if value == 1:
            return values
    raise ValueError('No return to unity in the searched range')

if __name__ == '__main__':
    for a in (2, 3, 27, 54):
        values = period(a, 73)
        print(f'{a}: order {len(values)} modulo 73; successive powers {values}')
    print('54^4 mod 73 =', pow(54, 4, 73))
    print('54^36 mod 73 =', pow(54, 36, 73))
