
from django import forms
from django.core.files.uploadedfile import UploadedFile

from .models import Prona, Perdorues


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    widget = MultipleImageInput

    def clean(self, data, initial=None):
        if not data:
            return []

        if not isinstance(data, (list, tuple)):
            data = [data]

        if len(data) > 8:
            raise forms.ValidationError(
                "Mund të ngarkoni maksimumi 8 fotografi shtesë."
            )

        pastro_foton = super().clean
        fotot = []

        for foto in data:
            if foto.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Secila fotografi duhet të jetë maksimumi 5 MB."
                )

            foto = pastro_foton(foto, initial)

            if foto.image.format not in ("JPEG", "PNG", "WEBP"):
                raise forms.ValidationError(
                    "Lejohen vetëm fotografitë JPG, PNG dhe WEBP."
                )

            fotot.append(foto)

        return fotot


class PronaForm(forms.ModelForm):
    fotot_shtese = MultipleImageField(
        required=False,
        label="Fotografitë shtesë",
        widget=MultipleImageInput(
            attrs={
                "class": "add-property-file",
                "accept": "image/jpeg,image/png,image/webp",
            }
        ),
        help_text="Mund të zgjidhni deri në 8 fotografi shtesë.",
    )

    class Meta:
        model = Prona

        fields = [
            "lloji",
            "qyteti",
            "cmimi",
            "siperfaqja",
            "status",
            "foto",
        ]

        labels = {
            "status": "Statusi i pronës",
            "foto": "Fotografia kryesore",
        }

        widgets = {
            "lloji": forms.Select(
                attrs={
                    "class": "add-property-input",
                }
            ),
            "qyteti": forms.TextInput(
                attrs={
                    "class": "add-property-input",
                    "placeholder": "P.sh. Prizren",
                }
            ),
            "cmimi": forms.NumberInput(
                attrs={
                    "class": "add-property-input",
                    "placeholder": "P.sh. 85000",
                    "min": "0.01",
                    "step": "0.01",
                }
            ),
            "siperfaqja": forms.NumberInput(
                attrs={
                    "class": "add-property-input",
                    "placeholder": "P.sh. 120",
                    "min": "0.01",
                    "step": "0.01",
                }
            ),
            "status": forms.Select(
                attrs={
                    "class": "add-property-input",
                }
            ),
            "foto": forms.ClearableFileInput(
                attrs={
                    "class": "add-property-file",
                    "accept": "image/jpeg,image/png,image/webp",
                }
            ),
        }

    def clean_qyteti(self):
        qyteti = " ".join(
            self.cleaned_data["qyteti"].split()
        )

        if len(qyteti) < 2:
            raise forms.ValidationError(
                "Shkruaj emrin e saktë të qytetit."
            )

        if not all(
            karakteri.isalpha() or karakteri in " -'’"
            for karakteri in qyteti
        ) or not any(
            karakteri.isalpha() for karakteri in qyteti
        ):
            raise forms.ValidationError(
                "Emri i qytetit duhet të përmbajë shkronja."
            )

        return qyteti

    def clean_cmimi(self):
        cmimi = self.cleaned_data["cmimi"]

        if cmimi <= 0:
            raise forms.ValidationError(
                "Çmimi duhet të jetë më i madh se zero."
            )

        return cmimi

    def clean_siperfaqja(self):
        siperfaqja = self.cleaned_data["siperfaqja"]

        if siperfaqja <= 0:
            raise forms.ValidationError(
                "Sipërfaqja duhet të jetë më e madhe se zero."
            )

        return siperfaqja

    def clean_foto(self):
        foto = self.cleaned_data.get("foto")

        if isinstance(foto, UploadedFile):
            if foto.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Fotografia nuk duhet të jetë më e madhe se 5 MB."
                )

            if foto.image.format not in ("JPEG", "PNG", "WEBP"):
                raise forms.ValidationError(
                    "Lejohen vetëm fotografitë JPG, PNG dhe WEBP."
                )

        return foto

    def clean_fotot_shtese(self):
        fotot = self.cleaned_data.get("fotot_shtese") or []

        for foto in fotot:
            if foto.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Secila fotografi duhet të jetë maksimumi 5 MB."
                )

        ids_per_largim = []

        if self.is_bound:
            if hasattr(self.data, "getlist"):
                ids_per_largim = self.data.getlist("hiq_fotot")
            else:
                ids_per_largim = self.data.get("hiq_fotot", [])

                if not isinstance(ids_per_largim, (list, tuple)):
                    ids_per_largim = [ids_per_largim]

        try:
            ids = {int(vlera) for vlera in ids_per_largim}
        except (ValueError, TypeError):
            raise forms.ValidationError(
                "Përzgjedhja e fotografive për largim është e pavlefshme."
            )

        if len(ids) != len(ids_per_largim):
            raise forms.ValidationError(
                "Përzgjedhja e fotografive për largim është e pavlefshme."
            )

        numri_ekzistues = 0
        numri_per_largim = 0

        if self.instance.pk:
            numri_ekzistues = self.instance.fotot.count()

            numri_per_largim = self.instance.fotot.filter(
                pk__in=ids
            ).count()

        if numri_per_largim != len(ids):
            raise forms.ValidationError(
                "Një ose më shumë fotografi nuk i përkasin kësaj prone."
            )

        numri_perfundimtar = (
            numri_ekzistues
            - numri_per_largim
            + len(fotot)
        )

        if numri_perfundimtar > 8:
            raise forms.ValidationError(
                "Prona mund të ketë maksimumi 8 fotografi shtesë. "
                "Largo disa fotografi ekzistuese ose zgjidh më pak të reja."
            )

        return fotot


class PronaAdministratoriForm(PronaForm):
    class Meta(PronaForm.Meta):
        fields = [
            "lloji",
            "qyteti",
            "cmimi",
            "siperfaqja",
            "status",
            "foto",
            "agjent",
        ]

        labels = {
            **PronaForm.Meta.labels,
            "agjent": "Përgjegjësi i pronës",
        }

        widgets = {
            **PronaForm.Meta.widgets,
            "agjent": forms.Select(
                attrs={
                    "class": "add-property-input",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["agjent"].queryset = (
            Perdorues.objects.filter(
                is_active=True,
                roli__in=["administrator", "agjent"]
            ).order_by("username")
        )

        self.fields["agjent"].label_from_instance = (
            lambda p: (p.emri or "").strip()
            or p.get_full_name().strip()
            or p.username
        )

        self.fields["agjent"].empty_label = (
            "Zgjidh përgjegjësin e pronës"
        )
        self.fields["agjent"].label_from_instance = (
            lambda p: p.emri or p.get_full_name() or p.username
        )