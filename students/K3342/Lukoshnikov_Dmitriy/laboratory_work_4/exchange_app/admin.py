from django.contrib import admin
from .models import BrokerageOffice, Broker, TradingSession, ProductType, MeasurementUnit, Manufacturer, Product, Lot, LotItem, Deal, OfficeContribution, BrokerPayment, ManufacturerPayment

admin.site.register(BrokerageOffice)
admin.site.register(Broker)
admin.site.register(TradingSession)
admin.site.register(ProductType)
admin.site.register(MeasurementUnit)
admin.site.register(Manufacturer)
admin.site.register(Product)
admin.site.register(Lot)
admin.site.register(LotItem)
admin.site.register(Deal)
admin.site.register(OfficeContribution)
admin.site.register(BrokerPayment)
admin.site.register(ManufacturerPayment)
