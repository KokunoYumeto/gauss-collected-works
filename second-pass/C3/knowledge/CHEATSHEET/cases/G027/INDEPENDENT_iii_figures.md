# Independent finite checks — A0004 / G027

## Native reading

I personally opened the three table crops prepared in G025, the three same-page context crops prepared in G027, and the two bounded recurrence/context crops from native leaf 370. Their exact hashes are listed in `independent_iii_figures.json`. The two additional crop coordinates and native-source hash are in `independent_recurrence_crop_manifest.json`.

The fourth row of the first table has the middle member

\[
4(x^{\prime\prime\prime}-y^{\prime\prime\prime}),
\]

with an empty superscript field after the closing parenthesis. The preceding three rows have visible squares in their corresponding expressions. The same-page context gives the squared-difference identities with coefficient \(\tfrac14\), followed by the stated initial values \(x=\sqrt2\), \(y=1\).

The first right-hand entry of the second table reads

\[
xx-y^{\prime}y^{\prime}=59.
\]

The paired left crop visibly supplies \(x=7.9868500\) and \(y^{\prime}=4.395207\). The two primes on the latter product are separately visible. No formula has been changed in any edition.

## First entry: exact coefficient certificate for the finite assignment

Write \(a_j\) and \(b_j\) for the values of the printed \(x\) and \(y\) with exactly \(j\) prime strokes, for the five finite indices \(j=0,1,2,3,4\). The assignment starts at

\[
a_0=\sqrt2,\qquad b_0=1,
\]

and evaluates the four printed arithmetic/geometric steps:

\[
a_{j+1}=\frac{a_j+b_j}{2},\qquad
b_{j+1}=\sqrt{a_jb_j}>0,
\qquad j=0,1,2,3.
\]

The positive square-root choice was read in the native 370 prose immediately below the displayed recurrence.

Let \(K=\overline{\mathbb Q}\cap\mathbb R\). The concrete evaluation homomorphism

\[
\rho:\mathbb Q[U,V,W,Z]\longrightarrow K
\]

has generator images

\[
U\mapsto a_3,\quad V\mapsto b_3,\quad
W\mapsto a_4,\quad Z\mapsto b_4.
\]

Explicitly, it sends

\[
\sum c_{ijkl}U^iV^jW^kZ^l
\quad\longmapsto\quad
\sum c_{ijkl}a_3^i b_3^j a_4^k b_4^l.
\]

Coefficient addition gives preservation of addition. Multiplying two finite monomial sums adds their exponent tuples, so the displayed assignment preserves multiplication and the constant \(1\). This specifies the exact map used in the check.

The difference between the two printed members is the image of

\[
F=16(W^2-Z^2)-4(U-V).
\]

The independent coefficient calculation verifies the polynomial identity

\[
\begin{aligned}
F={}&4(U-V)(U-V-1)\\
&+4(2W-U-V)(2W+U+V)\\
&-16(Z^2-UV).
\end{aligned}
\]

The script expands both sides as rational coefficient dictionaries and obtains an empty difference dictionary. Under the concrete assignment, the last two summands vanish because

\[
2a_4-a_3-b_3=0,\qquad b_4^2-a_3b_3=0.
\]

For the three specific earlier evaluations, expansion of each squared average gives

\[
a_j^2-b_j^2=\frac{(a_{j-1}-b_{j-1})^2}{4}>0,
\qquad j=1,2,3.
\]

Their explicit positive average/root values satisfy

\[
1<b_j<a_j<\sqrt2<\frac32,
\qquad j=1,2,3.
\]

Thus \(d=a_3-b_3\) lies strictly between \(0\) and \(\tfrac12\), and the exact image of the printed difference is

\[
\rho(F)=4d(d-1)<0.
\]

The two printed members are therefore unequal at the stated finite assignment. Decimal diagnostics, which are supplementary to the coefficient and sign certificate, give approximately \(5.4354262663\times10^{-20}\) for the left member and \(4.6628001314\times10^{-10}\) for the printed middle member. The terminal table display is preserved without assigning additional meaning to its finite printed precision.

## Second entry: exact evaluation of the displayed decimal strings

Use the evaluation homomorphism

\[
e:\mathbb Q[X,Y]\longrightarrow\mathbb Q,
\qquad
X\mapsto\frac{79868500}{10^7},\quad
Y\mapsto\frac{4395207}{10^6}.
\]

It fixes rational coefficients and maps each monomial multiplicatively. These rational values are the exact values of the two displayed decimal strings used for this finite check. Direct rational arithmetic gives

\[
e(X^2-Y^2)
=\frac{44471928349651}{10^{12}}
=44.471928349651,
\]

and hence

\[
e(X^2-Y^2-59)
=-\frac{14528071650349}{10^{12}}
=-14.528071650349.
\]

An additional exact computation on the explicit closed rational box

\[
\begin{aligned}
X&\in[7.98684995,\ 7.98685005],\\
Y&\in[4.3952065,\ 4.3952075]
\end{aligned}
\]

gives the image interval

\[
X^2-Y^2\in
[44.4719231557587525,\ 44.4719335435427525].
\]

Both endpoints are obtained by exact rational evaluation at the appropriate positive endpoints of the box; the entire interval lies below \(59\). This check does not assign an unprinted value to any other table entry.

## Record scope

`scripts/c3_iii383_independent.py` reproduces the rational coefficient certificate, the literal-decimal evaluation and the exact box endpoints. Its finite decimal diagnostics use 100-digit working precision and supply no part of the exact sign proof.

All eight named crops were actually opened. Findings were sent to root before a source-slip row was added. This supplement preserves both printed formulas and supplies concrete finite evaluations; it states no general repaired theorem and expands no further table rows.
