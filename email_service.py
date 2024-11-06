from flask_mail import Message, Mail
from flask import current_app, url_for

mail = Mail()

def send_verification_email(user):
    token = user.generate_verification_token()
    verify_url = url_for('verify_email', token=token, _external=True)
    
    msg = Message('Verify Your Email',
                  recipients=[user.email])
    
    msg.body = f'''Hello {user.username},

Welcome to the Medical Education Platform! Please verify your email by clicking on the following link:

{verify_url}

If you did not sign up for this account, please ignore this email.

Best regards,
Medical Education Team
'''
    mail.send(msg)

def send_welcome_email(user):
    msg = Message('Welcome to Medical Education Platform',
                  recipients=[user.email])
    
    msg.body = f'''Hello {user.username},

Thank you for verifying your email. Your account is now fully activated!

You can now access all our medical education resources and start your OSCE preparation journey.

Best regards,
Medical Education Team
'''
    mail.send(msg)
