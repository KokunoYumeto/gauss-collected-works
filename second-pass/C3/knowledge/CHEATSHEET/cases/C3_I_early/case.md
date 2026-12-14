# C3-I64-AB — printed exponent in the product construction

Volume I, scan 64, printed page 59, Article 73 opening continuation and Article 74 example. Added place A0001. Read by i_flags_early against the principal scan at native resolution.

## Printed reading

The opening continuation reads “eritque productum” \(AB\) “numerus ad exponentem” \(n\) “pertinens”. The same paragraph shortly afterward reads “adeoque productum” \(AB\) “ad” \(mn\) “pertinebit”. Both the first \(n\) and the later \(mn\) are clearly printed. The original source file preserves them at `repo/original-language/volume-I/sections/source/physical063_066.tex`, line 10. English and German both preserve the first \(n\) and the later \(mn\) in `third_section_73_93.tex`, line 10.

Native source crops: `s0064_b0.png` and `s0064_b1.png` together contain the complete opening lines and the later \(mn\). The overlap retains enough repeated ink to join the two crops without reconstructing a glyph.

## Concrete check from the example printed on the same scan

Article 74 prints \(p=73\), the periods of \(2\) and \(3\), their exponents \(9\) and \(12\), their least common multiple \(36\), and the factors \(9\) and \(4\). It then retains \(2\), takes the third power of \(3\), and gives the product \(54\) with exponent \(36\). These lines were read in `s0064_b2.png` through `s0064_b5.png`.

The letter assignments for this printed example are \(a=2,b=3,t=9,u=12,m=9,n=4\). Thus \(A=2^{9/9}=2\), \(B=3^{12/4}=27\), and \(AB=54\). Direct modular multiplication gives:

| Base | Successive nonzero powers modulo \(73\) up to the first \(1\) | First exponent giving \(1\) |
| --- | --- | --- |
| \(2\) | \(2,4,8,16,32,64,55,37,1\) | \(9\) |
| \(3\) | \(3,9,27,8,24,72,70,64,46,65,49,1\) | \(12\) |
| \(27\) | \(27,72,46,1\) | \(4\) |
| \(54\) | \(54,69,3,16,61,9,48,37,27,71,38,8,67,41,24,55,50,72,19,4,70,57,12,64,25,36,46,2,35,65,6,32,49,18,23,1\) | \(36\) |

In particular, \(54^4\equiv16\pmod{73}\) and \(54^{36}\equiv1\pmod{73}\). The exhaustive list through exponent \(36\) contains no earlier \(1\). The source's first exponent \(n=4\) therefore fails for its own concrete example; the later exponent \(mn=36\) agrees with that example and with the subsequent printed statement. The calculation is reproducible with `scripts/c3_i64_ab_example.py`.

## Editorial disposition

Keep the first \(n\) and later \(mn\) in the original, English, and German. Record the inconsistency as a source slip. No repaired general theorem is proposed. The comparison flags P0845 and P0901 concern the earlier ordinal suffix on \(\frac{u}{n}\) and have their own precise exception records.

## Related ordinal comparison evidence

The other scan-numbered crops in this folder support the individual early translation exceptions in `PLACES_DONE.tsv` and `REPORT_EXCEPTIONS.md`. Their findings are stated separately for each place. Latin raised endings such as “ta”, “tam”, “ti”, “tus”, and “to” are matched to the specific translated power, degree, or position phrase with the same mathematical expression. These crops supply local evidence only; they do not certify any complete page.

## Glyph counterparts on scans 152 and 156

The substitution and equations on scan 152 contain four looped beta signs, read at native resolution in `s0152_b4.png` and `s0152_b5.png`. Scan 156 contains two further looped betas in its substitution and squared identity, visible in `s0156_b0.png` and `s0156_b1.png`. The original already uses its `\varbeta` glyph macro at these six locations. Each translation now uses that macro at all six counterparts.

At the last line of scan 152, the principal black-and-white mark after \(\alpha=1\) is blunt. The grey witness, leaf 157, shows its faint descending comma tail (`grey_s0152_alpha_delta.png`). This targeted reading confirms the comma already present in the current original \(\alpha=1,\delta=1\); each translation now carries that comma. The original source was retained. The mathematical slips previously recorded at scans 152 and 156 were also retained.

Independent second reading by root: native scan64 crops b0–b5 show the first lone \(n\) and later \(mn\), plus the printed example. Root directly computed every power of \(54\) modulo \(73\) through exponent \(36\): the first return to \(1\) is at \(36\), while the fourth residue is \(16\). Check event C3-I64-AB-ROOT-COMPUTE records all residues.

## Native crop identity receipt

`native_crop_receipt.tsv` records the filename, SHA-256, dimensions, scan page, place IDs, and case-section mapping for the retained crops used by the earlier targeted reading. `native_crop_receipt.md` maps each crop group to its existing place evidence. These receipts preserve the earlier evidence identity for checkpoints and add no new reading claim.
