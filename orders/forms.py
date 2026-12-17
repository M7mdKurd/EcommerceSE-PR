from django import forms

from orders.checkout_service import CheckoutService


class CheckoutForm(forms.Form):

    full_name = forms.CharField(max_length=100)

    city = forms.CharField(max_length=100)

    delivery_address = forms.CharField(
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    phone_number = forms.CharField(max_length=30)

    payment_code = forms.CharField(
        max_length=50,
        label="Demo payment code",
        widget=forms.TextInput(
            attrs={"autocomplete": "off"}
        ),
    )

    def clean_payment_code(self):

        code = self.cleaned_data["payment_code"]

        if code != CheckoutService.DEMO_PAYMENT_CODE:
            raise forms.ValidationError(
                "Simulated payment declined. Use DEMO-APPROVED."
            )

        return code

    def get_shipping_address(self):

        data = self.cleaned_data

        return (
            f"{data['full_name']}, "
            f"{data['city']}, "
            f"{data['delivery_address']}, "
            f"Phone: {data['phone_number']}"
        )