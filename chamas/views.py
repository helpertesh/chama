from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import json

from .models import Chama, ChamaMembership, Contribution, Loan, LoanRepayment
from .forms import (
    ChamaForm, ContributionForm, LoanApplicationForm, LoanRepaymentForm, 
    ChamaInviteForm, ChamaJoinForm, ChamaSearchForm, MemberApprovalForm, ChamaSettingsForm
)
from accounts.models import UserActivity


def log_user_activity(user, activity_type, description, metadata=None, request=None):
    """Log user activity"""
    UserActivity.objects.create(
        user=user,
        activity_type=activity_type,
        description=description,
        metadata=metadata or {},
        ip_address=request.META.get('REMOTE_ADDR') if request else None,
        user_agent=request.META.get('HTTP_USER_AGENT') if request else None
    )


@login_required
def chama_dashboard(request):
    """
    Main Chama dashboard for users
    """
    user = request.user
    
    # Get user's Chamas
    if user.role == 'treasurer':
        treasured_chamas = Chama.objects.filter(treasurer=user)
        joined_chamas = Chama.objects.filter(members=user).exclude(treasurer=user)
    else:
        treasured_chamas = []
        joined_chamas = Chama.objects.filter(members=user)
    
    # Get pending invitations
    pending_invitations = ChamaMembership.objects.filter(
        member=user,
        status='pending'
    ).select_related('chama')
    
    # Get available Chamas to join (exclude user's own Chamas)
    available_chamas = Chama.objects.filter(status='active').exclude(members=user)[:6]
    
    # Get recent activities
    recent_activities = UserActivity.objects.filter(
        user=user,
        activity_type__in=['chama_join', 'chama_create', 'contribution_made', 'loan_apply']
    ).order_by('-created_at')[:5]
    
    # Statistics
    stats = {
        'total_chamas': len(treasured_chamas) + len(joined_chamas),
        'treasured_chamas': len(treasured_chamas),
        'joined_chamas': len(joined_chamas),
        'pending_invitations': pending_invitations.count(),
        'total_contributions': Contribution.objects.filter(member=user).aggregate(
            total=Sum('amount')
        )['total'] or 0,
        'active_loans': Loan.objects.filter(borrower=user, status__in=['active', 'disbursed']).count(),
    }
    
    context = {
        'user': user,
        'treasured_chamas': treasured_chamas,
        'joined_chamas': joined_chamas,
        'pending_invitations': pending_invitations,
        'available_chamas': available_chamas,
        'recent_activities': recent_activities,
        'stats': stats,
    }
    
    return render(request, 'chamas/dashboard.html', context)


@login_required
def create_chama(request):
    """
    Create a new Chama (Treasurer only)
    """
    if request.user.role != 'treasurer':
        messages.error(request, 'Only treasurers can create Chamas.')
        return redirect('chamas:dashboard')
    
    if request.method == 'POST':
        form = ChamaForm(request.POST)
        if form.is_valid():
            chama = form.save(commit=False)
            chama.treasurer = request.user
            chama.save()
            
            # Add treasurer as first member
            ChamaMembership.objects.create(
                chama=chama,
                member=request.user,
                status='active',
                approved_at=timezone.now()
            )
            
            # Log activity
            log_user_activity(
                request.user, 'chama_create', f'Created Chama: {chama.name}',
                {'chama_id': chama.id}, request
            )
            
            messages.success(request, f'Chama "{chama.name}" created successfully!')
            return redirect('chamas:chama_detail', chama.id)
    else:
        form = ChamaForm()
    
    context = {
        'form': form,
    }
    
    return render(request, 'chamas/create_chama.html', context)


