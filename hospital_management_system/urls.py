from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


def home(request):
    return HttpResponse(
        """
        <html>
            <head><title>Hospital Management System</title></head>
            <body style="font-family: Arial, sans-serif; padding: 24px;">
                <h1>Hospital Management System API</h1>
                <p>The project is running. Use the links below:</p>
                <ul>
                    <li><a href="/admin/">Admin</a></li>
                    <li><a href="/api/auth/register/">Register</a></li>
                    <li><a href="/api/token/">Token</a></li>
                    <li><a href="/api/departments/">Departments API</a></li>
                    <li><a href="/api/doctors/">Doctors API</a></li>
                    <li><a href="/api/patients/">Patients API</a></li>
                    <li><a href="/api/appointments/">Appointments API</a></li>
                    <li><a href="/api/prescriptions/">Prescriptions API</a></li>
                    <li><a href="/api/medicines/">Medicines API</a></li>
                    <li><a href="/api/bills/">Bills API</a></li>
                </ul>
            </body>
        </html>
        """
    )

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("hospital.urls")),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
