from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'types', views.LeaveTypeViewSet)
router.register(r'requests', views.LeaveRequestViewSet)

urlpatterns = router.urls