@login_required
def chama_detail(request, chama_id):
    """
    View Chama details - accessible to members, treasurers, and potential members
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    # Check if user is member or treasurer
    is_treasurer = chama.treasurer == request.user
    is_member = chama.members.filter(id=request.user.id).exists()
    
    # Allow access to everyone - members, treasurers, and potential members
    # No redirect for non-members, they can see the details and join
    
    # Get memberships
    memberships = ChamaMembership.objects.filter(chama=chama).select_related('member')
    
    # Get recent contributions
    recent_contributions = Contribution.objects.filter(chama=chama).order_by('-contribution_date')[:10]
    
    # Get active loans
    active_loans = Loan.objects.filter(chama=chama, status__in=['active', 'disbursed'])
    
    # Get pending loan applications
    pending_loans = Loan.objects.filter(chama=chama, status='pending')
    
    # Statistics
    stats = {
        'total_members': chama.member_count,
        'total_contributions': chama.total_contributions,
        'current_balance': chama.current_balance,
        'total_loans': chama.total_loans_given,
        'active_loans_count': active_loans.count(),
        'pending_loans_count': pending_loans.count(),
    }
    
    context = {
        'chama': chama,
        'is_treasurer': is_treasurer,
        'is_member': is_member,
        'memberships': memberships,
        'recent_contributions': recent_contributions,
        'active_loans': active_loans,
        'pending_loans': pending_loans,
        'stats': stats,
    }
    
    return render(request, 'chamas/chama_detail.html', context)


@login_required
def join_chama(request, chama_id):
    """
    Join a Chama
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    if not chama.can_join:
        messages.error(request, 'This Chama is not accepting new members.')
        return redirect('chamas:dashboard')
    
    # Check if already a member
    if chama.members.filter(id=request.user.id).exists():
        messages.info(request, 'You are already a member of this Chama.')
        return redirect('chamas:chama_detail', chama.id)
    
    # Create membership request
    membership, created = ChamaMembership.objects.get_or_create(
        chama=chama,
        member=request.user,
        defaults={'status': 'pending'}
    )
    
    if created:
        # Log activity
        log_user_activity(
            request.user, 'chama_join', f'Requested to join Chama: {chama.name}',
            {'chama_id': chama.id}, request
        )
        
        messages.success(request, f'Your request to join "{chama.name}" has been submitted.')
    else:
        messages.info(request, 'You have already requested to join this Chama.')
    
    return redirect('chamas:chama_detail', chama.id)


@login_required
def approve_member(request, chama_id, member_id):
    """
    Approve a member request (Treasurer only)
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    if chama.treasurer != request.user:
        messages.error(request, 'Only the treasurer can approve members.')
        return redirect('chamas:chama_detail', chama.id)
    
    membership = get_object_or_404(ChamaMembership, chama=chama, member_id=member_id)
    
    if membership.status == 'pending':
        membership.status = 'active'
        membership.approved_at = timezone.now()
        membership.save()
        
        messages.success(request, f'{membership.member.full_name} has been approved.')
    else:
        messages.info(request, 'This member has already been processed.')
    
    return redirect('chamas:chama_detail', chama.id)


@login_required
def add_contribution(request, chama_id):
    """
    Add a contribution (Treasurer only)
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    if chama.treasurer != request.user:
        messages.error(request, 'Only the treasurer can record contributions.')
        return redirect('chamas:chama_detail', chama.id)
    
    if request.method == 'POST':
        form = ContributionForm(request.POST)
        if form.is_valid():
            contribution = form.save(commit=False)
            contribution.chama = chama
            contribution.confirmed_by = request.user
            contribution.confirmed_at = timezone.now()
            contribution.status = 'confirmed'
            contribution.save()
            
            # Update Chama balance
            chama.total_contributions += contribution.amount
            chama.current_balance += contribution.amount
            chama.save()
            
            # Update member's total contributions
            membership = ChamaMembership.objects.get(chama=chama, member=contribution.member)
            membership.total_contributions += contribution.amount
            membership.save()
            
            # Log activity
            log_user_activity(
                request.user, 'contribution_made', f'Recorded contribution: {contribution.amount} KSh',
                {'chama_id': chama.id, 'member_id': contribution.member.id}, request
            )
            
            messages.success(request, 'Contribution recorded successfully!')
            return redirect('chamas:chama_detail', chama.id)
    else:
        form = ContributionForm()
    
    context = {
        'form': form,
        'chama': chama,
    }
    
    return render(request, 'chamas/add_contribution.html', context)


