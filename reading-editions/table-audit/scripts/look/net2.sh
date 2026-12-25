cd ${GAUSS_WORK:-.}; export DIG=digits2 NET=digits2/net; python -X utf8 -B tool/digits_net.py train > digits2/net_train.log 2>&1; cat digits2/net_train.log
