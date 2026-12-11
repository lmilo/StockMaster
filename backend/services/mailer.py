from utils.email_service import send_low_stock_email


def check_stock_and_notify(product, user):
    if product.stock <= 5:
        print(f"Stock alert triggered for {product.name} (Stock: {product.stock})")
        send_low_stock_email(
            to_email=user.email,
            store_name=user.store_name,
            product_name=product.name,
            current_stock=product.stock
        )
