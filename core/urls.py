from django.urls import path

from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("awareness/", views.awareness_view, name="awareness"),
    path("analyzer/", views.analyzer_page_view, name="analyzer"),
    path("learning/", views.learning_list_view, name="learning_list"),
    path("learning/<slug:slug>/", views.learning_detail_view, name="learning_detail"),
    path("learning/<slug:slug>/complete/", views.learning_complete_view, name="learning_complete"),
    path("quiz/", views.quiz_view, name="quiz"),
    path("quiz/submit/", views.quiz_submit_view, name="quiz_submit"),
    path("quiz/result/<uuid:attempt_id>/", views.quiz_result_view, name="quiz_result"),
    path("quiz/result/<uuid:attempt_id>/certificate/", views.certificate_issue_view, name="certificate_issue"),
    path("certificate/<uuid:certificate_id>/download/", views.certificate_download_view, name="certificate_download"),
    path("certificate/verify/<str:certificate_code>/", views.certificate_verify_view, name="certificate_verify"),
    path("about/", views.about_view, name="about"),
    path("contact/", views.contact_view, name="contact"),
    path("privacy/", views.privacy_view, name="privacy"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    # JSON APIs
    path("api/analyze/", views.api_analyze_view, name="api_analyze"),
    path("api/analyses/<int:pk>/", views.api_delete_analysis_view, name="api_delete_analysis"),
    path("api/health/", views.api_health_view, name="api_health"),
]
