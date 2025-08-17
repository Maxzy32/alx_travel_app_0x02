# listings/views.py
import requests
from django.conf import settings
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Listing, Booking, Payment
from .serializers import ListingSerializer, BookingSerializer

CHAPA_URL = "https://api.chapa.co/v1/transaction/initialize"
VERIFY_URL = "https://api.chapa.co/v1/transaction/verify/"

headers = {
    "Authorization": f"Bearer {settings.CHAPA_SECRET_KEY}"
}

@api_view(["POST"])
def initiate_payment(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id)   # ✅ fixed
        amount = request.data.get("amount")

        tx_ref = f"tx-{booking_id}-{booking.id}"

        data = {
            "amount": str(amount),
            "currency": "ETB",
            "email": request.data.get("email"),
            "first_name": request.data.get("first_name"),
            "last_name": request.data.get("last_name"),
            "tx_ref": tx_ref,
            "callback_url": f"http://localhost:8000/api/payment/verify/{tx_ref}/",
            "return_url": "http://localhost:3000/payment-success",
        }

        response = requests.post(CHAPA_URL, json=data, headers=headers)
        res_data = response.json()

        if res_data.get("status") == "success":
            Payment.objects.create(
                booking=booking,
                amount=amount,
                transaction_id=tx_ref,
                status="Pending"
            )
            return Response({"checkout_url": res_data["data"]["checkout_url"]})
        else:
            return Response({"error": res_data.get("message", "Failed to initiate payment")}, status=400)

    except Booking.DoesNotExist:
        return Response({"error": "Booking not found"}, status=404)


@api_view(["GET"])
def verify_payment(request, tx_ref):
    try:
        response = requests.get(f"{VERIFY_URL}{tx_ref}", headers=headers)
        res_data = response.json()

        try:
            payment = Payment.objects.get(transaction_id=tx_ref)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=404)

        if res_data.get("status") == "success" and res_data["data"]["status"] == "success":
            payment.status = "Completed"
        else:
            payment.status = "Failed"

        payment.save()
        return Response({"message": f"Payment {payment.status}"})

    except Exception as e:
        return Response({"error": str(e)}, status=500)


class ListingViewSet(viewsets.ModelViewSet):
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
