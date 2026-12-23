from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Item(models.Model):
    class ReportType(models.TextChoices):
        LOST = 'lost', 'Lost'
        FOUND = 'found', 'Found'

    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        CLAIMED = 'claimed', 'Claimed'
        RETURNED = 'returned', 'Returned'

    class Colour(models.TextChoices):
        BLACK = 'black', 'Black'
        WHITE = 'white', 'White'
        GREY = 'grey', 'Grey'
        RED = 'red', 'Red'
        BLUE = 'blue', 'Blue'
        GREEN = 'green', 'Green'
        YELLOW = 'yellow', 'Yellow'
        BROWN = 'brown', 'Brown'
        OTHER = 'other', 'Other or mixed'

    class Zone(models.TextChoices):
        LIBRARY = 'library', 'Library'
        CANTEEN = 'canteen', 'Canteen'
        MAIN_GATE = 'main_gate', 'Main gate'
        BLOCK_A = 'block_a', 'Block A'
        BLOCK_B = 'block_b', 'Block B'
        LAB = 'lab', 'Computer labs'
        PARKING = 'parking', 'Parking'
        OTHER = 'other', 'Somewhere else'

    title = models.CharField(max_length=100)
    description = models.TextField()
    report_type = models.CharField(max_length=10, choices=ReportType.choices)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    colour = models.CharField(max_length=20, choices=Colour.choices, default=Colour.OTHER)
    campus_zone = models.CharField(max_length=20, choices=Zone.choices, default=Zone.OTHER)
    location = models.CharField(max_length=100)
    date_happened = models.DateField()
    image = models.ImageField(upload_to='items/', blank=True)
    private_evidence = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='items')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.report_type})"