@login_required
def apply_loan(request, chama_id):
    """
    Apply for a loan
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    # Check if user is a member
    if not chama.members.filter(id=request.user.id).exists():
        messages.error(request, 'You must be a member to apply for a loan.')
        return redirect('chamas:chama_detail', chama.id)
    
    if request.method == 'POST':
        form = LoanApplicationForm(request.POST)
        if form.is_valid():
            loan = form.save(commit=False)
            loan.chama = chama
            loan.borrower = request.user
            loan.save()
            
            # Log activity
            log_user_activity(
                request.user, 'loan_apply', f'Applied for loan: {loan.amount} KSh',
                {'chama_id': chama.id, 'loan_id': loan.id}, request
            )
            
            messages.success(request, 'Loan application submitted successfully!')
            return redirect('chamas:chama_detail', chama.id)
    else:
        form = LoanApplicationForm()
    
    context = {
        'form': form,
        'chama': chama,
    }
    
    return render(request, 'chamas/apply_loan.html', context)


@login_required
def approve_loan(request, loan_id):
    """
    Approve a loan (Treasurer only)
    """
    loan = get_object_or_404(Loan, id=loan_id)
    
    if loan.chama.treasurer != request.user:
        messages.error(request, 'Only the treasurer can approve loans.')
        return redirect('chamas:chama_detail', loan.chama.id)
    
    if loan.status == 'pending':
        loan.status = 'approved'
        loan.approved_by = request.user
        loan.approved_date = timezone.now().date()
        loan.due_date = timezone.now().date() + timezone.timedelta(days=loan.duration_months * 30)
        loan.save()
        
        messages.success(request, 'Loan approved successfully!')
    else:
        messages.info(request, 'This loan has already been processed.')
    
    return redirect('chamas:chama_detail', loan.chama.id)


# API Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_chama_dashboard(request):
    """
    API endpoint for Chama dashboard data
    """
    try:
        user = request.user
        
        # Get user's Chamas
        if user.role == 'treasurer':
            treasured_chamas = Chama.objects.filter(treasurer=user)
            joined_chamas = Chama.objects.filter(members=user).exclude(treasurer=user)
        else:
            treasured_chamas = []
            joined_chamas = Chama.objects.filter(members=user)
        
        # Statistics
        stats = {
            'total_chamas': len(treasured_chamas) + len(joined_chamas),
            'treasured_chamas': len(treasured_chamas),
            'joined_chamas': len(joined_chamas),
            'total_contributions': Contribution.objects.filter(member=user).aggregate(
                total=Sum('amount')
            )['total'] or 0,
            'active_loans': Loan.objects.filter(borrower=user, status__in=['active', 'disbursed']).count(),
        }
        
        return Response({
            'success': True,
            'stats': stats,
            'treasured_chamas': [
                {
                    'id': chama.id,
                    'name': chama.name,
                    'description': chama.description,
                    'member_count': chama.member_count,
                    'contribution_amount': chama.contribution_amount,
                    'current_balance': chama.current_balance,
                }
                for chama in treasured_chamas
            ],
            'joined_chamas': [
                {
                    'id': chama.id,
                    'name': chama.name,
                    'description': chama.description,
                    'member_count': chama.member_count,
                    'contribution_amount': chama.contribution_amount,
                }
                for chama in joined_chamas
            ]
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@login_required
def create_chama(request):
    """
    Create a new Chama (Promotes user to treasurer if not already)
    """
    if request.method == 'POST':
        form = ChamaForm(request.POST)
        if form.is_valid():
            # Promote user to treasurer if they're not already
            if request.user.role != 'treasurer':
                request.user.role = 'treasurer'
                request.user.save()
                messages.info(request, 'You have been promoted to Treasurer role for creating a Chama.')
            
            chama = form.save(commit=False)
            chama.treasurer = request.user
            chama.save()
            
            # Add treasurer as first member
            ChamaMembership.objects.create(
                chama=chama,
                member=request.user,
                status='active',
                approved_at=timezone.now()
            )
            
            log_user_activity(
                request.user,
                'chama_created',
                f'Created Chama: {chama.name}',
                {'chama_id': chama.id, 'chama_name': chama.name},
                request
            )
            
            messages.success(request, f'Chama "{chama.name}" created successfully! You can now invite members to join.')
            return redirect('chamas:chama_detail', chama_id=chama.id)
    else:
        form = ChamaForm()
    
    return render(request, 'chamas/create_chama.html', {'form': form})


@login_required
def available_chamas(request):
    """
    View available Chamas that users can join
    """
    search_form = ChamaSearchForm(request.GET)
    chamas = Chama.objects.filter(status='active').exclude(members=request.user)
    
    if search_form.is_valid():
        search_query = search_form.cleaned_data.get('search_query')
        search_type = search_form.cleaned_data.get('search_type')
        meeting_frequency = search_form.cleaned_data.get('meeting_frequency')
        max_contribution = search_form.cleaned_data.get('max_contribution')
        
        if search_query:
            if search_type == 'name':
                chamas = chamas.filter(name__icontains=search_query)
            elif search_type == 'location':
                chamas = chamas.filter(meeting_location__icontains=search_query)
            elif search_type == 'frequency':
                chamas = chamas.filter(meeting_frequency__icontains=search_query)
        
        if meeting_frequency:
            chamas = chamas.filter(meeting_frequency=meeting_frequency)
        
        if max_contribution:
            chamas = chamas.filter(contribution_amount__lte=max_contribution)
    
    # Paginate results
    paginator = Paginator(chamas, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'chamas': page_obj,
        'search_form': search_form,
        'total_chamas': chamas.count(),
    }
    
    return render(request, 'chamas/available_chamas.html', context)


@login_required
def join_chama(request, chama_id):
    """
    Join a Chama - Simplified process for members
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    # Check if user is already a member
    if chama.members.filter(id=request.user.id).exists():
        messages.warning(request, 'You are already a member of this Chama.')
        return redirect('chamas:chama_detail', chama_id=chama_id)
    
    # Check if Chama is full
    if chama.is_full:
        messages.error(request, 'This Chama is full and not accepting new members.')
        return redirect('chamas:available_chamas')
    
    # Check if user is trying to join their own Chama
    if chama.treasurer == request.user:
        messages.info(request, 'You are the treasurer of this Chama. You are already a member.')
        return redirect('chamas:chama_detail', chama_id=chama_id)
    
    if request.method == 'POST':
        form = ChamaJoinForm(request.POST)
        if form.is_valid():
            # Create membership request
            membership = ChamaMembership.objects.create(
                chama=chama,
                member=request.user,
                status='pending'
            )
            
            log_user_activity(
                request.user,
                'chama_join_request',
                f'Requested to join Chama: {chama.name}',
                {'chama_id': chama.id, 'chama_name': chama.name},
                request
            )
            
            messages.success(request, f'Your request to join "{chama.name}" has been submitted. The treasurer will review your application.')
            return redirect('chamas:available_chamas')
    else:
        form = ChamaJoinForm(initial={'chama': chama})
    
    context = {
        'chama': chama,
        'form': form,
    }
    
    return render(request, 'chamas/join_chama.html', context)


