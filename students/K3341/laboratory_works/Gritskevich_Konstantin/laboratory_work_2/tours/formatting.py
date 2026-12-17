def money(value):
    """Рубли с разделителями разрядов и копейками для дробных цен."""
    amount = f"{value:,.2f}".removesuffix(".00")
    return amount.replace(",", "\u00a0").replace(".", ",")
