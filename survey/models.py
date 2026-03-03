import uuid
from django.db import models
from django.utils import timezone

class Survey(models.Model):
    title = models.CharField(max_length=200, default="Social Media Habits")
    description = models.TextField(blank=True, default="")
    start_at = models.DateTimeField(null=True, blank=True)
    end_at = models.DateTimeField(null=True, blank=True)
    winner = models.ForeignKey('Participant', null=True, blank=True, on_delete=models.SET_NULL, related_name='won_surveys')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.pk})"

class Participant(models.Model):
    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_DISQUALIFIED = "disqualified"
    WINNER_STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_DISQUALIFIED, "Disqualified"),
    ]

    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='participants')
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    full_name = models.CharField(max_length=80)
    surname = models.CharField(max_length=80)
    phone = models.CharField(max_length=32, unique=True)
    age = models.PositiveSmallIntegerField()

    consent_phone = models.BooleanField(default=False)
    consent_public = models.BooleanField(default=False)
    consent_photo = models.BooleanField(default=False)

    language = models.CharField(max_length=2, default="uz")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=300, blank=True, default="")

    submitted_at = models.DateTimeField(auto_now_add=True)

    is_winner = models.BooleanField(default=False)
    winner_status = models.CharField(max_length=20, choices=WINNER_STATUS_CHOICES, default=STATUS_PENDING)
    winner_photo = models.FileField(upload_to="winner_photos/", null=True, blank=True)

    def __str__(self):
        return f"{self.full_name} {self.surname} ({self.phone})"

class Response(models.Model):
    participant = models.OneToOneField(Participant, on_delete=models.CASCADE, related_name='response')
    answers = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Response #{self.pk} ({self.participant_id})"
