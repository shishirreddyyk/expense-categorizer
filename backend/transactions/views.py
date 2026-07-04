from decimal import Decimal
from collections import defaultdict

from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Transaction, CATEGORIES
from .serializers import TransactionSerializer
from .categorizer import categorize


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer

    def partial_update(self, request, *args, **kwargs):
        # A manual category override marks the row as human-categorized.
        if "category" in request.data:
            request.data["categorized_by"] = "manual"
            instance = self.get_object()
            instance.category = request.data["category"]
            instance.categorized_by = "manual"
            instance.save(update_fields=["category", "categorized_by"])
            return Response(self.get_serializer(instance).data)
        return super().partial_update(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def recategorize(self, request, pk=None):
        tx = self.get_object()
        category, source = categorize(tx.description, tx.merchant, tx.amount)
        tx.category, tx.categorized_by = category, source
        tx.save(update_fields=["category", "categorized_by"])
        return Response(self.get_serializer(tx).data)

    @action(detail=False, methods=["post"])
    def bulk(self, request):
        # Batch-categorize many rows at once - the manual-workflow replacement.
        rows = request.data if isinstance(request.data, list) else request.data.get("items", [])
        created = []
        for row in rows:
            serializer = self.get_serializer(data=row)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            created.append(serializer.data)
        return Response(created, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def summary(request):
    totals = defaultdict(lambda: {"count": 0, "total": Decimal("0")})
    for tx in Transaction.objects.all():
        bucket = totals[tx.category]
        bucket["count"] += 1
        bucket["total"] += tx.amount
    data = [
        {"category": cat, "count": v["count"], "total": str(v["total"])}
        for cat, v in totals.items()
    ]
    data.sort(key=lambda d: Decimal(d["total"]), reverse=True)
    return Response({"categories": CATEGORIES, "summary": data})