@login_required
def manage_members(request, chama_id):
    """
    Manage Chama members (Treasurer only)
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    # Check if user is the treasurer
    if chama.treasurer != request.user:
        messages.error(request, 'Only the treasurer can manage members.')
        return redirect('chamas:dashboard')
    
    # Get pending applications
    pending_applications = ChamaMembership.objects.filter(
        chama=chama,
        status='pending'
    )
    
    # Get active members
    active_members = ChamaMembership.objects.filter(
        chama=chama,
        status='active'
    ).exclude(member=request.user)  # Exclude treasurer
    
    context = {
        'chama': chama,
        'pending_applications': pending_applications,
        'active_members': active_members,
    }
    
    return render(request, 'chamas/manage_members.html', context)


@login_required
def approve_member(request, chama_id, membership_id):
    """
    Approve or reject a member application (Treasurer only)
    """
    chama = get_object_or_404(Chama, id=chama_id)
    membership = get_object_or_404(ChamaMembership, id=membership_id, chama=chama)
    
    # Check if user is the treasurer
    if chama.treasurer != request.user:
        messages.error(request, 'Only the treasurer can approve members.')
        return redirect('chamas:dashboard')
    
    if request.method == 'POST':
        form = MemberApprovalForm(request.POST)
        if form.is_valid():
            action = form.cleaned_data['action']
            notes = form.cleaned_data['notes']
            
            if action == 'approve':
                membership.status = 'active'
                membership.approved_at = timezone.now()
                membership.save()
                
                log_user_activity(
                    request.user,
                    'member_approved',
                    f'Approved member: {membership.member.full_name}',
                    {'chama_id': chama.id, 'member_id': membership.member.id},
                    request
                )
                
                messages.success(request, f'{membership.member.full_name} has been approved as a member.')
            else:
                membership.status = 'left'
                membership.left_at = timezone.now()
                membership.save()
                
                log_user_activity(
                    request.user,
                    'member_rejected',
                    f'Rejected member: {membership.member.full_name}',
                    {'chama_id': chama.id, 'member_id': membership.member.id},
                    request
                )
                
                messages.success(request, f'{membership.member.full_name} has been rejected.')
            
            return redirect('chamas:manage_members', chama_id=chama_id)
    else:
        form = MemberApprovalForm()
    
    context = {
        'chama': chama,
        'membership': membership,
        'form': form,
    }
    
    return render(request, 'chamas/approve_member.html', context)


@login_required
def chama_settings(request, chama_id):
    """
    Update Chama settings (Treasurer only)
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    # Check if user is the treasurer
    if chama.treasurer != request.user:
        messages.error(request, 'Only the treasurer can update Chama settings.')
        return redirect('chamas:dashboard')
    
    if request.method == 'POST':
        form = ChamaSettingsForm(request.POST, instance=chama)
        if form.is_valid():
            form.save()
            
            log_user_activity(
                request.user,
                'chama_updated',
                f'Updated Chama settings: {chama.name}',
                {'chama_id': chama.id, 'chama_name': chama.name},
                request
            )
            
            messages.success(request, 'Chama settings updated successfully!')
            return redirect('chamas:chama_detail', chama_id=chama_id)
    else:
        form = ChamaSettingsForm(instance=chama)
    
    context = {
        'chama': chama,
        'form': form,
    }
    
    return render(request, 'chamas/chama_settings.html', context)


