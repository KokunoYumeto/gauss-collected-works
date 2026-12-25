# full.sh : rows, the page of each row, the comparison by lines, by columns and by strings of figures, for all volumes
cd ${GAUSS_WORK:-.}; export DIG=digits2 NET=digits2/net II63=1; A="I II III IV V VI VII VIII IX X1 X2 XI1 XI2 XII"
python -X utf8 -B - <<'PY'
import sys,json; sys.path.insert(0,'${GAUSS_WORK:-.}/tool'); import digits_img as A
for v in ('I','II','III','IV','V','VI','VII','VIII','IX','X1','X2','XI1','XI2','XII'): json.dump(A.rows(v),open('${GAUSS_WORK:-.}/digits2/%s_rows.json'%v,'w',encoding='utf-8'),ensure_ascii=False)
PY
python -X utf8 -B tool/digits_leaf.py $A
python -X utf8 -B tool/digits_list.py | tail -2
for v in $A; do python -X utf8 -B tool/digits_cells.py $v | head -1 & done; wait
python -X utf8 -B tool/digits_geo.py $A | cut -c1-150
python -X utf8 -B tool/digits_tokens.py $A
date -u +%H:%M:%S
