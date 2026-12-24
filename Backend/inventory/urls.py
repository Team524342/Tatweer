from django.urls import path

from .views import (
    InventoryListView,
    StockAdjustmentView,
    InventoryHistoryView,
    LowStockView
)

urlpatterns = [
    path('', InventoryListView.as_view(), name='inventory-list'),
    path('adjust/', StockAdjustmentView.as_view(), name='stock-adjust'),
    path('history/', InventoryHistoryView.as_view(), name='inventory-history'),
    path('low-stock/', LowStockView.as_view(), name='low-stock'),
]