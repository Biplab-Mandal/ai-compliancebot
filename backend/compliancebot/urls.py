from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from documents.views import DocumentViewSet, query

router = DefaultRouter()
router.register(r"documents", DocumentViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/query/', query),
]
