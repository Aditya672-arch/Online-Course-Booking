from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
path('admin/', admin.site.urls)

admin.site.site_header = "CourseBook | Owner administration"
admin.site.site_title = "CourseBook administration"
admin.site.index_title = "Manage your learning centre"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/password/change/", auth_views.PasswordChangeView.as_view(), name="password_change"),
    path("accounts/password/done/", auth_views.PasswordChangeDoneView.as_view(), name="password_change_done"),
    path("", include("courses.urls")),
]
