from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Max, Q
from django.shortcuts import get_object_or_404, redirect, render

from surveys.models import Question, Survey
from surveys.views import is_admin
from .models import SurveyResponse


@login_required
def survey_fill(request, pk):
    """Render an active survey for a normal user to fill out and submit."""
    survey = get_object_or_404(Survey, pk=pk, active=True)
    questions = survey.questions.all()

    if request.method == "POST":
        answers = {}
        missing = []

        for q in questions:
            if q.question_type == Question.TYPE_MATRIX:
                row_answers = {}
                for r_idx, row_label in enumerate(q.options.get("rows", [])):
                    val = request.POST.get(f"q_{q.pk}_row_{r_idx}", "").strip()
                    if val:
                        row_answers[row_label] = val
                if q.required and len(row_answers) < len(q.options.get("rows", [])):
                    missing.append(q.label)
                answers[str(q.pk)] = row_answers
            else:
                val = request.POST.get(f"q_{q.pk}", "").strip()
                if q.required and not val:
                    missing.append(q.label)
                answers[str(q.pk)] = val

        if missing:
            messages.error(request, f"Please answer all required questions: {', '.join(missing)}")
            return render(request, "responses/survey_fill.html", {"survey": survey, "questions": questions})

        lat_raw = request.POST.get("latitude", "").strip()
        lng_raw = request.POST.get("longitude", "").strip()
        latitude = round(float(lat_raw), 6) if lat_raw else None
        longitude = round(float(lng_raw), 6) if lng_raw else None

        SurveyResponse.objects.create(
            survey=survey,
            user=request.user,
            latitude=latitude,
            longitude=longitude,
            answers=answers,
        )
        messages.success(request, f'Thank you! Your response for "{survey.title}" has been recorded.')
        return redirect("surveys:user_survey_list")

    return render(request, "responses/survey_fill.html", {"survey": survey, "questions": questions})


@login_required
@user_passes_test(is_admin)
def analytics(request):
    """Overall KPIs and per-survey response summary for admin users."""
    total_responses = SurveyResponse.objects.count()
    total_surveys = Survey.objects.count()
    active_surveys = Survey.objects.filter(active=True).count()
    unique_respondents = (
        SurveyResponse.objects.filter(user__isnull=False)
        .values("user")
        .distinct()
        .count()
    )
    gps_responses = SurveyResponse.objects.filter(
        latitude__isnull=False, longitude__isnull=False
    ).count()

    survey_stats = Survey.objects.annotate(
        response_count=Count("responses"),
        gps_count=Count(
            "responses",
            filter=Q(responses__latitude__isnull=False, responses__longitude__isnull=False),
        ),
        last_submitted=Max("responses__submitted_at"),
    ).order_by("-response_count", "-created_at")

    return render(
        request,
        "responses/analytics.html",
        {
            "total_responses": total_responses,
            "total_surveys": total_surveys,
            "active_surveys": active_surveys,
            "unique_respondents": unique_respondents,
            "gps_responses": gps_responses,
            "survey_stats": survey_stats,
        },
    )


@login_required
@user_passes_test(is_admin)
def survey_analytics(request, pk):
    """Detailed response list and KPIs for a single survey."""
    survey = get_object_or_404(Survey, pk=pk)
    responses = survey.responses.select_related("user").all()
    gps_count = responses.filter(latitude__isnull=False, longitude__isnull=False).count()
    unique_users = responses.filter(user__isnull=False).values("user").distinct().count()

    return render(
        request,
        "responses/survey_analytics.html",
        {
            "survey": survey,
            "responses": responses,
            "total_count": responses.count(),
            "gps_count": gps_count,
            "unique_users": unique_users,
        },
    )


@login_required
@user_passes_test(is_admin)
def analytics(request):
    """Overall KPIs and per-survey response summary for admin users."""
    total_responses = SurveyResponse.objects.count()
    total_surveys = Survey.objects.count()
    active_surveys = Survey.objects.filter(active=True).count()
    unique_respondents = (
        SurveyResponse.objects.filter(user__isnull=False)
        .values("user")
        .distinct()
        .count()
    )
    gps_responses = SurveyResponse.objects.filter(
        latitude__isnull=False, longitude__isnull=False
    ).count()

    survey_stats = Survey.objects.annotate(
        response_count=Count("responses"),
        gps_count=Count(
            "responses",
            filter=Q(responses__latitude__isnull=False, responses__longitude__isnull=False),
        ),
        last_submitted=Max("responses__submitted_at"),
    ).order_by("-response_count", "-created_at")

    return render(
        request,
        "responses/analytics.html",
        {
            "total_responses": total_responses,
            "total_surveys": total_surveys,
            "active_surveys": active_surveys,
            "unique_respondents": unique_respondents,
            "gps_responses": gps_responses,
            "survey_stats": survey_stats,
        },
    )


@login_required
@user_passes_test(is_admin)
def survey_analytics(request, pk):
    """Detailed response list and KPIs for a single survey."""
    survey = get_object_or_404(Survey, pk=pk)
    responses = survey.responses.select_related("user").all()
    gps_count = responses.filter(latitude__isnull=False, longitude__isnull=False).count()
    unique_users = responses.filter(user__isnull=False).values("user").distinct().count()

    return render(
        request,
        "responses/survey_analytics.html",
        {
            "survey": survey,
            "responses": responses,
            "total_count": responses.count(),
            "gps_count": gps_count,
            "unique_users": unique_users,
        },
    )
