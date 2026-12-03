
from django.utils import timezone
from rest_framework import serializers

from .models import Prona, Klienti, Kerkesa, Vizita

from .klienti_actions import klientet_e_perdoruesit


class PronaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prona
        fields = '__all__'
        read_only_fields = ['agjent']

    def validate_qyteti(self, value):
        qyteti = " ".join(value.split())

        if len(qyteti) < 2:
            raise serializers.ValidationError(
                "Shkruaj emrin e sakte te qytetit."
            )

        if not all(
            karakteri.isalpha() or karakteri in " -'’"
            for karakteri in qyteti
        ) or not any(
            karakteri.isalpha() for karakteri in qyteti
        ):
            raise serializers.ValidationError(
                "Emri i qytetit duhet te permbaje shkronja."
            )

        return qyteti

    def validate_cmimi(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Cmimi duhet te jete me i madh se zero."
            )

        return value

    def validate_siperfaqja(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Siperfaqja duhet te jete me e madhe se zero."
            )

        return value


class KlientiSerializer(serializers.ModelSerializer):
    class Meta:
        model = Klienti
        fields = '__all__'


class PronaLidhurSerializer(serializers.ModelSerializer):

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")

        if request is not None:
            perdoruesi = request.user

            if not perdoruesi.is_authenticated:
                fields["prona"].queryset = Prona.objects.none()

            elif (
                perdoruesi.is_superuser
                or perdoruesi.roli == "administrator"
            ):
                fields["prona"].queryset = Prona.objects.all()

            elif perdoruesi.roli == "agjent":
                fields["prona"].queryset = Prona.objects.filter(
                    agjent=perdoruesi
                )

            else:
                fields["prona"].queryset = Prona.objects.none()


        if request is not None and request.user.is_authenticated:
            fields["klienti"].queryset = (
                klientet_e_perdoruesit(request.user)
                .order_by("emri", "id")
            )
        else:
            fields["klienti"].queryset = Klienti.objects.none()

        return fields

    def vlera(self, attrs, fusha):
        return attrs.get(
            fusha,
            getattr(self.instance, fusha, None)
        )


class KerkesaSerializer(PronaLidhurSerializer):
    class Meta:
        model = Kerkesa
        fields = '__all__'

    def validate(self, attrs):
        attrs = super().validate(attrs)

        klienti = self.vlera(attrs, "klienti")
        prona = self.vlera(attrs, "prona")

        if klienti is not None and prona is not None:
            kerkesat = Kerkesa.objects.filter(
                klienti=klienti,
                prona=prona
            )

            if self.instance is not None:
                kerkesat = kerkesat.exclude(
                    pk=self.instance.pk
                )

            if kerkesat.exists():
                raise serializers.ValidationError(
                    "Ky klient ka tashme nje kerkese per kete prone."
                )

        return attrs


class VizitaSerializer(PronaLidhurSerializer):
    class Meta:
        model = Vizita
        fields = '__all__'

    def validate(self, attrs):
        attrs = super().validate(attrs)

        klienti = self.vlera(attrs, "klienti")
        prona = self.vlera(attrs, "prona")
        data = self.vlera(attrs, "data_vizites")

        if data is not None:
            if data < timezone.now() and (
                self.instance is None
                or data != self.instance.data_vizites
            ):
                raise serializers.ValidationError({
                    "data_vizites":
                        "Data e vizites nuk mund te jete ne te kaluaren."
                })

        if (
            klienti is not None
            and prona is not None
            and data is not None
        ):
            vizitat = Vizita.objects.filter(
                klienti=klienti,
                prona=prona,
                data_vizites=data
            )

            if self.instance is not None:
                vizitat = vizitat.exclude(
                    pk=self.instance.pk
                )

            if vizitat.exists():
                raise serializers.ValidationError(
                    "Ky klient ka tashme nje vizite per kete prone "
                    "ne kete date dhe ore."
                )

        return attrs
