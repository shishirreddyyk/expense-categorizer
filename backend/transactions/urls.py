from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import TransactionViewSet, summary

router = DefaultRouter()
router.register("transactions", TransactionViewSet, basename="transaction")

urlpatterns = [
    path("summary/", summary, name="summary"),
] + router.urls
