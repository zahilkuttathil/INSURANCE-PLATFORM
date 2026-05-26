"""Pydantic schema parse tests using JSON fixtures."""
import pytest
from pydantic import ValidationError

from domain.models.dental import DentalClaim
from domain.models.life import LifeClaim
from domain.models.medical_institutional import MedicalInstitutionalClaim
from domain.models.medical_professional import MedicalProfessionalClaim
from domain.models.mortgage_application import MortgageApplication
from domain.models.pharmacy import PharmacyClaim
from domain.models.reimbursement import ReimbursementClaim
from domain.models.underwriting_life_health import APSAnalysis
from domain.models.vision_benefit import VisionBenefitClaim
from domain.models.vision_medical import VisionMedicalClaim


def test_medical_professional_valid(load_fixture):
    claim = MedicalProfessionalClaim.model_validate(load_fixture("medical_professional_valid_1.json"))
    assert claim.claim_id == "MP-0001"
    assert len(claim.service_lines) == 2


def test_medical_professional_invalid_pos(load_fixture):
    with pytest.raises(ValidationError):
        MedicalProfessionalClaim.model_validate(load_fixture("medical_professional_invalid.json"))


def test_medical_institutional_valid(load_fixture):
    claim = MedicalInstitutionalClaim.model_validate(load_fixture("medical_institutional_valid_1.json"))
    assert claim.drg_code == "470"


def test_medical_institutional_invalid(load_fixture):
    with pytest.raises(ValidationError):
        MedicalInstitutionalClaim.model_validate(load_fixture("medical_institutional_invalid.json"))


def test_dental_valid(load_fixture):
    claim = DentalClaim.model_validate(load_fixture("dental_valid_1.json"))
    assert claim.service_lines[1].tooth_number == "14"


def test_dental_invalid_tooth(load_fixture):
    with pytest.raises(ValidationError):
        DentalClaim.model_validate(load_fixture("dental_invalid.json"))


def test_pharmacy_valid(load_fixture):
    claim = PharmacyClaim.model_validate(load_fixture("pharmacy_valid_1.json"))
    assert claim.service_line.days_supply == 30


def test_pharmacy_invalid_ndc(load_fixture):
    with pytest.raises(ValidationError):
        PharmacyClaim.model_validate(load_fixture("pharmacy_invalid.json"))


def test_vision_medical_valid(load_fixture):
    claim = VisionMedicalClaim.model_validate(load_fixture("vision_medical_valid_1.json"))
    assert claim.diagnosis_codes == ["E11.319"]


def test_vision_medical_invalid(load_fixture):
    with pytest.raises(ValidationError):
        VisionMedicalClaim.model_validate(load_fixture("vision_medical_invalid.json"))


def test_vision_benefit_valid(load_fixture):
    claim = VisionBenefitClaim.model_validate(load_fixture("vision_benefit_valid_1.json"))
    assert claim.service_lines[0].item_type.value == "frames"


def test_vision_benefit_invalid_item_type(load_fixture):
    with pytest.raises(ValidationError):
        VisionBenefitClaim.model_validate(load_fixture("vision_benefit_invalid.json"))


def test_reimbursement_valid(load_fixture):
    claim = ReimbursementClaim.model_validate(load_fixture("reimbursement_valid_2.json"))
    assert claim.receipts[0].receipt_currency.value == "EUR"


def test_reimbursement_invalid_fx(load_fixture):
    with pytest.raises(ValidationError):
        ReimbursementClaim.model_validate(load_fixture("reimbursement_invalid.json"))


def test_life_valid(load_fixture):
    claim = LifeClaim.model_validate(load_fixture("life_valid_1.json"))
    assert claim.death_benefit.amount == claim.total_billed.amount


def test_life_invalid_manner(load_fixture):
    with pytest.raises(ValidationError):
        LifeClaim.model_validate(load_fixture("life_invalid.json"))


def test_mortgage_valid(load_fixture):
    app = MortgageApplication.model_validate(load_fixture("mortgage_valid_1.json"))
    assert app.amortization_years == 25


def test_mortgage_invalid_doctype(load_fixture):
    with pytest.raises(ValidationError):
        MortgageApplication.model_validate(load_fixture("mortgage_invalid.json"))


def test_underwriting_valid(load_fixture):
    aps = APSAnalysis.model_validate(load_fixture("underwriting_valid_1.json"))
    assert aps.impairments[0].code_icd10 == "E11.9"


def test_underwriting_invalid_severity(load_fixture):
    with pytest.raises(ValidationError):
        APSAnalysis.model_validate(load_fixture("underwriting_invalid.json"))
