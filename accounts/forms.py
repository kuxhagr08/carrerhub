from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, CandidateProfile, RecruiterProfile


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=User.ROLE_CHOICES, widget=forms.RadioSelect)
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'phone', 'role', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'role':
                field.widget.attrs['class'] = 'form-input'
                field.widget.attrs['placeholder'] = field.label


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Username'})
        self.fields['password'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Password'})


class CandidateProfileForm(forms.ModelForm):
    class Meta:
        model = CandidateProfile
        exclude = ['user', 'created_at']
        widgets = {
            'skills': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python, Django, JavaScript'}),
            'education': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Your educational background...'}),
            'experience': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'Your work experience...'}),
            'portfolio_url': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://yourportfolio.com'}),
            'location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'City, State'}),
            'linkedin': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'LinkedIn profile URL'}),
            'github': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'GitHub profile URL'}),
        }


class RecruiterProfileForm(forms.ModelForm):
    class Meta:
        model = RecruiterProfile
        exclude = ['user', 'created_at']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Company Name'}),
            'company_website': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://company.com'}),
            'company_description': forms.Textarea(attrs={'class': 'form-input', 'rows': 4, 'placeholder': 'About your company...'}),
            'industry': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Technology, Finance'}),
            'company_size': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. 50-200'}),
            'location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'City, State'}),
        }


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'bio', 'profile_pic']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'class': 'form-input'}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
