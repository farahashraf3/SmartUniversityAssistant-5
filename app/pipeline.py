"""Shared end-to-end contract."""
from .extraction import extract
def process(text,source_type='Pasted text',publication_reference_date=None,source_reference=None):
    result=extract(text,publication_reference_date)
    result.update(source_type=source_type,publication_reference_date=publication_reference_date,source_reference=source_reference,conflict_warnings=[])
    return result
