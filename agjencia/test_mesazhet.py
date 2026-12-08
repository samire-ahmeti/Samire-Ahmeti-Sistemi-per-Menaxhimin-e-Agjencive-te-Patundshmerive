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
