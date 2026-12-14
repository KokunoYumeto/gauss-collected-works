#!/usr/bin/env python3
"""Convenient recording of explicitly supplied, already opened IV image lists."""
from c3_record_pdf_review import record as write_receipt

def record(leaf,pdf_names,native_names,finding,extra_manifests=()):
    priors=['knowledge/CHEATSHEET/cases/G028/IV_LATE_RAISED_PRIMARY_iv_figures.json',
            'knowledge/CHEATSHEET/cases/G028/IV_LATE_RAISED_SECOND_iv_pages.json']
    if any('-review-native' in name for name in native_names):
        priors.append('knowledge/CHEATSHEET/cases/G028/original_review_native_contacts.json')
    return write_receipt('IV','original','iv_notation',leaf,pdf_names,
        ['knowledge/CHEATSHEET/cases/G028/'+name for name in native_names],finding,
        prior_native_receipts=priors,extra_manifests=extra_manifests)
