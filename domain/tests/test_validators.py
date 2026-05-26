"""Validator unit tests - happy and sad paths."""
from domain.validation import (
    is_valid_cdt,
    is_valid_cpt_hcpcs,
    is_valid_drg,
    is_valid_icd10_cm,
    is_valid_icd10_pcs,
    is_valid_ndc,
    is_valid_npi,
    is_valid_revenue_code,
    normalize_ndc,
)


def test_icd10_cm_happy_and_sad():
    assert is_valid_icd10_cm("E11.9")
    assert is_valid_icd10_cm("I10")
    assert is_valid_icd10_cm("S52.501A")
    assert not is_valid_icd10_cm("ZZ.9")
    assert not is_valid_icd10_cm("123")


def test_icd10_pcs_happy_and_sad():
    assert is_valid_icd10_pcs("0SRC0J9")
    assert not is_valid_icd10_pcs("0SRC0J")        # too short
    assert not is_valid_icd10_pcs("0SRC0JI")       # contains 'I'


def test_cpt_happy_and_sad():
    assert is_valid_cpt_hcpcs("99213")
    assert is_valid_cpt_hcpcs("1036F")
    assert is_valid_cpt_hcpcs("0001T")
    assert is_valid_cpt_hcpcs("J7050")
    assert not is_valid_cpt_hcpcs("ABCDE")
    assert not is_valid_cpt_hcpcs("00050")  # below 00100


def test_cdt_happy_and_sad():
    assert is_valid_cdt("D0120")
    assert not is_valid_cdt("X0120")
    assert not is_valid_cdt("D12")


def test_ndc_happy_and_sad():
    assert is_valid_ndc("00071-0156-23")
    assert is_valid_ndc("00074337690")
    assert normalize_ndc("00071-156-23") == "00071015623"
    assert not is_valid_ndc("INVALID")


def test_drg_happy_and_sad():
    assert is_valid_drg("470")
    assert is_valid_drg(1)
    assert not is_valid_drg("0000")
    assert not is_valid_drg("ABC")


def test_revenue_code_happy_and_sad():
    assert is_valid_revenue_code("0450")
    assert not is_valid_revenue_code("450")
    assert not is_valid_revenue_code("ABCD")


def test_npi_happy_and_sad():
    assert is_valid_npi("1234567893")    # Luhn-valid (80840 prefix)
    assert is_valid_npi("9876543213")
    assert not is_valid_npi("1234567890") # bad checksum
    assert not is_valid_npi("12345")
