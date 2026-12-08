from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .models import MesazhKontakti


@login_required(login_url="/hyrja/")
@require_http_methods(["GET", "POST"])
def mesazhet_page(request):
    if not (request.user.is_superuser or request.user.roli == "administrator"):
        raise PermissionDenied

    if request.method == "POST":
        try:
            mesazh_id = int(request.POST.get("mesazh_id", ""))
        except (ValueError, TypeError):
            return HttpResponseBadRequest("Identifikues i pavlefshem.")
        if not 0 < mesazh_id <= 2147483647:
            return HttpResponseBadRequest("Identifikues i pavlefshem.")
        mesazhi = get_object_or_404(MesazhKontakti, pk=mesazh_id)
        mesazhi.lexuar = True
        mesazhi.save(update_fields=["lexuar"])
        return redirect("mesazhet")

    queryset = MesazhKontakti.objects.order_by("-data_dergimit", "-pk")
    faqja = Paginator(queryset, 25).get_page(request.GET.get("page"))
    return render(request, "agjencia/mesazhet.html", {"faqja": faqja})
