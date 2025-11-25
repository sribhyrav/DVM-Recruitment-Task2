
import random
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from .models import OTP


def generate_otp(length=6):
    return ''.join([str(random.randint(0, 9)) for _ in range(length)])


def create_otp(passenger, purpose='ticket_purchase'):
    OTP.objects.filter(
        passenger=passenger,
        purpose=purpose,
        is_used=False
    ).update(is_used=True)
    
    code = generate_otp()
    expires_at = timezone.now() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
    
    otp = OTP.objects.create(
        passenger=passenger,
        code=code,
        purpose=purpose,
        expires_at=expires_at
    )
    
    send_otp_email(passenger, code)
    
    return otp


def verify_otp(passenger, code, purpose='ticket_purchase'):
    try:
        otp = OTP.objects.get(
            passenger=passenger,
            code=code,
            purpose=purpose,
            is_used=False
        )
        
        if otp.is_valid():
            otp.is_used = True
            otp.save()
            return True, "OTP verified successfully"
        else:
            return False, "OTP has expired"
    except OTP.DoesNotExist:
        return False, "Invalid OTP code"


def send_otp_email(passenger, otp_code):
    subject = 'Your Metro Ticket Purchase OTP'
    message = f'''Hello {passenger.get_full_name() or passenger.username},

Your OTP for ticket purchase is: {otp_code}

This OTP will expire in {settings.OTP_EXPIRY_MINUTES} minutes.

If you did not request this OTP, please ignore this email.

Thank you,
Metro Ticket System'''
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [passenger.email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Error sending OTP email: {e}")


def send_ticket_purchase_email(ticket):
    passenger = ticket.passenger
    subject = 'Metro Ticket Purchase Confirmation'
    
    transfer_info = ''
    if ticket.transfer_instructions:
        transfer_info = '\n\nTransfer Instructions:\n'
        for i, instruction in enumerate(ticket.transfer_instructions, 1):
            transfer_info += f'{i}. {instruction}\n'
    else:
        transfer_info = '\n\nDirect journey - no transfers required'
    
    message = f'''Hello {passenger.get_full_name() or passenger.username},

Your metro ticket has been purchased successfully!

Ticket Details:
- Ticket ID: {ticket.ticket_id}
- Origin: {ticket.origin.name}
- Destination: {ticket.destination.name}
- Price: ₹{ticket.price:.2f}
- Purchase Date: {ticket.purchase_date.strftime("%B %d, %Y at %I:%M %p")}
- Status: {ticket.get_status_display()}
{transfer_info}

Please keep this ticket ID safe. You will need it when entering and exiting metro stations.

Thank you for using Metro Ticket System!'''
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [passenger.email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Error sending ticket purchase email: {e}")