@login_required
def invite_member(request, chama_id):
    """
    Invite a member to join Chama (Treasurer only)
    """
    chama = get_object_or_404(Chama, id=chama_id)
    
    # Check if user is the treasurer
    if chama.treasurer != request.user:
        messages.error(request, 'Only the treasurer can invite members.')
        return redirect('chamas:dashboard')
    
    if request.method == 'POST':
        form = ChamaInviteForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            message = form.cleaned_data['message']
            
            # Check if user exists
            try:
                from django.contrib.auth import get_user_model
                User = get_user_model()
                user = User.objects.get(email=email)
                
                # Check if user is already a member
                if chama.members.filter(id=user.id).exists():
                    messages.warning(request, 'This user is already a member of the Chama.')
                else:
                    # Create invitation
                    ChamaMembership.objects.create(
                        chama=chama,
                        member=user,
                        status='pending'
                    )
                    
                    log_user_activity(
                        request.user,
                        'member_invited',
                        f'Invited member: {user.full_name}',
                        {'chama_id': chama.id, 'member_id': user.id},
                        request
                    )
                    
                    messages.success(request, f'Invitation sent to {user.full_name}.')
                    
            except User.DoesNotExist:
                messages.error(request, 'No user found with this email address.')
            
            return redirect('chamas:manage_members', chama_id=chama_id)
    else:
        form = ChamaInviteForm()
    
    context = {
        'chama': chama,
        'form': form,
    }
    
    return render(request, 'chamas/invite_member.html', context)