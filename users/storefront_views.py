from django.contrib import messages
from django.shortcuts import render, redirect

from users.forms import RegistrationForm


def register(request):

    if request.user.is_authenticated:
        return redirect("storefront-home")

    if request.method == "POST":

        form = RegistrationForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Account created successfully. Please sign in.",
            )

            return redirect("storefront-login")

    else:
        form = RegistrationForm()

    return render(
        request,
        "users/register.html",
        {"form": form},
    )