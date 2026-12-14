#!/usr/bin/env python3
"""Serialize root's individually viewed native VI witnesses, 209–251.

Image display and contour judgments preceded this script. It records those
bounded views only; candidate enumeration and image preparation give no credit.
"""
from c3_vi_read_record import record

def rr(leaf, section, bands, finding, raised=(), primes=()):
    names=[f'VI{leaf:03d}-native-locator-{band}-{side}.png'
           for band in bands for side in ('left','right')]
    record(leaf, 'root', names, finding, raised=raised, primes=primes,
           selected_atom=r'^{\circ}', scope_id=f'root-{section}-{leaf}-primary')

rr(209,'S035',[1,2,3],r'The sole \(20^{\prime\prime}\) near the bottom has two detached oblique strokes.', primes=[1])
rr(211,'S036',[2],r'The elements \(77^{\circ}24^{\prime}55^{\prime\prime}9\) and \(326^{\circ}14^{\prime}45^{\prime\prime}\) have round raised rings. The three residual angles and daily motion \(770^{\prime\prime}7376\) show the stated one and two oblique strokes.',raised=[3,4],primes=range(7,18))
rr(214,'S036',[1],r'The closing \(17^{\circ}9^{\prime}\) of the preceding article has a round ring and one detached stroke.',raised=[1],primes=[1])
rr(215,'S037',[1,2],r'The two ephemeris pairs have round rings at \(177,17,177,14\). Their minute marks have one oblique stroke; the prose quantities \(5^{\prime\prime}29\) and \(3^{\prime\prime}44\) have two.',raised=range(1,5),primes=range(1,7))
rr(216,'S038',[2],r'Both observation tables show four round rings, at \(185,16,187,14\). The associated minute and second marks in the four first-row angles have one and two oblique strokes.',raised=range(1,5),primes=[1,2,4,5,7,8,11,12])
rr(218,'S039',[2],r'The inclination \(33^{\circ}39^{\prime}16^{\prime\prime}6\) and first observation angles \(183^{\circ}44^{\prime}6^{\prime\prime}3\), \(13^{\circ}54^{\prime}51^{\prime\prime}0\) have round rings and one/two oblique strokes. The clipped sign at the upper crop boundary receives no contour credit.',raised=[5,6,7],primes=range(9,15))
rr(224,'S040',[1,2],r'The first observation row has round rings at \(181\) and \(19\), single minute strokes and paired second strokes. The residuals \(+4^{\prime\prime}3\), \(-12^{\prime\prime}2\) and prose \(4^{\prime\prime}\) have two detached strokes.',raised=[1,2],primes=range(1,8))
rr(226,'S041',[2],r'The first row prints \(180^{\circ}56^{\prime}15^{\prime\prime}7\) and \(20^{\circ}2^{\prime}44^{\prime\prime}1\): two round rings, single minute strokes and paired second strokes. The two residual marks are paired too.',raised=[1,2],primes=range(1,7))
rr(228,'S042',[2],r'The elements show round rings at \(162,301,172\), single minute strokes and paired second strokes. Daily motion \(769^{\prime\prime}7263\) carries two oblique strokes.',raised=[1,2,3],primes=range(1,8))
rr(229,'S043',[2],r'The observation and closing opposition angles show round rings at \(182,17,26,17\). Their respective minute/second marks have one/two oblique strokes.',raised=[1,2,3,4],primes=[1,2,3,4,7,8,9,10])
rr(230,'S044',[2],r'The longitude formula has round rings at \(17,26,11\), and its angular arguments have single minute and paired second strokes. The visible \(231^{\prime\prime}94\) and \(442^{\prime\prime}65\) coefficients also have paired strokes.',raised=[1,2,3],primes=range(2,10))
rr(232,'S045',[1,2],r'The six raised signs in the comparison table, at \(267,267,5,5,267,5\), and the closing \(277\) are round rings. The corresponding minute marks and difference marks have one oblique stroke.',raised=range(1,8),primes=range(1,10))
rr(233,'S046',[2],r'The two \(2^{\circ}33^{\prime}\) arguments and the \(77^{\circ}19^{\prime}38^{\prime\prime}4\), \(326^{\circ}33^{\prime}10^{\prime\prime}\) elements have round rings. The selected variable and minute primes are single; the two second marks and \(770^{\prime\prime}764\) are paired.',raised=range(1,5),primes=range(9,17))
rr(237,'S048',[1],r'The closing \(7^{\prime}51^{\prime\prime}\) has one minute stroke and two separated second strokes.',primes=[1,2])
rr(237,'S049',[3],r'The next notice prints round rings in \(191^{\circ}27^{\prime}33^{\prime\prime}\) and \(17^{\circ}56^{\prime}20^{\prime\prime}\), with single minute and paired second strokes. The \(11\) and \(4\) residual second marks are paired.',raised=[1,2],primes=range(3,9))
rr(239,'S050',[2,3],r'The first observation row prints round rings in \(272^{\circ}58^{\prime}47^{\prime\prime}\) and \(7^{\circ}30^{\prime}40^{\prime\prime}\). Their minute/second marks and the residual \(+2^{\prime}2^{\prime\prime}\), \(-34^{\prime\prime}\) show one/two detached oblique strokes.',raised=[1,2],primes=range(1,8))
rr(240,'S051',[3],r'The prose \(2^{\prime\prime}\), \(230^{\prime\prime}00\) and \(231^{\prime\prime}00\) each have two detached oblique strokes.',primes=[16,17,18])
rr(241,'S051',[1,2],r'The prose \(360^{\circ}\) in the second right band carries a small round raised ring.',raised=[1])
rr(245,'S051',[1,2],r'The complete first row, viewed across the overlapping upper and middle bands, has six round rings at \(73,57,52,42,70,67\), followed by single minute strokes at \(58,4,12,42,32,21\).',raised=range(1,7),primes=range(1,7))
rr(249,'S052',[1,2,3],r'The upper notice has a round ring in \(275^{\circ}52^{\prime}35^{\prime\prime}9\), a single minute stroke and paired seconds. The \(-2^{\prime\prime}1\) and \(4^{\prime}6^{\prime\prime}\) marks retain those exact stroke counts.',raised=[1],primes=range(1,6))
rr(249,'S053',[1,2,3],r'The lower notice has round rings in \(278^{\circ}37^{\prime}10^{\prime\prime}1\) and \(10^{\circ}43^{\prime}18^{\prime\prime}7\), single minute strokes, and paired seconds in both angles and both residuals.',raised=[2,3],primes=range(6,12))
rr(250,'S054',[2],r'The observation row has round rings at \(283\) and \(15\); \(5^{\prime}39^{\prime\prime}9\) and \(42^{\prime}20^{\prime\prime}3\) show single minute and paired second strokes. Both residuals also have paired marks.',raised=[1,2],primes=range(1,7))
rr(250,'S055',[3],r'The elements have round rings at \(233,326,10\), single minute strokes and paired seconds. The daily motion \(770^{\prime\prime}650\) also has two separated oblique strokes.',raised=[3,4,5],primes=range(7,14))
rr(251,'S056',[3],r'The VII elements show round rings at \(221,78,172\), single minute strokes at \(29,4,28\), and paired second strokes at \(32,26,13\). Daily motion \(770^{\prime\prime}0446\) has two detached oblique strokes.',raised=[3,4,5],primes=range(7,14))
rr(207,'footnote17',[3],r'The printed footnote has a round ring in \(23^{\circ}28^{\prime}1^{\prime\prime}\), one minute stroke and two second strokes; its earlier \(10^{\prime\prime}\) also has two detached strokes.',raised=[8],primes=[26,27,28])
rr(224,'footnote20',[3],r'The footnote prints \(39^{\prime\prime}\) with two separated slanted strokes. The six other raised signs visible in the lower tables and closing paragraph are round rings at \(181,20,184,20,253,26\), each followed by one minute stroke.',raised=range(3,9),primes=range(8,15))
rr(228,'footnote21',[3],r'The footnote quantities \(13^{\prime}\), \(32^{\prime}\) and \(2^{\prime}\) each have a single detached oblique stroke.',primes=[8,9,10])
