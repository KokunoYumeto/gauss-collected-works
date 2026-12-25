import os
# strongsheet.py V ... : picture sheets of look/strong_V.json
import sys,json
W=os.environ.get('GAUSS_WORK', './'); sys.path.insert(0,W+'tool'); import digits_look as K
if __name__=='__main__':
    for v in sys.argv[1:]: K.sheets('s_'+v,json.load(open(W+'look/strong_%s.json'%v,encoding='utf-8')),v)
