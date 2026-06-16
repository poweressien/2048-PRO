from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import WithdrawalRequest


@receiver(post_save, sender=WithdrawalRequest)
def notify_withdrawal_status(sender, instance, created, **kwargs):
    if not created and instance.status in ['approved', 'rejected']:
        subject = f'Withdrawal {instance.status.title()} - 2048 Pro'
        if instance.status == 'approved':
            msg = f'Your withdrawal of ₦{instance.amount_naira} has been approved! Payment sent.'
        else:
            msg = f'Your withdrawal request was rejected. Reason: {instance.admin_note}. Coins have been refunded.'
            # Refund coins
            instance.user.profile.add_coins(instance.amount_coins, 'Withdrawal refund')

        try:
            send_mail(subject, msg, settings.DEFAULT_FROM_EMAIL, [instance.user.email], fail_silently=True)
        except Exception:
            pass
