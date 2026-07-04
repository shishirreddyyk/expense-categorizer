from rest_framework import serializers
from .models import Transaction

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            "id", "description", "merchant", "amount", "date",
            "category", "categorized_by", "created_at",
        ]
        # category/source are set by the categorizer on create, not the client.
        read_only_fields = ["categorized_by", "created_at"]

    def create(self, validated_data):
        from .categorizer import categorize
        category, source = categorize(
            validated_data.get("description", ""),
            validated_data.get("merchant", ""),
            validated_data.get("amount", 0),
        )
        validated_data["category"] = category
        validated_data["categorized_by"] = source
        return super().create(validated_data)
