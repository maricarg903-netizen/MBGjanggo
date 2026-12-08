
from django.contrib import admin
from django.urls import include, path
from students import views

urlpatterns = [
    path('', views.home, name='dashboard'),
    path('admin/', admin.site.urls),
    path('students/', include('students.urls')),
]
