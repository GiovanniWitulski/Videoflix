import os
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from email.mime.image import MIMEImage
import six

class AccountActivationTokenGenerator(PasswordResetTokenGenerator):
    """
    Custom token generator for account activation.
    """
    def _make_hash_value(self, user, timestamp):
        """
        Hashes the user's primary key, timestamp, and active status.
        
        Description:
        Including `user.is_active` in the hash ensures that the token becomes 
        invalid as soon as the user activates their account.
        """
        return (
            six.text_type(user.pk) + six.text_type(timestamp) +
            six.text_type(user.is_active)
        )

account_activation_token = AccountActivationTokenGenerator()

def send_html_email(subject, template_name, context, recipient_list):
    """
    Sends a multipart HTML email with an embedded logo.

    Description:
    Renders an HTML template, creates a plain text alternative, and attaches
    the Videoflix logo as an inline image (CID) so it displays correctly in email clients.

    Args:
    - `subject` (str): The subject line of the email.
    - `template_name` (str): Path to the HTML template file.
    - `context` (dict): Data to be rendered into the template.
    - `recipient_list` (list): List of email addresses to send to.
    """
    html_message = render_to_string(template_name, context)
    plain_message = strip_tags(html_message)
    
    email = EmailMultiAlternatives(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        recipient_list
    )
    
    email.mixed_subtype = 'related'
    email.attach_alternative(html_message, "text/html")
    image_path = os.path.join(settings.BASE_DIR, 'img', 'logo.png')

    if os.path.exists(image_path):
        with open(image_path, 'rb') as f:
            image = MIMEImage(f.read(), _subtype="png")
            
            image.add_header('Content-ID', '<logo>') 
            image.add_header('Content-Disposition', 'inline', filename='logo.png')
            email.attach(image)
    email.send(fail_silently=False)