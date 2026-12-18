import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import SurveyForm
from .models import Question, Survey


def is_admin(user):
    return user.groups.filter(name__iexact="admin").exists()


@login_required
def user_survey_list(request):
    """Display all active surveys for normal users."""
    surveys = Survey.objects.filter(active=True)
    return render(request, "surveys/user_survey_list.html", {"surveys": surveys})


@login_required
@user_passes_test(is_admin)
def admin_survey_list(request):
    """Display all surveys for admin management."""
    surveys = Survey.objects.all()
    return render(request, "surveys/admin_survey_list.html", {"surveys": surveys})


@login_required
@user_passes_test(is_admin)
def admin_survey_create(request):
    """Step 1: Create a survey and proceed to adding questions."""
    if request.method == "POST":
        form = SurveyForm(request.POST)
        if form.is_valid():
            survey = form.save(commit=False)
            survey.created_by = request.user
            survey.save()
            return redirect("surveys:admin_survey_questions", pk=survey.pk)
    else:
        form = SurveyForm()

    return render(request, "surveys/admin_survey_create.html", {"form": form})


@login_required
@user_passes_test(is_admin)
def admin_survey_questions(request, pk):
    """Step 2: Add questions to a survey, save as draft, or publish."""
    survey = get_object_or_404(Survey, pk=pk)

    if request.method == "POST":
        action = request.POST.get("action", "add_question")

        if action == "save_draft":
            survey.active = False
            survey.save(update_fields=["active"])
            messages.success(request, f'Survey "{survey.title}" saved as draft.')
            return redirect("surveys:admin_survey_list")

        if action == "publish":
            survey.active = True
            survey.save(update_fields=["active"])
            messages.success(request, f'Survey "{survey.title}" published.')
            return redirect("surveys:admin_survey_list")

        # Default: add_question
        question_type = request.POST.get("question_type", Question.TYPE_TEXT)
        label = request.POST.get("label", "").strip()
        required = request.POST.get("required") == "on"

        if not label:
            messages.error(request, "Question text is required.")
            return redirect("surveys:admin_survey_questions", pk=survey.pk)

        options = {}
        if question_type in (Question.TYPE_DROPDOWN, Question.TYPE_RADIO):
            choices = [c.strip() for c in request.POST.getlist("choice_label") if c.strip()]
            if not choices:
                messages.error(request, "Please add at least one option.")
                return redirect("surveys:admin_survey_questions", pk=survey.pk)
            options = {"choices": choices}

        elif question_type == Question.TYPE_MATRIX:
            rows = [r.strip() for r in request.POST.get("matrix_rows", "").splitlines() if r.strip()]
            cols = [c.strip() for c in request.POST.get("matrix_columns", "").splitlines() if c.strip()]
            if not rows or not cols:
                messages.error(request, "Matrix questions require at least one row and one column.")
                return redirect("surveys:admin_survey_questions", pk=survey.pk)
            options = {"rows": rows, "columns": cols}

        next_order = (survey.questions.last().order + 1) if survey.questions.exists() else 1
        Question.objects.create(
            survey=survey,
            label=label,
            question_type=question_type,
            required=required,
            order=next_order,
            options=options,
        )
        messages.success(request, "Question added.")
        return redirect("surveys:admin_survey_questions", pk=survey.pk)

    return render(
        request,
        "surveys/admin_survey_questions.html",
        {
            "survey": survey,
            "questions": survey.questions.all(),
            "question_types": Question.QUESTION_TYPES,
        },
    )


@login_required
@user_passes_test(is_admin)
def admin_question_edit(request, pk, question_id):
    """Edit an existing question."""
    survey = get_object_or_404(Survey, pk=pk)
    question = get_object_or_404(Question, pk=question_id, survey=survey)

    if request.method == "POST":
        question_type = request.POST.get("question_type", question.question_type)
        label = request.POST.get("label", "").strip()
        required = request.POST.get("required") == "on"

        if not label:
            messages.error(request, "Question text is required.")
            return redirect("surveys:admin_question_edit", pk=survey.pk, question_id=question.pk)

        options = {}
        if question_type in (Question.TYPE_DROPDOWN, Question.TYPE_RADIO):
            choices = [c.strip() for c in request.POST.getlist("choice_label") if c.strip()]
            if not choices:
                messages.error(request, "Please add at least one option.")
                return redirect("surveys:admin_question_edit", pk=survey.pk, question_id=question.pk)
            options = {"choices": choices}
        elif question_type == Question.TYPE_MATRIX:
            rows = [r.strip() for r in request.POST.get("matrix_rows", "").splitlines() if r.strip()]
            cols = [c.strip() for c in request.POST.get("matrix_columns", "").splitlines() if c.strip()]
            if not rows or not cols:
                messages.error(request, "Matrix questions require at least one row and one column.")
                return redirect("surveys:admin_question_edit", pk=survey.pk, question_id=question.pk)
            options = {"rows": rows, "columns": cols}

        question.question_type = question_type
        question.label = label
        question.required = required
        question.options = options
        question.save()
        messages.success(request, "Question updated.")
        return redirect("surveys:admin_survey_questions", pk=survey.pk)

    return render(
        request,
        "surveys/admin_question_edit.html",
        {
            "survey": survey,
            "question": question,
            "question_types": Question.QUESTION_TYPES,
            "matrix_rows_text": "\n".join(question.options.get("rows", [])),
            "matrix_cols_text": "\n".join(question.options.get("columns", [])),
        },
    )


@login_required
@user_passes_test(is_admin)
@require_POST
def admin_question_reorder(request, pk):
    """Persist new question order from drag-and-drop."""
    survey = get_object_or_404(Survey, pk=pk)
    try:
        data = json.loads(request.body)
        order_ids = [int(qid) for qid in data.get("order", [])]
    except (json.JSONDecodeError, TypeError, ValueError):
        return JsonResponse({"status": "error"}, status=400)

    questions_by_id = {q.pk: q for q in survey.questions.all()}
    for idx, qid in enumerate(order_ids, start=1):
        question = questions_by_id.get(qid)
        if question and question.order != idx:
            question.order = idx
            question.save(update_fields=["order"])

    return JsonResponse({"status": "ok"})


@login_required
@user_passes_test(is_admin)
@require_POST
def admin_question_delete(request, pk, question_id):
    """Delete a question from a survey."""
    question = get_object_or_404(Question, pk=question_id, survey_id=pk)
    question.delete()
    messages.success(request, "Question removed.")
    return redirect("surveys:admin_survey_questions", pk=pk)


@login_required
@user_passes_test(is_admin)
@require_POST
def admin_survey_toggle(request, pk):
    """Toggle a survey's active status."""
    survey = get_object_or_404(Survey, pk=pk)
    survey.active = not survey.active
    survey.save(update_fields=["active"])
    status = "activated" if survey.active else "marked inactive"
    messages.success(request, f'Survey "{survey.title}" {status}.')
    return redirect("surveys:admin_survey_list")


@login_required
@user_passes_test(is_admin)
@require_POST
def admin_survey_delete(request, pk):
    """Delete a survey."""
    survey = get_object_or_404(Survey, pk=pk)
    title = survey.title
    survey.delete()
    messages.success(request, f'Survey "{title}" deleted.')
    return redirect("surveys:admin_survey_list")
