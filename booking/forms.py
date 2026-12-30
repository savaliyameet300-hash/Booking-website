from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class SignInForm(AuthenticationForm):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.fields['username'].widget.attrs.update({
			'class': 'auth-input',
			'autocomplete': 'username',
			'placeholder': 'Your username',
		})
		self.fields['password'].widget.attrs.update({
			'class': 'auth-input',
			'autocomplete': 'current-password',
			'placeholder': 'Your password',
		})


class SignUpForm(UserCreationForm):
	email = forms.EmailField(
		required=True,
		widget=forms.EmailInput(attrs={
			'class': 'auth-input',
			'autocomplete': 'email',
			'placeholder': 'you@example.com',
		}),
	)

	class Meta(UserCreationForm.Meta):
		model = User
		fields = ('username', 'email')

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.fields['username'].widget.attrs.update({
			'class': 'auth-input',
			'autocomplete': 'username',
			'placeholder': 'Choose a username',
		})
		for field_name in ('password1', 'password2'):
			self.fields[field_name].widget.attrs.update({
				'class': 'auth-input',
				'autocomplete': 'new-password',
				'placeholder': 'At least 8 characters',
			})

	def clean_email(self):
		email = self.cleaned_data['email'].strip()
		if User.objects.filter(email__iexact=email).exists():
			raise forms.ValidationError('An account with this email already exists.')
		return email