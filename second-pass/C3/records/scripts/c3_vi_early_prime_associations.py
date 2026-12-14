#!/usr/bin/env python3
"""Bind only actually counted early prime examples to their physical tokens."""
from c3_vi_read_record import record
DATA=[
(15,2,[15,16,18,19,20,21],'The delta row has one then two strokes on successive labels; c and f each show separate one- and two-stroke runs. The triple rows were counted separately in the finite rare receipt.'),
(32,2,[1,2,3,4],'The first observation row has one minute stroke after7 and34 and two seconds strokes after19 and36.'),
(51,1,[1,2],'The opening observed angle has one detached stroke after34 and two after10, adjacent to the tall91 zero.'),
(70,2,[1,2],'The perihelion longitude has one detached stroke after43 and two after7, adjacent to the tall197 zero.'),
(74,3,[1],'The concluding agreement value7 carries two separated oblique strokes.'),
(98,2,[1,2],'The displayed angular result has one stroke after2 and two after31, adjacent to the tall178 zero.'),
(106,1,[1,2],'The opening inclination row has one detached stroke after38 and two after1, next to the tall34 zero.'),
(119,2,[1,2,3,4],'The Pallas values in the opening two-column element block have13 and49 each followed by one stroke;31 and20 each have two.'),
(125,1,[4,5,6,7,8,9,10,11],'The four opening limiting angles69/116/234/281 have one minute stroke and two seconds strokes in each value; the second stroke is detached in every selected pair.'),
(150,1,[1,2,3,4,5,6,7,8],'The upper calculation has single primes on both delta terms and t; the two A-double labels have two distinct strokes. The95 angle has34 single and36 double, and A-minus-A-prime has one stroke.'),
(152,2,[3,4,7,8],'The deferred sextant note has52 single and49 double; the body51-zero value has32 single and32 double.'),
(173,1,[1,2,3,4,5],'The opening mu/delta/phi display has two strokes after2739, one after26 and31, and two after4 and54.'),
(195,1,[1],'The rightmost refraction column shows74 followed by20 with exactly one raised oblique stroke.')]
for leaf,band,ordinals,finding in DATA:
 names=[f'VI{leaf:03d}-native-locator-{band}-{side}.png' for side in ('left','right')]
 record(leaf,'vi_notation',names,finding,primes=ordinals,scope_id=f'vi_notation-{leaf}-ordinary-prime-association')
 if leaf!=74:
  record(leaf,'root',names,finding,primes=ordinals,scope_id=f'root-{leaf}-reported-ordinary-prime-association',message_basis='Exact selected examples from root’s previously reported actual native views on this leaf: root explicitly described the separate one/two prime strokes in these angular or variable contexts. This row records that existing reported view, not a new inspection by the author.')
