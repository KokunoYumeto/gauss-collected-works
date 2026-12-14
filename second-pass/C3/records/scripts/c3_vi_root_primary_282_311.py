#!/usr/bin/env python3
"""Serialize individually viewed native VI witnesses, source leaves 282–311."""
from c3_vi_read_record import record

def rr(leaf, section, bands, finding, raised=(), primes=()):
    names=[f'VI{leaf:03d}-native-locator-{band}-{side}.png'
           for band in bands for side in ('left','right')]
    record(leaf, 'root', names, finding, raised=raised, primes=primes,
           selected_atom=r'^{\circ}', scope_id=f'root-{section}-{leaf}-primary')

rr(282,'S073',[2],r'The observation \(67^{\circ}20^{\prime}42^{\prime\prime}9\) has a round ring, a single minute stroke and paired seconds. The prose quantities \(44^{\prime\prime}\) and \(45^{\prime\prime}\) also have two detached oblique strokes.',raised=[1],primes=[1,2,3,4])
rr(284,'S074',[1],r'The three epoch entries at \(42,125,207\) have round raised rings, single minute strokes and paired second strokes. Each selected sign is fully visible above the lower crop boundary.',raised=[1,2,3],primes=range(1,7))
rr(285,'S075',[1,2],r'The four explicitly printed raised signs at \(42,233,171,13\) are round rings. Their minute marks have one oblique stroke and their seconds two; daily motion \(814^{\prime\prime}7201\) also has two separated strokes. The overlapping upper band supplies the complete signs clipped at the top of the middle band.',raised=range(1,5),primes=range(1,10))
rr(286,'S076',[1],r'The upper Ceres elements have round rings at \(78\) and \(108\), single minute strokes and paired second strokes. Daily motion \(770^{\prime\prime}8584\) has two separated oblique strokes.',raised=[1,2],primes=range(1,6))
rr(286,'S077',[3],r'The first Pallas observation row has round rings at \(236\) and \(8\), single minute strokes at \(48\) and \(10\), and paired second strokes at \(6\) and \(15\).',raised=[3,4],primes=range(6,10))
rr(288,'S079',[2],r'The first Vesta observation row has round rings at \(182\) and \(12\), single minute strokes at \(21\) and \(28\), and two separated second strokes at \(54\) and \(0\).',raised=[1,2],primes=range(1,5))
rr(290,'S080',[1,2],r'The epoch \(192^{\circ}23^{\prime}30^{\prime\prime}1\) has a round ring, one minute stroke and two second strokes. Daily motion \(981^{\prime\prime}7087\) has two detached strokes.',raised=[1],primes=[1,2,3])
rr(290,'S081',[3],r'The comparison-star coordinates and first observation row have four round rings at \(180,12,182,12\), single minute strokes and paired second strokes.',raised=range(2,6),primes=range(4,12))
rr(293,'S082',[2,3],r'The prose \(11^{\circ}\) has a round raised ring. The later \(1^{\prime}\) has one detached oblique stroke.',raised=[1],primes=[2])
rr(294,'S082',[1],r'The first coordinate entries have round rings at \(184\) and \(11\), with single minute and paired second strokes. The first marked residuals \(-2^{\prime\prime}4\) and \(+9^{\prime\prime}0\) each have two separated strokes.',raised=[1,2],primes=range(1,7))
rr(296,'S083',[1],r'The selected epoch and node entries at \(192\) and \(103\) have round rings, single minute strokes and paired second strokes. Daily motion \(981^{\prime\prime}8459\) has two detached strokes. Lower entries outside the upper native band receive no individual credit here.',raised=[1,3],primes=[1,2,3,6,7])
rr(297,'S084',[2],r'The two printed angles \(271^{\circ}0^{\prime}13^{\prime\prime}3\) and \(63^{\circ}12^{\prime}35^{\prime\prime}6\) have round rings, single minute strokes and paired second strokes.',raised=[1,2],primes=range(1,5))
rr(298,'S085',[1,2],r'The Juno opposition longitude \(236^{\circ}4^{\prime}57^{\prime\prime}6\) has a round open ring, one minute stroke and two separated second strokes.',raised=[1],primes=[1,2])
rr(299,'S086',[1],r'The comet elements at \(271\) and \(266\) have round rings, single minute strokes and paired second strokes. The following prose \(1^{\prime}\) has one detached stroke.',raised=[1,2],primes=range(1,6))
rr(301,'S087',[2],r'The inclination \(63^{\circ}12^{\prime}35^{\prime\prime}6\) has a round ring, one minute stroke and two separated second strokes.',raised=[1],primes=[1,2])
rr(303,'S088',[2],r'The first comet observation row has round rings at \(305\) and \(45\), single minute strokes and paired second strokes, including the pair after the zero.',raised=[1,2],primes=range(1,5))
rr(304,'S089',[2],r'The opposition longitude \(222^{\circ}14^{\prime}9^{\prime\prime}1\) has a round open ring, one minute stroke and two detached second strokes.',raised=[1],primes=[1,2])
rr(306,'S090',[1],r'The last observation coordinates at \(0\) and \(48\), and the revised inclination at \(63\), have round rings, single minute strokes and paired second strokes.',raised=[1,2,3],primes=range(1,7))
rr(307,'S091',[2],r'The visible aphelion and inclination have round rings at \(69\) and \(7\), single minute strokes and paired seconds. Daily motion \(978^{\prime\prime}8588\) and the explicitly marked node seconds \(57^{\prime\prime}3\) also have two strokes. The clipped epoch at the upper crop boundary is excluded.',raised=[2,3],primes=range(4,10))
rr(308,'S092',[2],r'The reference-star coordinates and first Vesta observation row have four round rings at \(352,8,353,9\). All four minute marks have one oblique stroke and all four second marks have two separated strokes.',raised=range(1,5),primes=range(1,9))
rr(310,'S093',[2],r'The Pallas and Juno first rows have four round rings at \(300,18,315,2\), single minute strokes and paired second strokes. The prose \(-4^{\prime}\), \(1^{\prime}\), and \(13^{\prime}\) each have one detached stroke.',raised=[3,4,5,6],primes=range(5,16))
rr(311,'S094',[2,3],r'The opposition longitude, first epoch and aphelion have round rings at \(310,320,53\), single minute strokes and paired second strokes. Daily motion \(814^{\prime\prime}324\) has two separated oblique strokes.',raised=[1,2,3],primes=range(1,8))
