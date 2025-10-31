from django import forms
from .models import Order
from product.models import Product

class OrderForm(forms.ModelForm):
    product = forms.ModelChoiceField(
        queryset=Product.objects.all(),
        empty_label="Select a product",
        help_text="Choose the product you wish to order."
    )
    product_quantity = forms.IntegerField(
        min_value=1,
        help_text="Enter the quantity of the product you want to order."
    )
    user_name = forms.CharField(
        max_length=255,
        help_text="Enter your full name."
    )
    email = forms.EmailField(
        help_text="Enter your email address for order confirmation."
    )
    address = forms.CharField(
        widget=forms.Textarea,
        help_text="Provide your full shipping address."
    )

    class Meta:
        model = Order
        fields = ['user_name', 'email', 'address', 'product', 'product_quantity']

    def clean_product_quantity(self):
        product_quantity = self.cleaned_data['product_quantity']
        product = self.cleaned_data['product']

        if product_quantity > product.quantity:
            raise forms.ValidationError(
                f"Only {product.quantity} of {product.name} are available. Please reduce your quantity."
            )
        return product_quantity
