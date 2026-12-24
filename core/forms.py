from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import ContactMessage


class StyledRegisterForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=120,
        required=True,
        label="Full Name",
        widget=forms.TextInput(
            attrs={
                "placeholder": "Your full name (used on certificates)",
                "autocomplete": "name",
                "class": "cs-input",
            }
        ),
    )
    email = forms.EmailField(
        required=True,
        label="Email Address",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "you@example.com",
                "autocomplete": "email",
                "class": "cs-input",
            }
        ),
    )

    class Meta:
        model = User
        fields = ("full_name", "username", "email")

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Choose a username", "autocomplete": "username", "class": "cs-input"}
        )
        self.fields["password1"].widget.attrs.update(
            {"placeholder": "Create a strong password", "autocomplete": "new-password", "class": "cs-input"}
        )
        self.fields["password2"].widget.attrs.update(
            {"placeholder": "Confirm your password", "autocomplete": "new-password", "class": "cs-input"}
        )

    def clean_email(self) -> str:
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit: bool = True) -> User:
        user = super().save(commit=False)
        full_name = self.cleaned_data["full_name"].strip()
        parts = full_name.split(None, 1)
        user.first_name = parts[0] if parts else ""
        user.last_name = parts[1] if len(parts) > 1 else ""
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class StyledLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Username", "autocomplete": "username", "class": "cs-input"}
        )
        self.fields["password"].widget.attrs.update(
            {"placeholder": "Password", "autocomplete": "current-password", "class": "cs-input"}
        )


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name", "class": "cs-input"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com", "class": "cs-input"}),
            "subject": forms.TextInput(attrs={"placeholder": "How can we help?", "class": "cs-input"}),
            "message": forms.Textarea(
                attrs={
                    "placeholder": "Share feedback, report a scam pattern, or ask a question...",
                    "rows": 5,
                    "class": "cs-textarea",
                }
            ),
        }

    def clean_message(self) -> str:
        msg = self.cleaned_data["message"].strip()
        if len(msg) < 10:
            raise forms.ValidationError("Please enter at least 10 characters.")
        return msg


class CertificateNameForm(forms.Form):
    recipient_name = forms.CharField(
        max_length=120,
        required=True,
        label="Full Name for Certificate",
        widget=forms.TextInput(
            attrs={
                "placeholder": "Enter the full name to appear on your PDF certificate",
                "class": "cs-input",
                "autocomplete": "name",
            }
        ),
    )

    def clean_recipient_name(self) -> str:
        name = " ".join(self.cleaned_data["recipient_name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Please enter your full name (at least 2 characters).")
        return name
