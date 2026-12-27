"""OCP dan LSP: metode baru cukup ditambah sebagai kelas baru, tanpa mengubah BookingService."""
import uuid
from abc import ABC, abstractmethod


class IPaymentMethod(ABC):
    name: str
    prefix: str

    @abstractmethod
    def pay(self, amount: int) -> str:
        """Bayar (simulasi) dan kembalikan nomor referensi. amount harus > 0."""


class _Simulated(IPaymentMethod):
    def pay(self, amount: int) -> str:
        if amount <= 0:
            raise ValueError("Nominal harus lebih dari nol")
        return f"{self.prefix}-{uuid.uuid4().hex[:12]}"


class QrisPayment(_Simulated):
    name, prefix = "QRIS", "QR"


class MBankingPayment(_Simulated):
    name, prefix = "m-Banking", "MB"


class EWalletPayment(_Simulated):
    name, prefix = "E-wallet", "EW"


def default_payments() -> dict[str, IPaymentMethod]:
    return {p.name: p for p in (QrisPayment(), MBankingPayment(), EWalletPayment())}
