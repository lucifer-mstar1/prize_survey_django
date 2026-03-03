import io, random
from django.contrib import admin, messages
from django.urls import path
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook

from .models import Survey, Participant, Response

@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ("id","title","start_at","end_at","winner_display","created_at")
    actions = ("pick_random_winner",)

    def winner_display(self, obj):
        if obj.winner:
            return f"{obj.winner.full_name} {obj.winner.surname} ({obj.winner.age})"
        return "-"
    winner_display.short_description = "Winner"

    @admin.action(description="Pick random winner (only after end time)")
    def pick_random_winner(self, request, queryset):
        for survey in queryset:
            if survey.end_at and timezone.now() < survey.end_at:
                messages.error(request, f"Survey {survey.id} has not ended yet.")
                continue
            pool = list(survey.participants.filter(response__isnull=False))
            if not pool:
                messages.error(request, f"Survey {survey.id}: no submissions.")
                continue
            winner = random.choice(pool)
            survey.participants.update(is_winner=False, winner_status=Participant.STATUS_PENDING)
            winner.is_winner = True
            winner.winner_status = Participant.STATUS_PENDING
            winner.save(update_fields=["is_winner","winner_status"])
            survey.winner = winner
            survey.save(update_fields=["winner"])
            messages.success(request, f"Winner selected: {winner.full_name} {winner.surname} ({winner.age}). Now set winner_status=CONFIRMED and upload photo if available.")

@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ("id","full_name","surname","age","phone","submitted_at","is_winner","winner_status")
    list_filter = ("is_winner","winner_status","survey")
    search_fields = ("full_name","surname","phone")
    readonly_fields = ("submitted_at","ip_address","user_agent","token")
    actions = ("export_selected_xlsx",)

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path("export-all-xlsx/", self.admin_site.admin_view(self.export_all_xlsx), name="participants_export_all_xlsx"),
        ]
        return custom + urls

    def export_all_xlsx(self, request):
        qs = Participant.objects.all().order_by("submitted_at")
        return export_participants_xlsx(qs, filename="participants_all.xlsx")

    @admin.action(description="Export selected participants to Excel (.xlsx)")
    def export_selected_xlsx(self, request, queryset):
        return export_participants_xlsx(queryset.order_by("submitted_at"), filename="participants_selected.xlsx")

def export_participants_xlsx(qs, filename="participants.xlsx"):
    wb = Workbook()
    ws = wb.active
    ws.title = "Participants"
    ws.append(["Full name", "Surname", "Phone", "Age"])
    for p in qs:
        ws.append([p.full_name, p.surname, p.phone, p.age])
    buff = io.BytesIO()
    wb.save(buff)
    buff.seek(0)
    resp = HttpResponse(buff.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    resp["Content-Disposition"] = f'attachment; filename="{filename}"'
    return resp

@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ("id","participant","created_at")
    search_fields = ("participant__full_name","participant__surname","participant__phone")
    list_filter = ("participant__survey",)
