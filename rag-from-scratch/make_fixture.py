from pathlib import Path
docs = {
'returns.md': """# Returns

Unused items can be returned within 30 days after delivery. The original order number is required. Customers start the process in the Returns section of their account.

After the warehouse accepts a return, card refunds take 5 to 7 business days. The refund goes to the original payment method. The 5 to 7 day period begins after acceptance, not after posting the package.

Personalized products cannot be returned for a change of mind. If a personalized item arrives damaged, report it to support within 48 hours and attach a photo.
""",
'shipping.md': """# Shipping

Standard shipping normally takes 3 to 5 business days after dispatch. This is a delivery estimate, not the return window.

If tracking shows delivered but no package arrived, check with neighbors and at the delivery location. Contact support if it is still missing after 24 hours.
""",
'account.md': """# Account access

If you forgot your password, select Reset password on the sign-in page. The recovery link expires after 20 minutes. Support never asks you to share that link.

To cancel an order that has not shipped, select Cancel order on the order details page. Orders that have already shipped must follow the returns process.
""",
'warranty.md': """# Warranty

The hardware warranty lasts 12 months from purchase and covers manufacturing defects. Accidental damage is not covered.

Error code WR-417 means a warranty photo was not attached. Upload a clear picture of the serial-number label and try again.
""",
'billing.md': """# Billing

Download a tax invoice from the order details page. The billing address on an issued invoice cannot be edited in this demo store.

Promo codes are applied at checkout. Only one promo code can be used per order. The code must be entered before payment.
""",
}
base=Path(__file__).parent/'docs'
base.mkdir(exist_ok=True)
for name, data in docs.items():
    p=base/name
    if not p.exists(): p.write_text(data, encoding='utf-8')
