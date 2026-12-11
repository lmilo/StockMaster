import os

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Header, Mail

SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY', '')
FROM_EMAIL = os.getenv('FROM_EMAIL', 'noreply@stockmaster.com')

def send_email(to_email: str, subject: str, html_content: str, text_content: str = ""):
    if not SENDGRID_API_KEY:
        print(f"Mock sending email to {to_email} - Subject: {subject} (No API KEY)")
        return True
    
    # Use a friendly Name for the From header
    from_sender = f"StockMaster Pro <{FROM_EMAIL}>"
    
    message = Mail(
        from_email=from_sender,
        to_emails=to_email,
        subject=subject,
        html_content=html_content,
        plain_text_content=text_content or "Please use an HTML compatible email client to view this message.")
    
    # Add some security/headers to avoid spam
    message.add_header(Header("X-Entity-ID", "stockmaster-saas"))
    
    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        if response.status_code in [200, 202]:
            return True
        else:
            print(f"Error sending email. Status: {response.status_code}, Body: {response.body}")
            return False
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def get_base_template(store_name: str, title: str, body: str):
    return f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #333; line-height: 1.6;">
        <div style="text-align: center; padding: 20px 0; border-bottom: 2px solid #2563eb;">
            <h1 style="color: #2563eb; margin: 0;">StockMaster Pro</h1>
        </div>
        <div style="padding: 30px 0;">
            <h2 style="color: #1e293b; margin-top: 0;">{title}</h2>
            <p>Hola, integrante de <strong>{store_name}</strong>,</p>
            {body}
        </div>
        <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #eee; text-align: center; font-size: 12px; color: #777;">
            <p>&copy; 2026 StockMaster Pro SaaS. Calle 123 #45-67, Medellín, Colombia.</p>
            <p>Este es un correo automático, por favor no respondas directamente.</p>
        </div>
    </div>
    """

def send_password_reset_email(to_email: str, store_name: str, token: str):
    body = f"""
    <p>Hemos recibido una solicitud para restablecer tu contraseña. Utiliza el siguiente código de seguridad en la aplicación para proceder:</p>
    <div style="background-color: #f8fafc; border: 2px dashed #cbd5e1; padding: 20px; text-align: center; margin: 30px 0; border-radius: 12px;">
        <span style="font-size: 32px; font-weight: 900; letter-spacing: 8px; color: #2563eb;">{token}</span>
    </div>
    <p>Si no solicitaste este cambio, puedes ignorar este correo de forma segura.</p>
    """
    html = get_base_template(store_name, "Restablecimiento de Contraseña", body)
    text = f"Hola, integrante de {store_name}.\n\nTu código de recuperación es: {token}\n\nSi no solicitaste este cambio, ignora este correo."
    return send_email(to_email, "Recupera tu contraseña - StockMaster Pro", html, text)

def send_low_stock_email(to_email: str, store_name: str, product_name: str, current_stock: int):
    body = f"""
    <p>Hemos detectado que el siguiente producto ha alcanzado un nivel de inventario que requiere tu atención:</p>
    <div style="background-color: #f8fafc; border: 2px dashed #cbd5e1; padding: 20px; text-align: center; margin: 30px 0; border-radius: 12px;">
        <p style="margin: 0; color: #64748b; font-size: 14px;">PRODUCTO: {product_name}</p>
        <span style="font-size: 28px; font-weight: 900; color: #2563eb;">Stock: {current_stock}</span>
    </div>
    <p>Te recomendamos realizar un pedido de reabastecimiento para evitar quiebres de inventario en <strong>{store_name}</strong>.</p>
    """
    html = get_base_template(store_name, "Aviso de Inventario", body)
    text = f"Aviso de Inventario: {product_name} tiene {current_stock} unidades restantes."
    return send_email(to_email, f"Información de Inventario - {product_name}", html, text)
