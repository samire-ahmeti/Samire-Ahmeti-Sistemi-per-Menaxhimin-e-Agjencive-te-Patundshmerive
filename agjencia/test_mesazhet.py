from django.test import TestCase
from django.urls import reverse

from .models import MesazhKontakti, Perdorues


class MesazhetKontaktitTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = Perdorues.objects.create_user(
            username="admin_mesazhet", email="admin_mesazhet@example.com",
            roli="administrator", emri="Administrator", is_active=True,
        )
        cls.agjent = Perdorues.objects.create_user(
            username="agjent_mesazhet", email="agjent_mesazhet@example.com",
            roli="agjent", emri="Agjent", is_active=True,
        )
        cls.mesazhi = MesazhKontakti.objects.create(
            emri="Vizitor Test", email="vizitor@example.com",
            subjekti="Mesazh testues", mesazhi="Permbajtja testuese",
            lexuar=False,
        )

    def test_administratori_lexon_mesazhet(self):
        self.client.force_login(self.admin)
        r = self.client.get(reverse("mesazhet"))
        self.assertContains(r, "Permbajtja testuese")

    def test_administratori_shenon_si_te_lexuar(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse("mesazhet"), {"mesazh_id": self.mesazhi.pk})
        self.assertRedirects(r, reverse("mesazhet"))
        self.mesazhi.refresh_from_db()
        self.assertTrue(self.mesazhi.lexuar)

    def test_agjenti_nuk_ka_qasje(self):
        self.client.force_login(self.agjent)
        self.assertEqual(self.client.get(reverse("mesazhet")).status_code, 403)
        self.assertEqual(self.client.post(reverse("mesazhet"), {"mesazh_id": self.mesazhi.pk}).status_code, 403)
        self.mesazhi.refresh_from_db()
        self.assertFalse(self.mesazhi.lexuar)

    def test_vizitori_nuk_ka_qasje(self):
        self.assertRedirects(self.client.get(reverse("mesazhet")), "/hyrja/?next=/mesazhet/", fetch_redirect_response=False)

    def test_id_i_pavlefshem(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(reverse("mesazhet"), {"mesazh_id": "abc"}).status_code, 400)

    def test_navigimi_mesazhet_ne_faqet_e_administratorit(self):
        self.client.force_login(self.admin)
        lidhja = 'href="' + reverse("mesazhet") + '"'
        for emri in (
            "paneli", "klientet", "kerkesat", "vizitat",
            "menaxho_perdoruesit", "shto_prone", "shto_klient",
            "shto_kerkese", "shto_vizite", "mesazhet",
        ):
            with self.subTest(faqja=emri):
                self.assertContains(self.client.get(reverse(emri)), lidhja)

    def test_navigimi_mesazhet_fshehur_per_agjentin(self):
        self.client.force_login(self.agjent)
        lidhja = 'href="' + reverse("mesazhet") + '"'
        for emri in ("paneli", "klientet", "kerkesat", "vizitat", "shto_prone"):
            with self.subTest(faqja=emri):
                self.assertNotContains(self.client.get(reverse(emri)), lidhja)

    def _objektet_per_navigimin(self):
        from datetime import timedelta
        from django.utils import timezone
        from .models import Prona, Klienti, Kerkesa, Vizita

        prona = Prona.objects.create(
            agjent=self.agjent, lloji="banese", qyteti="Prizren",
            cmimi=85000, siperfaqja=85, status="e_lire",
        )
        klienti = Klienti.objects.create(emri="Klient Navigimi", kontakti="049123456")
        kerkesa = Kerkesa.objects.create(prona=prona, klienti=klienti)
        vizita = Vizita.objects.create(
            prona=prona, klienti=klienti,
            data_vizites=timezone.now() + timedelta(days=2),
        )
        return prona, klienti, kerkesa, vizita

    def test_mesazhet_ne_ndryshim_fshirje_dhe_faqet_e_tjera(self):
        prona, klienti, kerkesa, vizita = self._objektet_per_navigimin()
        self.client.force_login(self.admin)
        lidhja = 'href="' + reverse("mesazhet") + '"'
        faqet = [("pronat", []), ("detajet_prones", [prona.pk]),
                 ("krijo_administrator", [])]
        for emri, obj in (("prone", prona), ("klient", klienti),
                          ("kerkese", kerkesa), ("vizite", vizita)):
            faqet.extend([(f"ndrysho_{emri}", [obj.pk]),
                          (f"fshi_{emri}", [obj.pk])])
        for emri, args in faqet:
            with self.subTest(faqja=emri):
                r = self.client.get(reverse(emri, args=args), follow=True)
                self.assertContains(r, lidhja)

    def test_mesazhet_fshehur_ne_ndryshim_dhe_fshirje_per_agjentin(self):
        prona, klienti, kerkesa, vizita = self._objektet_per_navigimin()
        self.client.force_login(self.agjent)
        lidhja = 'href="' + reverse("mesazhet") + '"'
        faqet = [("pronat", []), ("detajet_prones", [prona.pk])]
        for emri, obj in (("prone", prona), ("kerkese", kerkesa), ("vizite", vizita)):
            faqet.extend([(f"ndrysho_{emri}", [obj.pk]),
                          (f"fshi_{emri}", [obj.pk])])
        for emri, args in faqet:
            with self.subTest(faqja=emri):
                r = self.client.get(reverse(emri, args=args), follow=True)
                self.assertNotContains(r, lidhja)

