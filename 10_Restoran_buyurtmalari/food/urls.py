from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("dishes", views.DishViewSet)
router.register("orders", views.OrderViewSet)
router.register("categories", views.CategoryViewSet)

urlpatterns = router.urls
