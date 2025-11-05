from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import Chama, Contribution, Loan, LoanRepayment


class ChamaForm(forms.ModelForm):
    """
    Form for creating and editing Chamas
    """
    class Meta:
        model = Chama
        fields = [
            'name', 'description', 'contribution_amount', 'meeting_frequency',
            'max_members', 'meeting_day', 'meeting_time', 'meeting_location'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Chama name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the purpose of this Chama'
            }),
            'contribution_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Monthly contribution amount in KSh'
            }),
            'meeting_frequency': forms.Select(attrs={
                'class': 'form-control'
            }),
            'max_members': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '5',
                'max': '50',
                'placeholder': 'Maximum number of members'
            }),
            'meeting_day': forms.Select(attrs={
                'class': 'form-control'
            }),
            'meeting_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'meeting_location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Meeting location'
            })
        }
    
    def clean_contribution_amount(self):
        amount = self.cleaned_data.get('contribution_amount')
        if amount and amount <= 0:
            raise ValidationError(_("Contribution amount must be greater than 0."))
        return amount
    
    def clean_max_members(self):
        max_members = self.cleaned_data.get('max_members')
        if max_members and max_members < 5:
            raise ValidationError(_("Chama must have at least 5 members."))
        if max_members and max_members > 50:
            raise ValidationError(_("Chama cannot have more than 50 members."))
        return max_members


class ContributionForm(forms.ModelForm):
    """
    Form for recording contributions
    """
    class Meta:
        model = Contribution
        fields = [
            'amount', 'contribution_date', 'due_date', 'payment_method',
            'payment_reference', 'notes'
        ]
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Contribution amount in KSh'
            }),
            'contribution_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-control'
            }),
            'payment_reference': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Payment reference number'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            })
        }


class LoanApplicationForm(forms.ModelForm):
    """
    Form for loan applications
    """
    class Meta:
        model = Loan
        fields = [
            'amount', 'interest_rate', 'duration_months', 'purpose', 'notes'
        ]
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Loan amount in KSh'
            }),
            'interest_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'max': '100',
                'placeholder': 'Interest rate percentage'
            }),
            'duration_months': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '60',
                'placeholder': 'Duration in months'
            }),
            'purpose': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Purpose of the loan'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            })
        }
    
    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount and amount <= 0:
            raise ValidationError(_("Loan amount must be greater than 0."))
        return amount
    
    def clean_interest_rate(self):
        rate = self.cleaned_data.get('interest_rate')
        if rate and (rate < 0 or rate > 100):
            raise ValidationError(_("Interest rate must be between 0 and 100."))
        return rate
    
    def clean_duration_months(self):
        duration = self.cleaned_data.get('duration_months')
        if duration and (duration < 1 or duration > 60):
            raise ValidationError(_("Duration must be between 1 and 60 months."))
        return duration


class LoanRepaymentForm(forms.ModelForm):
    """
    Form for loan repayments
    """
    class Meta:
        model = LoanRepayment
        fields = [
            'amount', 'repayment_date', 'due_date', 'payment_method',
            'payment_reference', 'notes'
        ]
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Repayment amount in KSh'
            }),
            'repayment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-control'
            }),
            'payment_reference': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Payment reference number'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            })
        }


class ChamaInviteForm(forms.Form):
    """
    Form for inviting members to a Chama
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter member email address'
        })
    )
    
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Optional invitation message'
        }),
        required=False
    )


class ChamaJoinForm(forms.Form):
    """
    Form for members to join available Chamas
    """
    chama = forms.ModelChoiceField(
        queryset=Chama.objects.filter(status='active'),
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        empty_label="Select a Chama to join"
    )
    
    motivation = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Why do you want to join this Chama? What are your goals?'
        }),
        help_text="Tell us why you want to join this Chama and what you hope to achieve."
    )
    
    contribution_commitment = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        }),
        label="I commit to making regular contributions as required by this Chama",
        required=True
    )
    
    meeting_commitment = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        }),
        label="I commit to attending regular meetings",
        required=True
    )


class ChamaSearchForm(forms.Form):
    """
    Form for searching available Chamas
    """
    SEARCH_CHOICES = [
        ('name', 'Chama Name'),
        ('location', 'Meeting Location'),
        ('frequency', 'Meeting Frequency'),
    ]
    
    search_query = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search Chamas...'
        }),
        required=False
    )
    
    search_type = forms.ChoiceField(
        choices=SEARCH_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        required=False
    )
    
    meeting_frequency = forms.ChoiceField(
        choices=Chama.MEETING_FREQUENCY_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        required=False
    )
    
    max_contribution = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Maximum contribution amount'
        }),
        required=False,
        help_text="Maximum monthly contribution you can afford"
    )


class MemberApprovalForm(forms.Form):
    """
    Form for treasurers to approve/reject member applications
    """
    ACTION_CHOICES = [
        ('approve', 'Approve'),
        ('reject', 'Reject'),
    ]
    
    action = forms.ChoiceField(
        choices=ACTION_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        })
    )
    
    notes = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Optional notes about your decision'
        }),
        required=False
    )


class ChamaSettingsForm(forms.ModelForm):
    """
    Form for treasurers to update Chama settings
    """
    class Meta:
        model = Chama
        fields = [
            'name', 'description', 'contribution_amount', 'meeting_frequency',
            'max_members', 'meeting_day', 'meeting_time', 'meeting_location', 'status'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Chama name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the purpose of this Chama'
            }),
            'contribution_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'placeholder': 'Monthly contribution amount in KSh'
            }),
            'meeting_frequency': forms.Select(attrs={
                'class': 'form-control'
            }),
            'max_members': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '5',
                'max': '50',
                'placeholder': 'Maximum number of members'
            }),
            'meeting_day': forms.Select(attrs={
                'class': 'form-control'
            }),
            'meeting_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'meeting_location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Meeting location'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            })
        }