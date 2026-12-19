import unittest
from checker import check

POLICY = """Customers may return items within 30 days of delivery for a full refund.
Items must be unused and in original packaging.
Refunds are issued to the original payment method within 5 business days.
Shipping fees are not refundable. Gift cards cannot be returned."""

def verdict(answer):
    return check(POLICY, answer)[0]["verdict"]

class Tests(unittest.TestCase):
    def test_supported(self):
        self.assertEqual(verdict("You can return items within 30 days of delivery for a full refund."), "supported")

    def test_unsupported(self):
        self.assertEqual(verdict("We offer free return shipping on all orders."), "unsupported")

    def test_in_between(self):
        self.assertEqual(verdict("Items can be returned within 30 days if unused, and a prepaid label is included."), "partial")

    def test_contradicted(self):
        self.assertEqual(verdict("Refunds are issued within 10 business days."), "contradicted")

if __name__ == "__main__":
    unittest.main()