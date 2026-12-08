
from decimal import Decimal, InvalidOperation

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from rest_framework import viewsets
from rest_framework.exceptions import APIException
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions

from .models import Prona, FotoProne, Klienti, Kerkesa, Vizita
from .forms import PronaForm, PronaAdministratoriForm
from .serializers import (
    PronaSerializer,
    KlientiSerializer,
    KerkesaSerializer,
    VizitaSerializer,
)


def pronat_e_perdoruesit(perdoruesi):
    if perdoruesi.is_superuser or perdoruesi.roli == "administrator":
        return Prona.objects.all()

    if perdoruesi.roli == "agjent":
        return Prona.objects.filter(agjent=perdoruesi)

    raise PermissionDenied


def klientet_e_perdoruesit(perdoruesi):
    if perdoruesi.is_superuser or perdoruesi.roli == "administrator":
        return Klienti.objects.all()

    if perdoruesi.roli == "agjent":
        return Klienti.objects.filter(
            Q(kerkesat__prona__agjent=perdoruesi)
            | Q(vizitat__prona__agjent=perdoruesi)
        ).distinct()

    raise PermissionDenied


class LejetEModeleve(DjangoModelPermissions):
    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": ["%(app_label)s.view_%(model_name)s"],
    }


class KonfliktFshirjeje(APIException):
    status_code = 409
    default_detail = (
        "Ky objekt nuk mund të fshihet sepse "
        "ka të dhëna të lidhura me të."
    )
    default_code = "protected_object"


class MbrojtjaEFshirjes:

    def perform_destroy(self, instance):
        try:
            with transaction.atomic():
                super().perform_destroy(instance)

        except ProtectedError:
            raise KonfliktFshirjeje()


class PronaViewSet(
    MbrojtjaEFshirjes,
    viewsets.ModelViewSet
):
    queryset = Prona.objects.all()
    serializer_class = PronaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return pronat_e_perdoruesit(
            self.request.user
        )

    def perform_create(self, serializer):
        perdoruesi = self.request.user

        if not (
            perdoruesi.is_superuser
            or perdoruesi.roli in ["administrator", "agjent"]
        ):
            raise PermissionDenied

        serializer.save(agjent=perdoruesi)

    def perform_update(self, serializer):
        perdoruesi = self.request.user

        if (
            perdoruesi.is_superuser
            or perdoruesi.roli == "administrator"
        ):
            serializer.save()

        elif perdoruesi.roli == "agjent":
            serializer.save(agjent=perdoruesi)

        else:
            raise PermissionDenied


class KlientiViewSet(
    MbrojtjaEFshirjes,
    viewsets.ModelViewSet
):
    queryset = Klienti.objects.all()
    serializer_class = KlientiSerializer
    permission_classes = [LejetEModeleve]

    def get_queryset(self):
        return klientet_e_perdoruesit(
            self.request.user
        )


    def check_permissions(self, request):
        super().check_permissions(request)

        if request.method not in ("GET", "HEAD", "OPTIONS"):
            perdoruesi = request.user

            if not (
                perdoruesi.is_superuser
                or perdoruesi.roli == "administrator"
            ):
                raise PermissionDenied



class PronaLidhurViewSet(viewsets.ModelViewSet):
    permission_classes = [LejetEModeleve]

    def get_queryset(self):
        pronat = pronat_e_perdoruesit(
            self.request.user
        )

        return super().get_queryset().filter(
            prona__in=pronat
        )


class KerkesaViewSet(PronaLidhurViewSet):
    queryset = Kerkesa.objects.all()
    serializer_class = KerkesaSerializer


class VizitaViewSet(PronaLidhurViewSet):
    queryset = Vizita.objects.all()
    serializer_class = VizitaSerializer


def pronat_page(request):
    qyteti = request.GET.get("qyteti", "").strip()
    lloji = request.GET.get("lloji", "").strip()
    cmimi_min = request.GET.get("cmimi_min", "").strip()
    cmimi_max = request.GET.get("cmimi_max", "").strip()

    pronat = Prona.objects.all()
    gabim_cmimi = ""

    if qyteti:
        from unicodedata import normalize, combining

        def normalizo_qytetin(vlera):
            return "".join(
                shkronja
                for shkronja in normalize(
                    "NFD", " ".join(vlera.split()).casefold()
                )
                if not combining(shkronja)
            )

        kerkimi = normalizo_qytetin(qyteti)

        qytetet = pronat.order_by().values_list(
            "qyteti", flat=True
        ).distinct()

        qytetet_e_gjetura = [
            emri for emri in qytetet
            if kerkimi in normalizo_qytetin(emri)
        ]

        pronat = pronat.filter(
            qyteti__in=qytetet_e_gjetura
        )

    if lloji:
        pronat = pronat.filter(
            lloji__iexact=lloji
        )

    minimumi = None
    maksimumi = None

    try:
        if cmimi_min:
            minimumi = Decimal(
                cmimi_min.replace(",", ".")
            )

        if cmimi_max:
            maksimumi = Decimal(
                cmimi_max.replace(",", ".")
            )

        kufiri = Decimal("9999999999.99")

        for cmimi in (minimumi, maksimumi):
            if cmimi is not None:
                if (
                    not cmimi.is_finite()
                    or cmimi < 0
                    or cmimi > kufiri
                ):
                    raise ValueError

        if (
            minimumi is not None
            and maksimumi is not None
            and minimumi > maksimumi
        ):
            gabim_cmimi = (
                "Çmimi minimal nuk mund të jetë më i madh "
                "se çmimi maksimal."
            )

        else:
            if minimumi is not None:
                pronat = pronat.filter(
                    cmimi__gte=minimumi
                )

            if maksimumi is not None:
                pronat = pronat.filter(
                    cmimi__lte=maksimumi
                )

    except (InvalidOperation, ValueError):
        gabim_cmimi = (
            "Shkruaj çmime të vlefshme, më të mëdha "
            "ose të barabarta me zero."
        )

    pronat = pronat.order_by("-id")

    context = {
        "pronat": pronat,
        "qyteti": qyteti,
        "lloji": lloji,
        "cmimi_min": cmimi_min,
        "cmimi_max": cmimi_max,
        "gabim_cmimi": gabim_cmimi,
    }

    return render(
        request,
        "agjencia/pronat.html",
        context
    )


