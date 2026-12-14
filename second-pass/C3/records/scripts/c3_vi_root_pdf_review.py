"""Record only explicit, already viewed Volume VI original PDF/native pairs."""
from c3_record_pdf_review import record


def pdf(leaf, pdf_names, native_names, finding, extra_manifests=()):
    return record('VI', 'original', 'root', leaf, pdf_names, native_names,
                  finding, extra_manifests=extra_manifests)
