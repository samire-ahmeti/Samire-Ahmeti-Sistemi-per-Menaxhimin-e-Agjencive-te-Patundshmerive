
from datetime import timedelta

from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Perdorues, Prona, Klienti, Kerkesa, Vizita


class PrivatesiaTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.agjenti = Perdorues.objects.create_user(
            username="agjent_privatesia",
            password="TestAgjent2026!",
            emri="Agjenti Test",
            roli="agjent"
        )

        cls.agjenti_tjeter = Perdorues.objects.create_user(
            username="agjent_tjeter_privatesia",
            password="TestAgjent2026!",
            emri="Agjenti Tjeter",
            roli="agjent"
        )

        cls.prona = Prona.objects.create(
            agjent=cls.agjenti,
            lloji="banese",
            qyteti="Prizren",
            cmimi=85000,
            siperfaqja=85,
            status="e_lire"
        )

        cls.prona_tjeter = Prona.objects.create(
            agjent=cls.agjenti_tjeter,
            lloji="shtepi",
            qyteti="Prishtine",
            cmimi=150000,
            siperfaqja=200,
            status="e_lire"
        )

        cls.klienti = Klienti.objects.create(
            emri="Klienti Im",
            kontakti="049123456"
        )

        cls.klienti_tjeter = Klienti.objects.create(
            emri="Klienti i Agjentit Tjeter",
            kontakti="044123456"
        )

        cls.data = (
            timezone.localtime() + timedelta(days=3)
        ).replace(second=0, microsecond=0)

        cls.kerkesa = Kerkesa.objects.create(
            prona=cls.prona,
            klienti=cls.klienti
        )

        Kerkesa.objects.create(
            prona=cls.prona_tjeter,
            klienti=cls.klienti_tjeter
        )

        cls.vizita = Vizita.objects.create(
            prona=cls.prona,
            klienti=cls.klienti,
            data_vizites=cls.data
        )

        Vizita.objects.create(
            prona=cls.prona_tjeter,
            klienti=cls.klienti_tjeter,
            data_vizites=cls.data
        )

        for modeli in ("kerkesa", "vizita"):
            for veprimi in (
                "view", "add", "change", "delete"
            ):
                cls.agjenti.user_permissions.add(
                    Permission.objects.get(
                        content_type__app_label="agjencia",
                        codename=f"{veprimi}_{modeli}"
                    )
                )

    def setUp(self):
        self.client.force_login(self.agjenti)

    def te_dhenat(self, vizite=False, api=False):
        te_dhenat = {
            "prona": self.prona.pk,
            "klienti": self.klienti_tjeter.pk
        }

        if vizite:
            data = self.data + timedelta(days=1)

            te_dhenat["data_vizites"] = (
                data.isoformat()
                if api
                else data.strftime("%Y-%m-%dT%H:%M")
            )

        return te_dhenat

    def test_76_privatesia_e_formulareve(self):
        adresat = [
            reverse("shto_kerkese"),
            reverse("shto_vizite"),
            reverse(
                "ndrysho_kerkese",
                args=[self.kerkesa.pk]
            ),
            reverse(
                "ndrysho_vizite",
                args=[self.vizita.pk]
            ),
        ]

        for adresa in adresat:
            with self.subTest(adresa=adresa):
                pergjigjja = self.client.get(adresa)

                self.assertEqual(
                    pergjigjja.status_code,
                    200
                )

                klientet = (
                    pergjigjja.context["form"]
                    .fields["klienti"]
                    .queryset
                )

                self.assertIn(
                    self.klienti,
                    klientet
                )

                self.assertNotIn(
                    self.klienti_tjeter,
                    klientet
                )

    def test_77_krijimi_me_klient_te_paautorizuar(self):
        for modeli, emri, vizite in (
            (Kerkesa, "shto_kerkese", False),
            (Vizita, "shto_vizite", True)
        ):
            with self.subTest(moduli=emri):
                numri_para = modeli.objects.count()

                pergjigjja = self.client.post(
                    reverse(emri),
                    self.te_dhenat(vizite=vizite)
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    200
                )

                self.assertIn(
                    "klienti",
                    pergjigjja.context["form"].errors
                )

                self.assertEqual(
                    modeli.objects.count(),
                    numri_para
                )

                self.assertFalse(
                    modeli.objects.filter(
                        prona=self.prona,
                        klienti=self.klienti_tjeter
                    ).exists()
                )

    def test_78_ndryshimi_me_klient_te_paautorizuar(self):
        for objekti, emri, vizite in (
            (
                self.kerkesa,
                "ndrysho_kerkese",
                False
            ),
            (
                self.vizita,
                "ndrysho_vizite",
                True
            )
        ):
            with self.subTest(moduli=emri):
                pergjigjja = self.client.post(
                    reverse(
                        emri,
                        args=[objekti.pk]
                    ),
                    self.te_dhenat(vizite=vizite)
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    200
                )

                self.assertIn(
                    "klienti",
                    pergjigjja.context["form"].errors
                )

                objekti.refresh_from_db()

                self.assertEqual(
                    objekti.klienti_id,
                    self.klienti.pk
                )

    def test_79_privatesia_e_klienteve_ne_api(self):
        for modeli, objekti, emri, vizite in (
            (
                Kerkesa,
                self.kerkesa,
                "kerkesa",
                False
            ),
            (
                Vizita,
                self.vizita,
                "vizita",
                True
            )
        ):
            with self.subTest(
                moduli=emri,
                veprimi="krijimi"
            ):
                numri_para = modeli.objects.count()

                pergjigjja = self.client.post(
                    reverse(f"{emri}-list"),
                    self.te_dhenat(
                        vizite=vizite,
                        api=True
                    )
                )

                self.assertIn(
                    pergjigjja.status_code,
                    (400, 403, 404)
                )

                self.assertEqual(
                    modeli.objects.count(),
                    numri_para
                )

            with self.subTest(
                moduli=emri,
                veprimi="ndryshimi"
            ):
                pergjigjja = self.client.patch(
                    reverse(
                        f"{emri}-detail",
                        args=[objekti.pk]
                    ),
                    {
                        "klienti": self.klienti_tjeter.pk
                    },
                    content_type="application/json"
                )

                self.assertIn(
                    pergjigjja.status_code,
                    (400, 403, 404)
                )

                objekti.refresh_from_db()

                self.assertEqual(
                    objekti.klienti_id,
                    self.klienti.pk
                )
