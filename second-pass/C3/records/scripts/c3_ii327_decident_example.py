#!/usr/bin/env python3
"""Finite counterexample to the literal expression on II scan327, Article14.

Gaussian integers are represented by integer pairs. The projection used here is
pi(a+bi)=(a mod3,b mod3), with multiplication (ac-bd,ad+bc) mod3.
The two displayed partitions contain exactly the eight nonzero residue classes.
No repaired general theorem is asserted by this computation.
"""
import json
from pathlib import Path


def add(z, w):
    return z[0]+w[0], z[1]+w[1]


def mul(z, w):
    return z[0]*w[0]-z[1]*w[1], z[0]*w[1]+z[1]*w[0]


def pi(z):
    return z[0] % 3, z[1] % 3


def rotate(z, exponent):
    for _ in range(exponent):
        z=mul((0,1),z)
    return z


def examine(name, base):
    classes=[[rotate(z,k) for z in base] for k in range(4)]
    projected=[{pi(z) for z in row} for row in classes]
    universe={(a,b) for a in range(3) for b in range(3)}-{(0,0)}
    assert set.union(*projected)==universe
    assert sum(map(len,projected))==8
    assert all(len(row)==2 for row in projected)
    for k in range(4):
        for exponent in (1,2,3):
            assert {pi(rotate(z,exponent)) for z in classes[k]}==projected[(k+exponent)%4]
    counts=[0,0,0,0]
    images=[]
    for z in base:
        image=mul((1,1),z)
        positions=[k for k in range(4) if pi(image) in projected[k]]
        assert len(positions)==1
        k=positions[0]
        counts[k]+=1
        images.append({'base point':z,'exact product by 1+i':image,
                       'residue pair':pi(image),'target class exponent':k})
    literal=counts[1]+2*counts[2]+3*counts[2]
    three_prime_comparison=counts[1]+2*counts[2]+3*counts[3]
    return {'partition':name,'classes as integer pairs':classes,
            'classes after pi':[sorted(row) for row in projected],
            'images of base class':images,'counts n,n1,n2,n3':counts,
            'printed expression before reduction':literal,
            'printed expression mod4':literal%4,
            'three-prime comparison before reduction':three_prime_comparison,
            'three-prime comparison mod4':three_prime_comparison%4}


def main():
    # Exact Bezout identity: (1+i)(2+i)-3i=1.
    bezout=add(mul((1,1),(2,1)),(0,-3))
    assert bezout==(1,0)
    # Check the displayed arithmetic on all81 pairs of the9 chosen residues.
    residues=[(a,b) for a in range(3) for b in range(3)]
    for z in residues:
        for w in residues:
            assert pi(add(z,w))==pi(add(pi(z),pi(w)))
            assert pi(mul(z,w))==pi(mul(pi(z),pi(w)))
    first=examine('A',[(1,0),(1,1)])
    second=examine('B',[(1,0),(-1,-1)])
    assert first['counts n,n1,n2,n3']==[1,0,0,1]
    assert second['counts n,n1,n2,n3']==[0,1,1,0]
    assert [first['printed expression mod4'],second['printed expression mod4']]==[0,2]
    assert [first['three-prime comparison mod4'],second['three-prime comparison mod4']]==[3,3]
    result={'modulus':[3,0],'multiplier':[1,1],'exact Bezout result':bezout,
            'residue-ring arithmetic pairs checked':81,'partitions':[first,second],
            'verdict':'The literal printed quantity gives0 and2 for the two valid partitions.'}
    target=Path(__file__).resolve().parents[1]/'knowledge/CHEATSHEET/cases/G022/computation.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
