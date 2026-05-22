from weasyprint import HTML
import io

def generate_invoice_pdf(invoice, store_name):
    # Format totals for display with thousands separator
    def fmt(val):
        return f"{val:,.0f}".replace(",", ".")

    html_content = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{ margin: 40px; }}
            body {{ font-family: 'Helvetica', 'Arial', sans-serif; color: #1e293b; line-height: 1.5; margin: 0; }}
            .header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 40px; border-bottom: 4px solid #2563eb; padding-bottom: 20px; }}
            .brand {{ color: #2563eb; font-size: 28px; font-weight: 900; text-transform: uppercase; letter-spacing: -1px; }}
            .invoice-label {{ font-size: 32px; font-weight: 200; color: #64748b; text-align: right; }}
            
            .info-grid {{ width: 100%; margin-bottom: 40px; border-collapse: collapse; }}
            .info-col {{ width: 50%; vertical-align: top; }}
            .label {{ font-size: 11px; font-weight: 800; color: #64748b; text-transform: uppercase; margin-bottom: 4px; }}
            .value {{ font-size: 14px; font-weight: 500; color: #1e293b; }}

            .table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            .table th {{ background-color: #f8fafc; color: #64748b; font-size: 11px; font-weight: 800; text-transform: uppercase; padding: 12px 8px; text-align: left; border-bottom: 2px solid #e2e8f0; }}
            .table td {{ padding: 12px 8px; border-bottom: 1px solid #f1f5f9; font-size: 13px; }}
            .table tr:nth-child(even) {{ background-color: #fbfcfd; }}

            .totals-container {{ margin-top: 30px; width: 100%; }}
            .total-row {{ text-align: right; padding: 8px 0; }}
            .total-label {{ font-size: 14px; color: #64748b; margin-right: 20px; }}
            .total-value {{ font-size: 24px; font-weight: 900; color: #2563eb; }}
            
            .footer {{ margin-top: 60px; text-align: center; border-top: 1px solid #e2e8f0; padding-top: 20px; color: #94a3b8; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div style="float: left;">
                <div class="brand">{store_name}</div>
                <div style="font-size: 12px; color: #64748b; margin-top: 4px;">Sistema Máster de Inventario y Ventas</div>
            </div>
            <div style="float: right;" class="invoice-label">FACTURA</div>
            <div style="clear: both;"></div>
        </div>

        <table class="info-grid">
          <tr>
            <td class="info-col">
              <div class="label">Emitido Para</div>
              <div class="value">Cliente de Mostrador</div>
            </td>
            <td class="info-col" style="text-align: right;">
              <div class="label">Detalles de Factura</div>
              <div class="value"># {invoice.id}</div>
              <div class="value">{invoice.date.strftime('%d/%m/%Y %H:%M')}</div>
              <div class="value">Método: {invoice.payment_method}</div>
            </td>
          </tr>
        </table>

        <table class="table">
            <thead>
                <tr>
                    <th>Descripción / ID Producto</th>
                    <th style="text-align: center;">Cant.</th>
                    <th style="text-align: right;">P. Unitario</th>
                    <th style="text-align: right;">Subtotal</th>
                </tr>
            </thead>
            <tbody>
                {"".join([f'<tr><td>{d.product_name or f"Producto #{d.product_id}"}</td><td style="text-align: center;">{d.quantity}</td><td style="text-align: right;">${fmt(d.unit_price)}</td><td style="text-align: right;">${fmt(d.quantity * d.unit_price)}</td></tr>' for d in invoice.details])}
            </tbody>
        </table>

        <div class="totals-container">
            <div class="total-row">
                <span class="total-label">TOTAL A PAGAR</span>
                <span class="total-value">${fmt(invoice.total_amount)}</span>
            </div>
        </div>

        <div class="footer">
            <p>¡Gracias por su compra en <strong>{store_name}</strong>!</p>
            <p style="font-size: 10px;">Esta es una representación física de una venta digital. Generado por StockMaster Pro.</p>
        </div>
    </body>
    </html>
    """
    
    pdf_bytes = HTML(string=html_content).write_pdf()
    return pdf_bytes

def generate_utility_report_pdf(data, store_name, period):
    # data: list of dicts with date, total_sales, total_cost, utility
    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: sans-serif; }}
            .header {{ text-align: center; border-bottom: 2px solid #333; padding-bottom: 10px; }}
            .table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            .table th, .table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            .total-row {{ background-color: #f2f2f2; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Utility Report - {store_name}</h1>
            <p>Period: {period}</p>
        </div>
        <table class="table">
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Sales</th>
                    <th>Costs</th>
                    <th>Utility (Sale - Cost)</th>
                </tr>
            </thead>
            <tbody>
                {"".join([f'<tr><td>{d["date"]}</td><td>${d["total_sales"]:.2f}</td><td>${d["total_cost"]:.2f}</td><td>${d["utility"]:.2f}</td></tr>' for d in data])}
            </tbody>
        </table>
    </body>
    </html>
    """
    return HTML(string=html_content).write_pdf()
