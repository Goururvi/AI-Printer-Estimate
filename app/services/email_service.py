import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import get_settings

settings = get_settings()


def send_email(to_email: str, subject: str, body: str, html_body: str = None) -> bool:
    """Send an email notification."""

    if not settings.email_enabled:
        print(f"[EMAIL DISABLED] Would send to {to_email}: {subject}")
        return True

    if not all([settings.smtp_host, settings.smtp_user, settings.smtp_password]):
        print("[EMAIL] SMTP not configured")
        return False

    try:
        msg = MIMEMultipart('alternative')
        msg['From'] = settings.smtp_from_email or settings.smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))
        if html_body:
            msg.attach(MIMEText(html_body, 'html'))

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)

        print(f"[EMAIL] Sent to {to_email}: {subject}")
        return True

    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
        return False


def send_order_confirmation(to_email: str, order_id: int, total_price: float, specs: dict) -> bool:
    """Send order confirmation email."""

    subject = f"Print Order #{order_id} - Estimate Ready"

    body = f"""
Your print order has been received and estimated.

Order ID: #{order_id}
Estimated Total: ${total_price:.2f}

Specifications:
- Quantity: {specs.get('quantity', 'N/A')}
- Size: {specs.get('size', 'N/A')}
- Paper Type: {specs.get('paper_type', 'N/A')}
- Color: {specs.get('color', 'N/A')}
- Finishing: {', '.join(specs.get('finishing', [])) or 'None'}

Please review and approve your order.

Thank you for choosing our print services!
"""

    html_body = f"""
<html>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
    <h2 style="color: #2c3e50;">Print Order #{order_id}</h2>
    <p style="font-size: 24px; color: #27ae60; font-weight: bold;">Estimated Total: ${total_price:.2f}</p>

    <h3 style="color: #34495e;">Specifications</h3>
    <table style="border-collapse: collapse; width: 100%;">
        <tr style="background: #f8f9fa;"><td style="padding: 8px; border: 1px solid #ddd;"><strong>Quantity</strong></td><td style="padding: 8px; border: 1px solid #ddd;">{specs.get('quantity', 'N/A')}</td></tr>
        <tr><td style="padding: 8px; border: 1px solid #ddd;"><strong>Size</strong></td><td style="padding: 8px; border: 1px solid #ddd;">{specs.get('size', 'N/A')}</td></tr>
        <tr style="background: #f8f9fa;"><td style="padding: 8px; border: 1px solid #ddd;"><strong>Paper Type</strong></td><td style="padding: 8px; border: 1px solid #ddd;">{specs.get('paper_type', 'N/A')}</td></tr>
        <tr><td style="padding: 8px; border: 1px solid #ddd;"><strong>Color</strong></td><td style="padding: 8px; border: 1px solid #ddd;">{specs.get('color', 'N/A')}</td></tr>
        <tr style="background: #f8f9fa;"><td style="padding: 8px; border: 1px solid #ddd;"><strong>Finishing</strong></td><td style="padding: 8px; border: 1px solid #ddd;">{', '.join(specs.get('finishing', [])) or 'None'}</td></tr>
    </table>

    <p style="margin-top: 20px;">Please review and approve your order.</p>
    <p style="color: #7f8c8d;">Thank you for choosing our print services!</p>
</body>
</html>
"""

    return send_email(to_email, subject, body, html_body)


def send_order_approved(to_email: str, order_id: int, total_price: float) -> bool:
    """Send order approved email."""

    subject = f"Print Order #{order_id} - Approved"

    body = f"""
Great news! Your print order has been approved.

Order ID: #{order_id}
Total: ${total_price:.2f}

Your order is now in production. We'll notify you when it's ready.

Thank you for your business!
"""

    html_body = f"""
<html>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
    <h2 style="color: #27ae60;">Order Approved!</h2>
    <p>Your print order <strong>#{order_id}</strong> has been approved.</p>
    <p style="font-size: 24px; color: #2c3e50; font-weight: bold;">Total: ${total_price:.2f}</p>
    <p>Your order is now in production. We'll notify you when it's ready.</p>
    <p style="color: #7f8c8d;">Thank you for your business!</p>
</body>
</html>
"""

    return send_email(to_email, subject, body, html_body)


def send_order_rejected(to_email: str, order_id: int, notes: str = None) -> bool:
    """Send order rejected email."""

    subject = f"Print Order #{order_id} - Not Approved"

    body = f"""
Your print order could not be approved at this time.

Order ID: #{order_id}
{f'Reason: {notes}' if notes else ''}

Please contact us if you have any questions or would like to modify your order.

Thank you for considering our print services.
"""

    html_body = f"""
<html>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
    <h2 style="color: #e74c3c;">Order Not Approved</h2>
    <p>Your print order <strong>#{order_id}</strong> could not be approved at this time.</p>
    {f'<p><strong>Reason:</strong> {notes}</p>' if notes else ''}
    <p>Please contact us if you have any questions or would like to modify your order.</p>
    <p style="color: #7f8c8d;">Thank you for considering our print services.</p>
</body>
</html>
"""

    return send_email(to_email, subject, body, html_body)
