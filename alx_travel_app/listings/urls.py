# alx_travel_app/urls.py
from django.contrib import admin
from django.urls import path, include
from rest_framework.schemas import get_schema_view
from drf_yasg.views import get_schema_view as swagger_schema_view
from drf_yasg import openapi
from .views import initiate_payment, verify_payment

schema_view = swagger_schema_view(
   openapi.Info(
      title="Travel App API",
      default_version='v1',
   ),
   public=True,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('listings.urls')),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
     path("payment/initiate/<int:booking_id>/", initiate_payment, name="initiate_payment"),
    path("payment/verify/<str:tx_ref>/", verify_payment, name="verify_payment"),
]
