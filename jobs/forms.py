import json
from django import forms
from .models import Job, Application


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        exclude = ['posted_by', 'created_at', 'updated_at', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Job Title'}),
            'company_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Company Name'}),
            'location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'City, State or Remote'}),
            'job_type': forms.Select(attrs={'class': 'form-input'}),
            'experience': forms.Select(attrs={'class': 'form-input'}),
            'salary_min': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Min salary (monthly INR)'}),
            'salary_max': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Max salary (monthly INR)'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 6, 'placeholder': 'Detailed job description...'}),
            'requirements': forms.Textarea(attrs={'class': 'form-input', 'rows': 5, 'placeholder': 'Job requirements and qualifications...'}),
            'skills_required': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python, React, MySQL'}),
            'benefits': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Benefits offered...'}),
            'deadline': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'vacancies': forms.NumberInput(attrs={'class': 'form-input', 'min': '1'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
        }
    
    custom_questions_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input', 
            'rows': 3, 
            'placeholder': 'Enter screening questions separated by newlines (e.g. Do you have a driving license?)'
        }),
        help_text="Optional: Ask candidates specific questions during application."
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.custom_questions:
            self.fields['custom_questions_text'].initial = "\n".join(self.instance.custom_questions)

    def save(self, commit=True):
        instance = super().save(commit=False)
        q_text = self.cleaned_data.get('custom_questions_text', '')
        if q_text:
            questions = [q.strip() for q in q_text.split('\n') if q.strip()]
            instance.custom_questions = questions
        else:
            instance.custom_questions = []
        if commit:
            instance.save()
        return instance


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['cover_letter', 'resume']
        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 6,
                'placeholder': 'Tell the employer why you are the perfect fit for this role...'
            }),
        }


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['status', 'recruiter_notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-input'}),
            'recruiter_notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Internal notes...'}),
        }


from .models import Interview

class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ['scheduled_time', 'location_or_link', 'notes']
        widgets = {
            'scheduled_time': forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
            'location_or_link': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Zoom link or Office Address'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Instructions for the candidate...'}),
        }
