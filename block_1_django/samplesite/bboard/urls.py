"""URL-адреса приложения bboard (главы 2, 9, 10, 15, 30)."""
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import api, views

urlpatterns = [
    # HTML-страницы
    path("", views.index, name="index"),
    path("add/", views.BbCreateView.as_view(), name="add"),
    path("rubrics/", views.rubrics, name="rubrics"),
    path("detail/<int:pk>/", views.BbDetailView.as_view(), name="detail"),
    path("<int:rubric_id>/", views.BbRubricBbsView.as_view(), name="rubric_bbs"),
    # REST API
    path("api/", api.ApiRootView.as_view(), name="api_root"),
    path("api/rubrics/", api.RubricListAPIView.as_view(), name="api_rubrics"),
    path("api/bbs/", api.BbListCreateAPIView.as_view(), name="api_bbs"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
