from django.contrib import admin
from .models import Chama, ChamaMembership, Contribution, Loan, LoanRepayment


@admin.register(Chama)
class ChamaAdmin(admin.ModelAdmin):
    list_display = ('name', 'treasurer', 'status', 'member_count', 'contribution_amount', 'current_balance', 'created_at')
    list_filter = ('status', 'meeting_frequency', 'created_at')
    search_fields = ('name', 'description', 'treasurer__email', 'treasurer__first_name', 'treasurer__last_name')
    raw_id_fields = ('treasurer',)
    readonly_fields = ('created_at', 'updated_at', 'total_contributions', 'total_loans_given', 'current_balance')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'treasurer', 'status')
        }),
        ('Financial Details', {
            'fields': ('contribution_amount', 'meeting_frequency', 'max_members')
        }),
        ('Meeting Details', {
            'fields': ('meeting_day', 'meeting_time', 'meeting_location')
        }),
        ('Financial Tracking', {
            'fields': ('total_contributions', 'total_loans_given', 'current_balance'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('treasurer')


@admin.register(ChamaMembership)
class ChamaMembershipAdmin(admin.ModelAdmin):
    list_display = ('chama', 'member', 'status', 'joined_at', 'approved_at', 'total_contributions')
    list_filter = ('status', 'chama', 'joined_at')
    search_fields = ('chama__name', 'member__email', 'member__first_name', 'member__last_name')
    raw_id_fields = ('chama', 'member')
    readonly_fields = ('joined_at', 'approved_at', 'left_at')
    
    fieldsets = (
        ('Membership Information', {
            'fields': ('chama', 'member', 'status')
        }),
        ('Financial Tracking', {
            'fields': ('total_contributions', 'total_loans_received')
        }),
        ('Timestamps', {
            'fields': ('joined_at', 'approved_at', 'left_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('chama', 'member')


@admin.register(Contribution)
class ContributionAdmin(admin.ModelAdmin):
    list_display = ('chama', 'member', 'amount', 'contribution_date', 'status', 'payment_method')
    list_filter = ('status', 'payment_method', 'chama', 'contribution_date')
    search_fields = ('chama__name', 'member__email', 'member__first_name', 'member__last_name', 'payment_reference')
    raw_id_fields = ('chama', 'member', 'confirmed_by')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Contribution Information', {
            'fields': ('chama', 'member', 'amount', 'contribution_date', 'due_date')
        }),
        ('Payment Details', {
            'fields': ('payment_method', 'payment_reference', 'status')
        }),
        ('Confirmation', {
            'fields': ('confirmed_by', 'confirmed_at', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('chama', 'member', 'confirmed_by')


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('chama', 'borrower', 'amount', 'interest_rate', 'duration_months', 'status', 'application_date')
    list_filter = ('status', 'chama', 'application_date', 'interest_rate')
    search_fields = ('chama__name', 'borrower__email', 'borrower__first_name', 'borrower__last_name', 'purpose')
    raw_id_fields = ('chama', 'borrower', 'approved_by')
    readonly_fields = ('created_at', 'updated_at', 'total_amount_due', 'remaining_amount')
    
    fieldsets = (
        ('Loan Information', {
            'fields': ('chama', 'borrower', 'amount', 'interest_rate', 'duration_months', 'purpose')
        }),
        ('Application Details', {
            'fields': ('application_date', 'approved_date', 'disbursement_date', 'due_date')
        }),
        ('Status and Approval', {
            'fields': ('status', 'approved_by', 'guarantors')
        }),
        ('Financial Tracking', {
            'fields': ('total_amount_due', 'amount_paid', 'remaining_amount')
        }),
        ('Additional Information', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('chama', 'borrower', 'approved_by')


@admin.register(LoanRepayment)
class LoanRepaymentAdmin(admin.ModelAdmin):
    list_display = ('loan', 'amount', 'repayment_date', 'status', 'payment_method')
    list_filter = ('status', 'payment_method', 'loan__chama', 'repayment_date')
    search_fields = ('loan__chama__name', 'loan__borrower__email', 'loan__borrower__first_name', 'loan__borrower__last_name', 'payment_reference')
    raw_id_fields = ('loan', 'confirmed_by')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Repayment Information', {
            'fields': ('loan', 'amount', 'repayment_date', 'due_date')
        }),
        ('Payment Details', {
            'fields': ('payment_method', 'payment_reference', 'status')
        }),
        ('Confirmation', {
            'fields': ('confirmed_by', 'confirmed_at', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('loan__chama', 'loan__borrower', 'confirmed_by')