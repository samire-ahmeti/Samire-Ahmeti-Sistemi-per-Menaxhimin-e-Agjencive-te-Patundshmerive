
from datetime import timedelta

from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import (
    Perdorues,
    Prona,
    Klienti,
    Kerkesa,
    Vizita,
)


class SiguriaTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.administratori = Perdorues.objects.create_user(
            username="admin_siguria",
            password="TestAdmin2026!",
            emri="Administrator Test",
            roli="administrator"
        )

        cls.agjenti = Perdorues.objects.create_user(
            username="agjent_siguria",
            password="TestAgjent2026!",
            emri="Agjent Test",
            roli="agjent"
        )

        cls.agjenti_tjeter = Perdorues.objects.create_user(
            username="agjent_tjeter_siguria",
            password="TestAgjent2026!",
            emri="Agjent Tjeter",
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
            emri="Klienti i Agjentit",
            kontakti="049123456"
        )

        cls.klienti_tjeter = Klienti.objects.create(
            emri="Klienti i Agjentit Tjeter",
            kontakti="044123456"
        )

        cls.kerkesa = Kerkesa.objects.create(
            prona=cls.prona,
            klienti=cls.klienti
        )

        cls.kerkesa_tjeter = Kerkesa.objects.create(
            prona=cls.prona_tjeter,
            klienti=cls.klienti_tjeter
        )

        cls.vizita = Vizita.objects.create(
            prona=cls.prona,
            klienti=cls.klienti,
            data_vizites=timezone.now() + timedelta(days=3)
        )

        for perdoruesi in (
            cls.administratori,
            cls.agjenti
        ):
            for veprimi in (
                "view",
                "add",
                "change",
                "delete"
            ):
                leja = Permission.objects.get(
                    content_type__app_label="agjencia",
                    codename=f"{veprimi}_klienti"
                )

                perdoruesi.user_permissions.add(leja)

    def test_71_izolimi_i_listes_se_klienteve(self):
        for perdoruesi, ids in (
            (
                self.agjenti,
                {self.klienti.pk}
            ),
            (
                self.administratori,
                {
                    self.klienti.pk,
                    self.klienti_tjeter.pk
                }
            ),
        ):
            with self.subTest(
                perdoruesi=perdoruesi.username
            ):
                self.client.force_login(perdoruesi)

                pergjigjja = self.client.get(
                    reverse("klienti-list")
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    200
                )

                te_dhenat = pergjigjja.json()

                if isinstance(te_dhenat, dict):
                    te_dhenat = te_dhenat["results"]

                self.assertEqual(
                    {
                        klienti["id"]
                        for klienti in te_dhenat
                    },
                    ids
                )

    def test_72_leximi_i_klientit_te_tjetrit(self):
        self.client.force_login(self.agjenti)

        pergjigjja = self.client.get(
            reverse(
                "klienti-detail",
                args=[self.klienti_tjeter.pk]
            )
        )

        self.assertIn(
            pergjigjja.status_code,
            (403, 404)
        )

        pergjigjja = self.client.get(
            reverse(
                "klienti-detail",
                args=[self.klienti.pk]
            )
        )

        self.assertEqual(
            pergjigjja.status_code,
            200
        )

    def test_73_ndryshimi_i_klientit_te_tjetrit(self):
        self.client.force_login(self.agjenti)

        pergjigjja = self.client.patch(
            reverse(
                "klienti-detail",
                args=[self.klienti_tjeter.pk]
            ),
            {
                "emri": "Ndryshim i paautorizuar"
            },
            content_type="application/json"
        )

        self.assertIn(
            pergjigjja.status_code,
            (403, 404)
        )

        self.klienti_tjeter.refresh_from_db()

        self.assertEqual(
            self.klienti_tjeter.emri,
            "Klienti i Agjentit Tjeter"
        )

    def test_74_fshirja_e_klientit_te_tjetrit(self):
        self.client.force_login(self.agjenti)

        self.client.raise_request_exception = False

        pergjigjja = self.client.delete(
            reverse(
                "klienti-detail",
                args=[self.klienti_tjeter.pk]
            )
        )

        self.assertIn(
            pergjigjja.status_code,
            (403, 404)
        )

        self.assertTrue(
            Klienti.objects.filter(
                pk=self.klienti_tjeter.pk
            ).exists()
        )

    def test_75_fshirja_e_objekteve_me_lidhje(self):
        self.client.force_login(
            self.administratori
        )

        self.client.raise_request_exception = False

        for modeli, objekti, endpoint in (
            (
                Prona,
                self.prona,
                "prona-detail"
            ),
            (
                Klienti,
                self.klienti,
                "klienti-detail"
            ),
        ):
            with self.subTest(
                modeli=modeli.__name__
            ):
                pergjigjja = self.client.delete(
                    reverse(
                        endpoint,
                        args=[objekti.pk]
                    )
                )

                self.assertIn(
                    pergjigjja.status_code,
                    (400, 409)
                )

                self.assertTrue(
                    modeli.objects.filter(
                        pk=objekti.pk
                    ).exists()
                )

        self.assertTrue(
            Kerkesa.objects.filter(
                pk=self.kerkesa.pk
            ).exists()
        )

        self.assertTrue(
            Vizita.objects.filter(
                pk=self.vizita.pk
            ).exists()
        )