def detajet_prones(request, prona_id):
    prona = get_object_or_404(
        Prona,
        id=prona_id
    )

    return render(
        request,
        "agjencia/detajet_prones.html",
        {"prona": prona}
    )


@login_required(login_url="/hyrja/")
def paneli_page(request):
    perdoruesi = request.user

    eshte_administrator = (
        perdoruesi.is_superuser
        or perdoruesi.roli == "administrator"
    )

    eshte_agjent = perdoruesi.roli == "agjent"

    if not eshte_administrator and not eshte_agjent:
        raise PermissionDenied

    pronat = pronat_e_perdoruesit(perdoruesi)

    if eshte_administrator:
        numri_klienteve = Klienti.objects.count()
        numri_vizitave = Vizita.objects.count()

        kerkesat = Kerkesa.objects.all()

    else:
        vizitat = Vizita.objects.filter(
            prona__agjent=perdoruesi
        )

        numri_vizitave = vizitat.count()

        kerkesat = Kerkesa.objects.filter(
            prona__agjent=perdoruesi
        )

        numri_klienteve = Klienti.objects.filter(
            Q(kerkesat__prona__agjent=perdoruesi)
            | Q(vizitat__prona__agjent=perdoruesi)
        ).distinct().count()

    context = {
        "numri_pronave": pronat.count(),
        "numri_klienteve": numri_klienteve,
        "numri_vizitave": numri_vizitave,
        "numri_kerkesave": kerkesat.count(),
        "pronat_e_fundit": pronat.select_related(
            "agjent"
        ).order_by("-id")[:4],
        "kerkesat_e_fundit": kerkesat.select_related(
            "klienti",
            "prona"
        ).order_by("-id")[:5],
    }

    return render(
        request,
        "agjencia/paneli.html",
        context
    )


def hyrja_page(request):
    if request.user.is_authenticated:
        if (
            request.user.is_superuser
            or request.user.roli in [
                "administrator", "agjent"
            ]
        ):
            return redirect("paneli")

    context = {
        "next": (
            request.GET.get("next", "")
            if request.method == "GET"
            else request.POST.get("next", "")
        )
    }

    if request.method == "POST":
        username = request.POST.get(
            "username", ""
        ).strip()

        password = request.POST.get(
            "password", ""
        )

        perdoruesi = authenticate(
            request,
            username=username,
            password=password
        )

        if perdoruesi is not None:
            lejohet_hyrja = (
                perdoruesi.is_superuser
                or perdoruesi.roli in [
                    "administrator", "agjent"
                ]
            )

            if lejohet_hyrja:
                login(request, perdoruesi)

                destinacioni = context["next"]

                if destinacioni and url_has_allowed_host_and_scheme(
                    url=destinacioni,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure()
                ):
                    return redirect(destinacioni)

                return redirect("paneli")

        context["gabimi"] = (
            "Emri i përdoruesit ose fjalëkalimi është i pasaktë, "
            "ose nuk keni leje për të hyrë në sistem."
        )

        context["emri_perdoruesit"] = username

    return render(
        request,
        "agjencia/hyrja.html",
        context
    )


@login_required(login_url="/hyrja/")
@require_POST
def dalja_page(request):
    logout(request)

    return redirect("hyrja")


@login_required(login_url="/hyrja/")
def shto_prone_page(request):
    perdoruesi = request.user

    administratori = (
        perdoruesi.is_superuser
        or perdoruesi.roli == "administrator"
    )

    agjenti = perdoruesi.roli == "agjent"

    if not administratori and not agjenti:
        raise PermissionDenied

    if administratori:
        formulari = PronaAdministratoriForm

    else:
        formulari = PronaForm

    if request.method == "POST":
        form = formulari(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            with transaction.atomic():
                prona = form.save(commit=False)

                if not administratori:
                    prona.agjent = perdoruesi

                prona.save()
                form.save_m2m()

                fotot_shtese = form.cleaned_data.get(
                    "fotot_shtese",
                    []
                )

                for renditja, foto in enumerate(
                    fotot_shtese,
                    start=1
                ):
                    FotoProne.objects.create(
                        prona=prona,
                        foto=foto,
                        renditja=renditja
                    )

            return redirect(
                "detajet_prones",
                prona_id=prona.id
            )

    else:
        form = formulari()

    return render(
        request,
        "agjencia/shto_prone.html",
        {
            "form": form,
            "administratorai": administratori,
        }
    )
