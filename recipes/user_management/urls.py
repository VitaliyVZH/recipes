
from django.urls import path

from .views import UsersListView, UserDetailView, UserStatsView

app_name = "user_management"

urlpatterns = [
    path('users/', UsersListView.as_view(), name='users_list'),
    path('users/<int:pk>/', UserDetailView.as_view(), name='user_detail'),
    path('users/stats/', UserStatsView.as_view(), name='user_stats'),
]


