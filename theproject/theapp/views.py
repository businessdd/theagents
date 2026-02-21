from django.http import JsonResponse
from django.shortcuts import redirect, render
from .models import *


def home(request):
    return render(request, "landingpage.html")


def space(request):
    return render(request, "space/space.html")


def register_brand(request):
    if request.method == "POST":
        BrandRegistration.objects.create(
            brand_name=request.POST.get("brandName"),
            email=request.POST.get("email"),
            website=request.POST.get("website"),
            what_you_sell=request.POST.get("whatYouSell"),
            why_interested=request.POST.get("whyInterested"),
        )
        return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)

def thank_you(request):
    return render(request, "thank_you.html")