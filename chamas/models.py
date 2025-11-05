from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

User = get_user_model()


class Chama(models.Model):
    """
    Model representing a Chama (savings group)
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
        ('completed', 'Completed'),
    ]
    
    MEETING_FREQUENCY_CHOICES = [
        ('weekly', 'Weekly'),
        ('biweekly', 'Bi-weekly'),
        ('monthly', 'Monthly'),
    ]
    
    name = models.CharField(max_length=200, help_text="Name of the Chama")
    description = models.TextField(help_text="Description of the Chama's purpose")
    
    # Chama Details
    treasurer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='treasured_chamas')
    members = models.ManyToManyField(User, through='ChamaMembership', related_name='joined_chamas')
    
    # Financial Details
    contribution_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Monthly contribution amount in KSh"
    )
    meeting_frequency = models.CharField(
        max_length=20,
        choices=MEETING_FREQUENCY_CHOICES,
        default='monthly'
    )
    max_members = models.PositiveIntegerField(
        default=30,
        validators=[MinValueValidator(5), MaxValueValidator(50)],
        help_text="Maximum number of members"
    )
    
    # Meeting Details
    meeting_day = models.CharField(
        max_length=20,
        choices=[
            ('monday', 'Monday'),
            ('tuesday', 'Tuesday'),
            ('wednesday', 'Wednesday'),
            ('thursday', 'Thursday'),
            ('friday', 'Friday'),
            ('saturday', 'Saturday'),
            ('sunday', 'Sunday'),
        ],
        help_text="Preferred meeting day"
    )
    meeting_time = models.TimeField(help_text="Preferred meeting time")
    meeting_location = models.CharField(max_length=200, help_text="Meeting location")
    
    # Status and Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Financial Tracking
    total_contributions = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        help_text="Total contributions collected"
    )
    total_loans_given = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        help_text="Total loans given out"
    )
    current_balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        help_text="Current Chama balance"
    )
    
    class Meta:
        verbose_name = 'Chama'
        verbose_name_plural = 'Chamas'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def member_count(self):
        return self.members.count()
    
    @property
    def is_full(self):
        return self.member_count >= self.max_members
    
    @property
    def can_join(self):
        return self.status == 'active' and not self.is_full
    
    def add_member(self, user):
        """Add a member to the Chama"""
        if self.can_join:
            ChamaMembership.objects.create(
                chama=self,
                member=user,
                joined_at=timezone.now()
            )
            return True
        return False
    
    def remove_member(self, user):
        """Remove a member from the Chama"""
        try:
            membership = ChamaMembership.objects.get(chama=self, member=user)
            membership.delete()
            return True
        except ChamaMembership.DoesNotExist:
            return False


class ChamaMembership(models.Model):
    """
    Model representing membership in a Chama
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('left', 'Left'),
    ]
    
    chama = models.ForeignKey(Chama, on_delete=models.CASCADE)
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Membership Details
    joined_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(blank=True, null=True)
    left_at = models.DateTimeField(blank=True, null=True)
    
    # Financial Tracking
    total_contributions = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Total contributions made by this member"
    )
    total_loans_received = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Total loans received by this member"
    )
    
    class Meta:
        verbose_name = 'Chama Membership'
        verbose_name_plural = 'Chama Memberships'
        unique_together = ['chama', 'member']
        ordering = ['-joined_at']
    
    def __str__(self):
        return f"{self.member.full_name} - {self.chama.name}"


class Contribution(models.Model):
    """
    Model representing member contributions to a Chama
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('late', 'Late'),
        ('missed', 'Missed'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('mpesa', 'M-Pesa'),
        ('bank_transfer', 'Bank Transfer'),
        ('mobile_money', 'Mobile Money'),
    ]
    
    chama = models.ForeignKey(Chama, on_delete=models.CASCADE, related_name='contributions')
    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contributions')
    
    # Contribution Details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Contribution amount in KSh"
    )
    contribution_date = models.DateField(help_text="Date of contribution")
    due_date = models.DateField(help_text="Due date for contribution")
    
    # Payment Details
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='cash'
    )
    payment_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Payment reference number"
    )
    
    # Status and Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    confirmed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='confirmed_contributions'
    )
    confirmed_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Contribution'
        verbose_name_plural = 'Contributions'
        ordering = ['-contribution_date']
    
    def __str__(self):
        return f"{self.member.full_name} - {self.amount} KSh - {self.chama.name}"
    
    @property
    def is_late(self):
        return self.contribution_date > self.due_date
    
    @property
    def is_on_time(self):
        return self.contribution_date <= self.due_date


class Loan(models.Model):
    """
    Model representing loans given by Chama to members
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('disbursed', 'Disbursed'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('defaulted', 'Defaulted'),
        ('cancelled', 'Cancelled'),
    ]
    
    chama = models.ForeignKey(Chama, on_delete=models.CASCADE, related_name='loans')
    borrower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='loans')
    
    # Loan Details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Loan amount in KSh"
    )
    interest_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Interest rate percentage"
    )
    duration_months = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(60)],
        help_text="Loan duration in months"
    )
    
    # Application Details
    purpose = models.TextField(help_text="Purpose of the loan")
    application_date = models.DateField(auto_now_add=True)
    approved_date = models.DateField(blank=True, null=True)
    disbursement_date = models.DateField(blank=True, null=True)
    due_date = models.DateField(blank=True, null=True)
    
    # Status and Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_loans'
    )
    guarantors = models.ManyToManyField(
        User,
        blank=True,
        related_name='guaranteed_loans',
        help_text="Members who guaranteed this loan"
    )
    
    # Financial Tracking
    total_amount_due = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Total amount to be repaid including interest"
    )
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Amount paid so far"
    )
    remaining_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Remaining amount to be paid"
    )
    
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Loan'
        verbose_name_plural = 'Loans'
        ordering = ['-application_date']
    
    def __str__(self):
        return f"{self.borrower.full_name} - {self.amount} KSh - {self.chama.name}"
    
    def calculate_total_amount(self):
        """Calculate total amount due including interest"""
        interest_amount = (self.amount * self.interest_rate / 100) * self.duration_months
        return self.amount + interest_amount
    
    def save(self, *args, **kwargs):
        if not self.total_amount_due:
            self.total_amount_due = self.calculate_total_amount()
        if not self.remaining_amount:
            self.remaining_amount = self.total_amount_due
        super().save(*args, **kwargs)


class LoanRepayment(models.Model):
    """
    Model representing loan repayments
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('late', 'Late'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('mpesa', 'M-Pesa'),
        ('bank_transfer', 'Bank Transfer'),
        ('mobile_money', 'Mobile Money'),
    ]
    
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='repayments')
    
    # Repayment Details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Repayment amount in KSh"
    )
    repayment_date = models.DateField(help_text="Date of repayment")
    due_date = models.DateField(help_text="Due date for repayment")
    
    # Payment Details
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='cash'
    )
    payment_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Payment reference number"
    )
    
    # Status and Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    confirmed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='confirmed_repayments'
    )
    confirmed_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Loan Repayment'
        verbose_name_plural = 'Loan Repayments'
        ordering = ['-repayment_date']
    
    def __str__(self):
        return f"{self.loan.borrower.full_name} - {self.amount} KSh - {self.loan.chama.name}"
    
    @property
    def is_late(self):
        return self.repayment_date > self.due_date