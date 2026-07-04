from django.db import models

# Fixed set of business-expense categories the categorizer is allowed to use.
CATEGORIES = [
    "Software",
    "Meals & Entertainment",
    "Travel",
    "Office Supplies",
    "Marketing & Advertising",
    "Utilities",
    "Professional Services",
    "Payroll & Contractors",
    "Other",
]

CATEGORY_CHOICES = [(c, c) for c in CATEGORIES]

SOURCE_CHOICES = [
    ("llm", "LLM"),
    ("rule", "Rule"),
    ("manual", "Manual"),
]

class Transaction(models.Model):
    description = models.CharField(max_length=255)
    merchant = models.CharField(max_length=255, blank=True, default="")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    category = models.CharField(max_length=64, choices=CATEGORY_CHOICES, default="Other")
    categorized_by = models.CharField(max_length=16, choices=SOURCE_CHOICES, default="rule")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.date} {self.description} ({self.category})"
