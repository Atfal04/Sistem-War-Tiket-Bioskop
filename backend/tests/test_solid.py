from ai_evaluator.evaluator import LocalRuleEvaluator
from business_logic.payments import IPaymentMethod, default_payments
from business_logic.reports import CsvExporter, SalesReportGenerator
from business_logic.service import ReviewService


class VoucherPayment(IPaymentMethod):
    name, prefix = "Voucher", "VC"

    def pay(self, amount):
        return "VC-1"


def test_ocp_metode_baru_tanpa_ubah_yang_lama():
    methods = {**default_payments(), "Voucher": VoucherPayment()}
    assert methods["Voucher"].pay(1000).startswith("VC") and len(methods) == 4


def test_isp_tiap_kelas_hanya_punya_method_yang_dibutuhkan():
    assert not hasattr(CsvExporter, "generate")
    assert not hasattr(SalesReportGenerator, "export")


class FakeRepo:
    def film(self, _):
        return type("F", (), {"synopsis": "Sahabat di pesisir"})()

    def save(self, review):
        return review


def test_dip_evaluator_disuntikkan_lewat_constructor():
    user = type("U", (), {"id": 1})()
    review = ReviewService(FakeRepo(), LocalRuleEvaluator()).create(user, 1, "Film bagus sekali")
    assert review.is_fallback
