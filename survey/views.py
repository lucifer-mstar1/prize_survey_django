from django.shortcuts import render, redirect
from django.utils import timezone
from django.db import IntegrityError
from .models import Survey, Participant, Response
from .forms import JoinForm, SurveyForm

def get_active_survey():
    survey = Survey.objects.first()
    if not survey:
        now = timezone.now()
        survey = Survey.objects.create(
            title="Social Media Habits",
            description="",
            start_at=now,
            end_at=now + timezone.timedelta(days=3),
        )
    return survey

def survey_state(survey):
    now = timezone.now()
    if survey.start_at and now < survey.start_at:
        return "not_started"
    if survey.end_at and now > survey.end_at:
        return "ended"
    return "open"

def get_client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")

def home(request):
    survey = get_active_survey()
    return render(request, "survey/home.html", {
        "survey": survey,
        "state": survey_state(survey),
        "count": survey.participants.count(),
    })

def join(request):
    survey = get_active_survey()
    state = survey_state(survey)

    if request.session.get("participant_token"):
        return redirect("survey:status")

    if request.method == "POST":
        form = JoinForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            try:
                p = Participant.objects.create(
                    survey=survey,
                    full_name=d["full_name"].strip(),
                    surname=d["surname"].strip(),
                    phone=d["phone"],
                    age=d["age"],
                    consent_phone=d["consent_phone"],
                    consent_public=d["consent_public"],
                    consent_photo=d["consent_photo"],
                    language=getattr(request, "ui_lang", "uz"),
                    ip_address=get_client_ip(request),
                    user_agent=(request.META.get("HTTP_USER_AGENT","") or "")[:300],
                )
            except IntegrityError:
                existing = Participant.objects.filter(phone=d["phone"]).first()
                if existing:
                    request.session["participant_token"] = str(existing.token)
                    return redirect("survey:status")
                raise
            request.session["participant_token"] = str(p.token)
            return redirect("survey:survey")
    else:
        form = JoinForm()

    return render(request, "survey/join.html", {"survey": survey, "state": state, "form": form})

def survey(request):
    survey_obj = get_active_survey()
    state = survey_state(survey_obj)
    token = request.session.get("participant_token")
    if not token:
        return redirect("survey:join")

    participant = Participant.objects.filter(token=token).first()
    if not participant:
        request.session.pop("participant_token", None)
        return redirect("survey:join")

    if hasattr(participant, "response"):
        return redirect("survey:status")

    if state != "open":
        return redirect("survey:status")

    if request.method == "POST":
        form = SurveyForm(request.POST)
        if form.is_valid():
            Response.objects.create(participant=participant, answers=form.cleaned_data)
            return redirect("survey:status")
    else:
        form = SurveyForm(initial={"hours": 2})

    return render(request, "survey/survey.html", {"survey": survey_obj, "state": state, "form": form})

def status(request):
    survey_obj = get_active_survey()
    state = survey_state(survey_obj)
    token = request.session.get("participant_token")
    participant = Participant.objects.filter(token=token).first() if token else None
    submitted = bool(participant and hasattr(participant, "response"))

    is_winner = False
    is_pending_winner = False
    if state == "ended" and participant and submitted:
        is_winner = participant.is_winner and participant.winner_status == Participant.STATUS_CONFIRMED
        is_pending_winner = participant.is_winner and participant.winner_status == Participant.STATUS_PENDING

    return render(request, "survey/status.html", {
        "survey": survey_obj,
        "state": state,
        "participant": participant,
        "submitted": submitted,
        "is_winner": is_winner,
        "is_pending_winner": is_pending_winner,
    })

def winner_public(request):
    survey_obj = get_active_survey()
    state = survey_state(survey_obj)
    winner = None
    if state == "ended":
        w = survey_obj.winner
        if w and w.winner_status == Participant.STATUS_CONFIRMED:
            winner = w
    return render(request, "survey/winner.html", {"survey": survey_obj, "state": state, "winner": winner})
