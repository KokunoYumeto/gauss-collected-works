#!/usr/bin/env python3
"""Record root's actual bounded native VI views, source leaves 252–280."""
from c3_vi_read_record import record

def rr(leaf, section, bands, finding, raised=(), primes=()):
    names=[f'VI{leaf:03d}-native-locator-{band}-{side}.png'
           for band in bands for side in ('left','right')]
    record(leaf, 'root', names, finding, raised=raised, primes=primes,
           selected_atom=r'^{\circ}', scope_id=f'root-{section}-{leaf}-primary')

rr(252,'S057',[2],r'The nine selected raised contours at \(220,1,220,2,218,46,220,26,148\) are round open rings. The corresponding minute marks have one oblique stroke and the three selected second marks have two.',raised=range(1,10),primes=range(1,13))
rr(253,'S057',[2],r'The three formula angles and the two closing prose angles have round rings at \(240,148,334,240,28\). Each selected minute and second mark has one and two separated oblique strokes respectively.',raised=range(4,9),primes=range(7,17))
rr(253,'S058',[3],r'The next notice prints round rings at \(0,1,359\). The four selected minute and second pairs have one and two oblique strokes.',raised=range(9,12),primes=range(17,25))
rr(255,'S059',[2,3],r'The lower elements have round rings in \(24^{\circ}53^{\prime}44^{\prime\prime}\) and \(15^{\circ}12^{\prime}39^{\prime\prime}\), with single minute and paired second strokes. Daily motion \(725^{\prime\prime}18\) also has two separated strokes.',raised=[1,2],primes=range(5,10))
rr(261,'S060',[2],r'The first comparison-star entries have round rings at \(358\) and \(5\), single minute strokes and paired second strokes. The \(+46^{\prime\prime}1\) and \(-20^{\prime\prime}0\) residuals also have paired strokes.',raised=[1,2],primes=range(1,7))
rr(263,'S062',[2,3],r'The lower elements have round rings at \(22,233,171\), single minute strokes and paired second strokes, including the two strokes after the zero in the last angle. Daily motion \(842^{\prime\prime}75\) has two separated strokes.',raised=[1,2,3],primes=range(1,8))
rr(265,'S062',[1],r'The closing prose angles at \(176\) and \(2\), and the first comparison row at \(355\) and \(9\), have round rings. The selected minutes have single oblique strokes and the comparison-row seconds have two.',raised=range(1,5),primes=range(1,7))
rr(265,'S063',[2],r'The next Juno elements begin with \(42^{\circ}41^{\prime}34^{\prime\prime}\): a round ring, one minute stroke and two second strokes. Daily motion \(812^{\prime\prime}091\) has two separated strokes.',raised=[5],primes=[7,8,9])
rr(267,'S064',[1,2],r'The three elements have round rings at \(312,326,80\), single minute strokes and paired second strokes. Daily motion \(771^{\prime\prime}0524\) has two separated strokes.',raised=[1,2,3],primes=range(1,8))
rr(268,'S065',[1,2],r'The elements have four round rings at \(221,301,172,34\), single minute strokes and paired second strokes. Daily motion \(771^{\prime\prime}6802\) has two separated strokes.',raised=range(1,5),primes=range(1,10))
rr(269,'S066',[2],r'The comparison row has round rings at \(357\) and \(10\), and the lower epoch angle has a round ring at \(42\). The selected minute marks are single; the second marks, both residuals and daily motion \(815^{\prime\prime}9595\) are paired.',raised=[3,4,5],primes=range(5,14))
rr(270,'S067',[1,2,3],r'The sole \(340^{\circ}11^{\prime}\) near the bottom has a round open ring and one detached oblique minute stroke.',raised=[1],primes=[1])
rr(271,'S068',[2],r'The first observation and lower element have round rings at \(353,23,109\), single minute strokes and paired second strokes.',raised=[1,2,3],primes=range(1,7))
rr(272,'S069',[2,3],r'The three first-observation groups have six round rings at \(109,23,70,19,173,0\), with single minute and paired second strokes. The seven later prose quantities, including the marks beside printed half fractions, each have one detached stroke.',raised=range(1,7),primes=range(1,20))
rr(276,'S071',[2],r'The orbital elements have round rings at \(16\) and \(109\); the first table row has round rings at \(14\) and \(39\). Their minute marks have one stroke and their second marks two; the two first-row residual pairs also show one and two separated strokes.',raised=range(1,5),primes=range(1,13))
rr(279,'S071',[2],r'The two prose angles \(4^{\circ}\), \(5^{\circ}\) and the table angles \(90^{\circ}17^{\prime}\), \(97^{\circ}21^{\prime}\) have round rings. Both table minute marks have one detached oblique stroke. These views bind both currently bare and already braced circle tokens.',raised=range(1,5),primes=[1,2])
rr(280,'S072',[2],r'The first row of the parabolic and elliptic comparison tables has four round rings at \(29,30,29,30\). All selected minute marks have one oblique stroke and all second marks, including the residuals, have two separated strokes.',raised=range(1,5),primes=range(1,16))
