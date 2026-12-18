def survey_roles(request):
    """Expose survey-admin role flag to all templates."""
    is_survey_admin = (
        request.user.is_authenticated
        and request.user.groups.filter(name__iexact="admin").exists()
    )
    return {"is_survey_admin": is_survey_admin}
