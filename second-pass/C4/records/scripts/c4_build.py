#!/usr/bin/env python3
"""Continue the inherited active-volume builder with C4 event identity."""
import c3_records
import c3_build

c3_records.WHO = 'GPT-6 Astra, ChatGPT Pro mode, GAUSS_STANDARD_CHECK_C4, worker '
_event = c3_build.event


def current_event(statement, worker, outcome, kind='targeted proof check'):
    return _event(statement.replace('C3-BUILD-', 'C4-BUILD-'), worker, outcome, kind)


c3_build.event = current_event

if __name__ == '__main__':
    c3_build.main()
