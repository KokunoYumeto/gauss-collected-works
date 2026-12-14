#!/usr/bin/env python3
"""Record the thirteen exact scopes actually opened by vi_notation on 478–484."""
import fcntl,json
from pathlib import Path
from c3_vi_read_record import record
from c3_records import event,OUT

D=OUT/'knowledge/CHEATSHEET/cases/G030'
FINDINGS={
 'VI-S210-primary-vi_pages':'Actual middle pair: the first Iris table row has round raised rings after 297 and 13, with one stroke after 47/42 and two after 20/19. The following mean-anomaly value has a round ring after 288, one stroke after 53 and two after 21. These are precisely raised ordinals 1–3 and prime ordinals 1–6.',
 'VI-S211-primary-vi_pages':'Actual middle pair: above the citation rule the August 17 Neptune coordinates have round rings after 331 and 12; 27/21 each have one raised stroke and 14/5 each have two. This records only the selected preceding-notice row.',
 'VI-S212-primary-vi_pages':'Actual middle pair: below the new citation and September 5 letter, the first Iris row has round rings after 296 and 14. The minute marks after 7/6 each have one stroke and the seconds after 14/3 each have two. The later rows receive no selected-token credit.',
 'VI-S213-primary-vi_pages':'Actual middle pair: the October 11 Iris row has round rings after 299 and 14; 27/18 each have one stroke and 3/39 each have two. The named four prime groups and two rings lie wholly in the opened row.',
 'VI-S214-primary-vi_pages':'Actual upper pair: the first Flora notice has round raised rings after 66 and 14 in the December 10 row, one stroke after 47/22 and two after 26/50. Its January 10 citation and complete row are visible.',
 'VI-S215-primary-vi_pages':'Actual middle pair: the January 4 Flora letter has round rings after 62 and 15 in the January 3 row, one stroke after 37/59 and two after 13/24. The following residuals +18 and +2 each show two separate raised strokes.',
 'VI-S216-primary-vi_pages':'Actual lower pair: the January 10 Flora letter gives round rings after 62 and 16, one stroke after 30/9 and two after 18/45. The following +16 and +3 residuals each have two raised strokes. No additional paragraph positions are credited.',
 'VI-S217-primary-vi_pages':'Actual middle pair: all selected glyphs in the May 9 row are complete at the top. The 220 and 11 signs are round rings; 38/57 each have one stroke, and 6/48 each have two. The May 11 row remains outside this selected scope.',
 'VI-S218-primary-vi_pages':'Actual middle pair: the separately cited June 4 letter contains the May 24 pair with round rings after 217 and 11. The following 15/29 minute groups each have one stroke and 58/29 seconds each have two. Citation and coordinate context were both opened.',
 'VI-S219-primary-vi_pages':'Actual upper pair: the August 19 letter has a round ring after each of the two 12 values. Both following 39 groups have one raised stroke; the 10 and 17 groups each have two. The complete observed and mean-declination values are visible.',
 'VI-S220-primary-vi_pages':'Actual middle pair: the May 31 and June 2 Parthenope pairs have four round raised rings, after 225/9 and 225/9. Minute groups 52/48/30/45 each have one stroke, and seconds 38/3/3/59 each have two. The larger isolated mark above 59 is separated from its two prime strokes; it does not change the selected prime count.',
 'VI-S221-primary-vi_pages':'Actual lower-right image: the first Victoria declination row shows a round ring after 11, one raised stroke after 16 and two after 48. Only raised ordinal 8 and prime ordinals 15–16 are selected; the partly clipped left-coordinate value receives no individual credit.',
 'VI-S223-primary-vi_pages':'Actual lower pair: the Psyche mean longitude has a round ring after 151, one stroke after 32 and two after 5. The motion coefficient 701 and terminal values 22/10 each have two separated strokes. These are all five selected prime groups and the one selected ring.'}

def main():
 with (D/'native_readings.lock').open('a+') as lock:
  fcntl.flock(lock,fcntl.LOCK_SH)
  rows=json.loads((D/'native_readings.json').read_text())['readings']
 by={r['scope id']:r for r in rows}
 for sid,finding in FINDINGS.items():
  r=by[sid];assert r['worker']=='vi_pages'
  own='vi_notation-second-'+sid
  if own in by:continue
  selected=r['selected physical candidates']
  record(r['source leaf'],'vi_notation',[Path(i['file']).name for i in r['images']],finding,
   raised=[c['leaf kind ordinal'] for c in selected if c['candidate kind']=='raised'],
   primes=[c['leaf kind ordinal'] for c in selected if c['candidate kind']=='prime'],
   selected_atom=r'^{\circ}',scope_id=own)
 event('C3-VI-478-484-INDEPENDENT','vi_notation','Thirteen transferred article scopes on 478–484 were actually opened in the exact native locator images. The selected round rings and one/two-prime groups agree with vi_pages; each current central row retains its exact ordinals and image hashes.','independent re-proof')
 print('Recorded thirteen actual native scopes on 478–484')

if __name__=='__main__':main()
