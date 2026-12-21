from decimal import Decimal
from unittest import TestCase

from pydantic import ValidationError

from app.schemas.transaction_schema import TransactionCreate


class TransactionAmountTests(TestCase):
    def test_exact_cent_amounts_fit_the_database_column(self):
        for amount in ("0.01", "1.2300", "99999999.99"):
            with self.subTest(amount=amount):
                entry = TransactionCreate(
                    amount=amount, transaction_type="income", category="Salary"
                )
                self.assertEqual(entry.amount, Decimal(amount))

    def test_rejects_amounts_that_would_round_or_overflow(self):
        for amount in ("0.001", "1.235", "100000000", "100000000.01"):
            with self.subTest(amount=amount):
                with self.assertRaises(ValidationError) as error:
                    TransactionCreate(
                        amount=amount, transaction_type="expense", category="Rent"
                    )
                self.assertEqual(error.exception.errors()[0]["loc"], ("amount",))
