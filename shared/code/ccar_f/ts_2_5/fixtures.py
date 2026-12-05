"""A synthetic in-memory repository. Nothing here is read from disk; the files are plain strings.

The billing function `charge_customer` is re-exported by a package, renamed on import by a gateway module and wrapped
by two more functions, so a single search for its name does not reveal every caller. Several files are unrelated
noise, which is what makes a "read everything" strategy expensive.
"""
from __future__ import annotations

def _filler(prefix: str, n: int) -> str:
    """n small unrelated functions: the bulk that a real module has and a search never needs to open."""
    return "".join(f"\ndef {prefix}_{k}(value):\n    return value + {k}\n" for k in range(1, n + 1))


REPO: dict[str, str] = {
    "README.md": "# Shop\nA small shop backend and web client.\n",
    "docs/setup.md": "# Setup\nInstall the dependencies and run the tests.\n",
    "docs/billing.md": "# Billing\nCards are charged through charge_customer. Refunds use refund_order.\n",
    "config/settings.py": "RETRIES = 3\nTIMEOUT = 30\nCURRENCY = 'EUR'\n",
    "config/logging.py": "LEVEL = 'INFO'\nFORMAT = '%(message)s'\n",
    "utils/money.py": "def to_cents(amount):\n    return round(amount * 100)\n" + _filler("money", 12),
    "utils/dates.py": "def today_label(day):\n    return day.isoformat()\n" + _filler("dates", 12),
    "billing/__init__.py": "from .charge import charge_customer\nfrom .refunds import refund_order\n__all__ = ['charge_customer', 'refund_order']\n",
    "billing/errors.py": "class ChargeDeclined(Exception):\n    pass\n",
    "billing/charge.py": (
        "from .errors import ChargeDeclined\n"
        "\n"
        "def charge_customer(customer_id, cents):\n"
        "    if cents <= 0:\n"
        "        raise ValueError('amount must be positive')\n"
        "    if customer_id == 'blocked':\n"
        "        raise ChargeDeclined('card declined')\n"
        "    return {'customer': customer_id, 'cents': cents}\n"
    ),
    "billing/refunds.py": "def refund_order(order_id):\n    return {'order': order_id, 'refunded': True}\n" + _filler("refund", 12),
    "payments/__init__.py": "",
    "payments/gateway.py": (
        "from billing import charge_customer as take_payment\n"
        "\n"
        "def pay_invoice(invoice):\n"
        "    return take_payment(invoice['customer'], invoice['cents'])\n"
    ),
    "checkout/cart.py": "def total(items):\n    return sum(i['cents'] for i in items)\n" + _filler("cart", 12),
    "checkout/flow.py": (
        "from payments.gateway import pay_invoice\n"
        "from checkout.cart import total\n"
        "\n"
        "def finish_checkout(cart):\n"
        "    invoice = {'customer': cart['customer'], 'cents': total(cart['items'])}\n"
        "    return pay_invoice(invoice)\n"
    ),
    "api/routes.py": (
        "from checkout.flow import finish_checkout\n"
        "\n"
        "def post_checkout(request):\n"
        "    return finish_checkout(request['cart'])\n"
    ),
    "api/health.py": "def get_health():\n    return {'status': 'ok'}\n" + _filler("health", 12),
    "jobs/nightly.py": (
        "import billing\n"
        "\n"
        "def retry_failed(failures):\n"
        "    for f in failures:\n"
        "        billing.charge_customer(f['customer'], f['cents'])\n"
    ),
    "jobs/reports.py": "def weekly_report(rows):\n    return len(rows)\n" + _filler("report", 12),
    "legacy/old_charge.py": "# charge_customer was split out of this module; keep it until the migration ends\nOLD = True\n",
    "tests/test_charge.py": (
        "from billing import charge_customer\n"
        "\n"
        "def test_charge_declined():\n"
        "    charge_customer('blocked', 500)\n"
    ),
    "tests/test_refunds.py": "from billing import refund_order\n\ndef test_refund():\n    refund_order('o-1')\n",
    "web/Cart.tsx": "export function Cart() { return null; }\n",
    "web/Cart.test.tsx": "test('cart renders', () => {});\n",
    "web/Header.tsx": "export function Header() { return null; }\n",
    "web/Header.test.tsx": "test('header renders', () => {});\n",
    "web/Checkout.test.tsx": "test('checkout renders', () => {});\n",
}

# A 400-line style file is too large to print; this one has the same shape: a value that repeats.
SETTINGS_WITH_REPEATS = (
    "[primary]\n"
    "timeout = 30\n"
    "retries = 3\n"
    "\n"
    "[replica]\n"
    "timeout = 30\n"
    "retries = 3\n"
    "\n"
    "[cache]\n"
    "timeout = 30\n"
    "retries = 3\n"
)

# Documented facts the explorer expects, kept next to the data so tests can check them.
EXPECTED_CALLERS = [
    "api/routes.py::post_checkout",
    "checkout/flow.py::finish_checkout",
    "jobs/nightly.py::retry_failed",
    "payments/gateway.py::pay_invoice",
    "tests/test_charge.py::test_charge_declined",
]
