
from datetime import datetime, timedelta
from io import BytesIO
from tempfile import TemporaryDirectory

from PIL import Image
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Perdorues, Prona, Klienti, Kerkesa, Vizita, FotoProne


class FunksionalitetetTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = Perdorues.objects.create_user(
            username="admin_shtese",
            password="TestAdmin2026!",
            emri="Administrator Test",
            email="admin@example.com",
            roli="administrator"
        )

        cls.agjent = Perdorues.objects.create_user(
            username="agjent_shtese",
            password="TestAgjent2026!",
            emri="Agjent Test",
            roli="agjent"
        )

        cls.tjeter = Perdorues.objects.create_user(
            username="agjent_tjeter_shtese",
            password="TestAgjent2026!",
            emri="Agjent Tjeter",
            roli="agjent"
        )

        cls.prona = Prona.objects.create(
            agjent=cls.agjent,
            lloji="banese",
            qyteti="Prizren",
            cmimi=85000,
            siperfaqja=85,
            status="e_lire"
        )

        cls.prona_tjeter = Prona.objects.create(
            agjent=cls.tjeter,
            lloji="shtepi",
            qyteti="Prishtine",
            cmimi=150000,
            siperfaqja=200,
            status="e_lire"
        )

        cls.klienti = Klienti.objects.create(
            emri="Klient Test",
            kontakti="049123456"
        )

        cls.klienti_tjeter = Klienti.objects.create(
            emri="Klient Tjeter",
            kontakti="044123456"
        )

    def setUp(self):
        dosja = TemporaryDirectory()
        self.addCleanup(dosja.cleanup)

        konfigurimi = override_settings(
            MEDIA_ROOT=dosja.name
        )

        konfigurimi.enable()
        self.addCleanup(konfigurimi.disable)

    def te_dhenat_regjistrimit(self):
        return {
            "username": "agjent_ri",
            "emri": "Agjent i Ri",
            "email": "agjent.ri@example.com",
            "password1": "Prove2026!Agjent",
            "password2": "Prove2026!Agjent",
        }

    def regjistro(self, te_dhenat):
        return self.client.post(
            reverse("regjistro_agjent"),
            te_dhenat,
            HTTP_X_REQUESTED_WITH="XMLHttpRequest"
        )

    def agjent_ne_pritje(self):
        return Perdorues.objects.create_user(
            username="agjent_pritje",
            password="Prove2026!Agjent",
            emri="Agjent ne Pritje",
            roli="agjent",
            is_active=False
        )

    def te_dhenat_prones(self, status="e_lire"):
        return {
            "lloji": "banese",
            "qyteti": "Prizren",
            "cmimi": "85000",
            "siperfaqja": "85",
            "status": status
        }

    def foto(self, emri):
        skedari = BytesIO()

        Image.new(
            "RGB", (40, 40), "white"
        ).save(skedari, format="PNG")

        return SimpleUploadedFile(
            emri,
            skedari.getvalue(),
            content_type="image/png"
        )

    def jep_leje(self, perdoruesi, modelet):
        for modeli in modelet:
            for veprimi in (
                "view", "add", "change", "delete"
            ):
                perdoruesi.user_permissions.add(
                    Permission.objects.get(
                        content_type__app_label="agjencia",
                        codename=f"{veprimi}_{modeli}"
                    )
                )

    def data_vizites(self):
        return (
            timezone.now() + timedelta(days=3)
        ).replace(second=0, microsecond=0)

    def lista_api(self, pergjigjja):
        self.assertEqual(pergjigjja.status_code, 200)

        te_dhenat = pergjigjja.json()

        return (
            te_dhenat["results"]
            if isinstance(te_dhenat, dict)
            else te_dhenat
        )

    def test_51_regjistrimi_i_agjentit(self):
        te_dhenat = self.te_dhenat_regjistrimit()

        pergjigjja = self.regjistro(te_dhenat)

        self.assertEqual(pergjigjja.status_code, 200)
        self.assertTrue(pergjigjja.json()["ok"])

        agjent = Perdorues.objects.get(
            username=te_dhenat["username"]
        )

        self.assertEqual(agjent.roli, "agjent")
        self.assertEqual(
            agjent.email,
            te_dhenat["email"]
        )

        self.assertFalse(agjent.is_active)
        self.assertFalse(agjent.is_staff)
        self.assertFalse(agjent.is_superuser)

        self.assertTrue(
            agjent.check_password(
                te_dhenat["password1"]
            )
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session
        )

    def test_52_regjistrimi_me_te_dhena_te_dyfishta(self):
        numri = Perdorues.objects.count()

        for fusha, vlera in (
            ("username", self.admin.username),
            ("email", self.admin.email)
        ):
            with self.subTest(fusha=fusha):
                te_dhenat = self.te_dhenat_regjistrimit()
                te_dhenat[fusha] = vlera

                pergjigjja = self.regjistro(te_dhenat)

                self.assertEqual(
                    pergjigjja.status_code, 400
                )

                self.assertFalse(
                    pergjigjja.json()["ok"]
                )

                self.assertEqual(
                    Perdorues.objects.count(),
                    numri
                )

    def test_53_agjenti_i_pamiratuar_nuk_hyn(self):
        agjent = self.agjent_ne_pritje()

        pergjigjja = self.client.post(
            reverse("hyrja"),
            {
                "username": agjent.username,
                "password": "Prove2026!Agjent"
            }
        )

        self.assertEqual(pergjigjja.status_code, 200)
        self.assertTrue(pergjigjja.context["gabimi"])

        self.assertNotIn(
            "_auth_user_id",
            self.client.session
        )

    def test_54_miratimi_i_agjentit(self):
        agjent = self.agjent_ne_pritje()

        self.client.force_login(self.admin)

        adresa = reverse(
            "mirato_agjentin",
            args=[agjent.pk]
        )

        self.assertEqual(
            self.client.get(adresa).status_code,
            405
        )

        self.assertRedirects(
            self.client.post(adresa),
            reverse("menaxho_perdoruesit"),
            fetch_redirect_response=False
        )

        agjent.refresh_from_db()

        self.assertTrue(agjent.is_active)
        self.assertFalse(agjent.is_staff)
        self.assertFalse(agjent.is_superuser)

        self.client.logout()

        pergjigjja = self.client.post(
            reverse("hyrja"),
            {
                "username": agjent.username,
                "password": "Prove2026!Agjent"
            }
        )

        self.assertRedirects(
            pergjigjja,
            reverse("paneli"),
            fetch_redirect_response=False
        )

        self.assertEqual(
            self.client.session["_auth_user_id"],
            str(agjent.pk)
        )

    def test_55_refuzimi_i_agjentit(self):
        agjent = self.agjent_ne_pritje()

        self.client.force_login(self.admin)

        pergjigjja = self.client.post(
            reverse(
                "refuzo_agjentin",
                args=[agjent.pk]
            )
        )

        self.assertRedirects(
            pergjigjja,
            reverse("menaxho_perdoruesit"),
            fetch_redirect_response=False
        )

        self.assertFalse(
            Perdorues.objects.filter(
                pk=agjent.pk
            ).exists()
        )

    def test_56_krijimi_i_administratorit(self):
        self.client.force_login(self.admin)

        te_dhenat = self.te_dhenat_regjistrimit()
        te_dhenat["username"] = "admin_i_ri"

        pergjigjja = self.client.post(
            reverse("krijo_administrator"),
            te_dhenat
        )

        self.assertRedirects(
            pergjigjja,
            reverse("menaxho_perdoruesit"),
            fetch_redirect_response=False
        )

        admin = Perdorues.objects.get(
            username="admin_i_ri"
        )

        self.assertEqual(admin.roli, "administrator")
        self.assertTrue(admin.is_active)
        self.assertFalse(admin.is_superuser)

        self.assertTrue(
            admin.check_password(
                te_dhenat["password1"]
            )
        )

    def test_57_mbrojtja_e_menaxhimit_te_perdoruesve(self):
        agjent = self.agjent_ne_pritje()

        self.client.force_login(self.admin)

        pergjigjja = self.client.get(
            reverse("menaxho_perdoruesit")
        )

        self.assertEqual(pergjigjja.status_code, 200)

        self.assertIn(
            agjent,
            pergjigjja.context["agjentet_ne_pritje"]
        )

        self.client.force_login(self.agjent)

        self.assertEqual(
            self.client.get(
                reverse("menaxho_perdoruesit")
            ).status_code,
            403
        )

        for emri in (
            "mirato_agjentin",
            "refuzo_agjentin"
        ):
            with self.subTest(veprimi=emri):
                self.assertEqual(
                    self.client.post(
                        reverse(emri, args=[agjent.pk])
                    ).status_code,
                    403
                )

        agjent.refresh_from_db()
        self.assertFalse(agjent.is_active)

    def test_58_ndryshimi_i_statusit_te_prones(self):
        self.client.force_login(self.agjent)

        for status in (
            "e_rezervuar",
            "e_shitur",
            "me_qira",
            "e_lire"
        ):
            with self.subTest(status=status):

                pergjigjja = self.client.post(
                    reverse(
                        "ndrysho_prone",
                        args=[self.prona.pk]
                    ),
                    self.te_dhenat_prones(status)
                )

                self.assertRedirects(
                    pergjigjja,
                    reverse(
                        "detajet_prones",
                        args=[self.prona.pk]
                    ),
                    fetch_redirect_response=False
                )

                self.prona.refresh_from_db()

                self.assertEqual(
                    self.prona.status,
                    status
                )

    def test_59_ruajtja_e_galerise(self):
        self.client.force_login(self.agjent)

        te_dhenat = self.te_dhenat_prones()

        te_dhenat["qyteti"] = "Peje"
        te_dhenat["foto"] = self.foto("kryesore.png")

        te_dhenat["fotot_shtese"] = [
            self.foto(f"foto_{i}.png")
            for i in range(4)
        ]

        pergjigjja = self.client.post(
            reverse("shto_prone"),
            te_dhenat
        )

        prona = Prona.objects.get(qyteti="Peje")

        self.assertRedirects(
            pergjigjja,
            reverse(
                "detajet_prones",
                args=[prona.pk]
            ),
            fetch_redirect_response=False
        )

        self.assertTrue(
            prona.foto.storage.exists(
                prona.foto.name
            )
        )

        self.assertEqual(
            list(
                prona.fotot.values_list(
                    "renditja",
                    flat=True
                )
            ),
            [1, 2, 3, 4]
        )

        for foto in prona.fotot.all():
            self.assertTrue(
                foto.foto.storage.exists(
                    foto.foto.name
                )
            )

    def test_60_largimi_i_fotografise(self):
        self.client.force_login(self.agjent)

        foto = FotoProne.objects.create(
            prona=self.prona,
            foto=self.foto("hiq.png"),
            renditja=1
        )

        mbetet = FotoProne.objects.create(
            prona=self.prona,
            foto=self.foto("mbetet.png"),
            renditja=2
        )

        storage = foto.foto.storage
        emri = foto.foto.name

        te_dhenat = self.te_dhenat_prones()
        te_dhenat["hiq_fotot"] = [foto.pk]

        with self.captureOnCommitCallbacks(execute=True):
            pergjigjja = self.client.post(
                reverse(
                    "ndrysho_prone",
                    args=[self.prona.pk]
                ),
                te_dhenat
            )

        self.assertRedirects(
            pergjigjja,
            reverse(
                "detajet_prones",
                args=[self.prona.pk]
            ),
            fetch_redirect_response=False
        )

        self.assertFalse(
            FotoProne.objects.filter(
                pk=foto.pk
            ).exists()
        )

        self.assertFalse(storage.exists(emri))

        self.assertTrue(
            FotoProne.objects.filter(
                pk=mbetet.pk
            ).exists()
        )

        self.assertTrue(
            mbetet.foto.storage.exists(
                mbetet.foto.name
            )
        )

    def test_61_mbrojtja_e_fotografive_te_tjetrit(self):
        self.client.force_login(self.agjent)

        foto = FotoProne.objects.create(
            prona=self.prona_tjeter,
            foto=self.foto("tjeter.png"),
            renditja=1
        )

        te_dhenat = self.te_dhenat_prones()
        te_dhenat["hiq_fotot"] = [foto.pk]

        pergjigjja = self.client.post(
            reverse(
                "ndrysho_prone",
                args=[self.prona.pk]
            ),
            te_dhenat
        )

        self.assertEqual(
            pergjigjja.status_code,
            200
        )

        self.assertIn(
            "fotot_shtese",
            pergjigjja.context["form"].errors
        )

        self.assertTrue(
            FotoProne.objects.filter(
                pk=foto.pk
            ).exists()
        )

        self.assertTrue(
            foto.foto.storage.exists(
                foto.foto.name
            )
        )

    def test_62_prona_me_lidhje_nuk_fshihet(self):
        self.client.force_login(self.admin)

        adresa = reverse(
            "fshi_prone",
            args=[self.prona.pk]
        )

        for modeli, shtese in (
            (Kerkesa, {}),
            (
                Vizita,
                {"data_vizites": self.data_vizites()}
            )
        ):
            with self.subTest(modeli=modeli.__name__):

                objekti = modeli.objects.create(
                    prona=self.prona,
                    klienti=self.klienti,
                    **shtese
                )

                self.assertRedirects(
                    self.client.post(adresa),
                    adresa,
                    fetch_redirect_response=False
                )

                self.assertTrue(
                    Prona.objects.filter(
                        pk=self.prona.pk
                    ).exists()
                )

                self.assertTrue(
                    modeli.objects.filter(
                        pk=objekti.pk
                    ).exists()
                )

                objekti.delete()

    def test_63_leximi_i_pronave_ne_api(self):
        for perdoruesi, ids in (
            (self.agjent, {self.prona.pk}),
            (
                self.admin,
                {self.prona.pk, self.prona_tjeter.pk}
            )
        ):
            with self.subTest(
                perdoruesi=perdoruesi.username
            ):
                self.client.force_login(perdoruesi)

                lista = self.lista_api(
                    self.client.get(
                        reverse("prona-list")
                    )
                )

                self.assertEqual(
                    {prona["id"] for prona in lista},
                    ids
                )

        self.client.force_login(self.agjent)

        self.assertEqual(
            self.client.get(
                reverse(
                    "prona-detail",
                    args=[self.prona_tjeter.pk]
                )
            ).status_code,
            404
        )

        self.assertEqual(
            self.client.get(
                reverse(
                    "prona-detail",
                    args=[self.prona.pk]
                )
            ).status_code,
            200
        )

    def test_64_validimi_i_cmimit_dhe_siperfaqes_ne_api(self):
        self.client.force_login(self.agjent)

        for fusha, vlera in (
            ("cmimi", "-1"),
            ("cmimi", "0"),
            ("siperfaqja", "0"),
            ("siperfaqja", "-1")
        ):
            with self.subTest(
                fusha=fusha,
                vlera=vlera
            ):
                te_dhenat = self.te_dhenat_prones()
                te_dhenat[fusha] = vlera

                pergjigjja = self.client.post(
                    reverse("prona-list"),
                    te_dhenat
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    400
                )

                self.assertIn(
                    fusha,
                    pergjigjja.json()
                )

        self.assertEqual(
            Prona.objects.count(),
            2
        )

    def test_65_izolimi_i_kerkesave_dhe_vizitave_ne_api(self):
        self.jep_leje(
            self.agjent,
            ("kerkesa", "vizita")
        )

        self.client.force_login(self.agjent)

        for modeli, emri, shtese in (
            (Kerkesa, "kerkesa", {}),
            (
                Vizita,
                "vizita",
                {"data_vizites": self.data_vizites()}
            )
        ):
            imja = modeli.objects.create(
                prona=self.prona,
                klienti=self.klienti,
                **shtese
            )

            tjetrit = modeli.objects.create(
                prona=self.prona_tjeter,
                klienti=self.klienti_tjeter,
                **shtese
            )

            adresa = reverse(
                f"{emri}-detail",
                args=[tjetrit.pk]
            )

            with self.subTest(
                moduli=emri,
                veprimi="lista"
            ):
                lista = self.lista_api(
                    self.client.get(
                        reverse(f"{emri}-list")
                    )
                )

                self.assertEqual(
                    {obj["id"] for obj in lista},
                    {imja.pk}
                )

            with self.subTest(
                moduli=emri,
                veprimi="leximi"
            ):
                self.assertIn(
                    self.client.get(adresa).status_code,
                    (403, 404)
                )

            with self.subTest(
                moduli=emri,
                veprimi="ndryshimi"
            ):
                pergjigjja = self.client.patch(
                    adresa,
                    {"klienti": self.klienti.pk},
                    content_type="application/json"
                )

                self.assertIn(
                    pergjigjja.status_code,
                    (403, 404)
                )

                tjetrit.refresh_from_db()

                self.assertEqual(
                    tjetrit.klienti_id,
                    self.klienti_tjeter.pk
                )

            with self.subTest(
                moduli=emri,
                veprimi="fshirja"
            ):
                self.assertIn(
                    self.client.delete(adresa).status_code,
                    (403, 404)
                )

                self.assertTrue(
                    modeli.objects.filter(
                        pk=tjetrit.pk
                    ).exists()
                )

    def test_66_ndalimi_i_transferimit_ne_prone_te_huaj(self):
        self.jep_leje(
            self.agjent,
            ("kerkesa", "vizita")
        )

        self.client.force_login(self.agjent)

        for modeli, emri, shtese in (
            (Kerkesa, "kerkesa", {}),
            (
                Vizita,
                "vizita",
                {"data_vizites": self.data_vizites()}
            )
        ):
            imja = modeli.objects.create(
                prona=self.prona,
                klienti=self.klienti,
                **shtese
            )

            te_dhenat = {
                "prona": self.prona_tjeter.pk,
                "klienti": self.klienti_tjeter.pk
            }

            if shtese:
                te_dhenat["data_vizites"] = (
                    shtese["data_vizites"].isoformat()
                )

            with self.subTest(
                moduli=emri,
                veprimi="krijimi"
            ):
                pergjigjja = self.client.post(
                    reverse(f"{emri}-list"),
                    te_dhenat
                )

                self.assertIn(
                    pergjigjja.status_code,
                    (400, 403, 404)
                )

                self.assertFalse(
                    modeli.objects.filter(
                        prona=self.prona_tjeter
                    ).exists()
                )

            with self.subTest(
                moduli=emri,
                veprimi="transferimi"
            ):
                pergjigjja = self.client.patch(
                    reverse(
                        f"{emri}-detail",
                        args=[imja.pk]
                    ),
                    {"prona": self.prona_tjeter.pk},
                    content_type="application/json"
                )

                self.assertIn(
                    pergjigjja.status_code,
                    (400, 403, 404)
                )

                imja.refresh_from_db()

                self.assertEqual(
                    imja.prona_id,
                    self.prona.pk
                )

    def test_67_crud_ne_api(self):
        self.jep_leje(
            self.admin,
            ("klienti", "kerkesa", "vizita")
        )

        self.client.force_login(self.admin)

        rastet = [
            (
                Prona,
                "prona",
                self.te_dhenat_prones(),
                {"status": "e_rezervuar"}
            ),
            (
                Klienti,
                "klienti",
                {
                    "emri": "Klient API",
                    "kontakti": "045000111"
                },
                {"emri": "Klient API i Ri"}
            ),
            (
                Kerkesa,
                "kerkesa",
                {
                    "prona": self.prona.pk,
                    "klienti": self.klienti.pk
                },
                {"email": "api@example.com"}
            ),
            (
                Vizita,
                "vizita",
                {
                    "prona": self.prona.pk,
                    "klienti": self.klienti.pk,
                    "data_vizites": (
                        self.data_vizites().isoformat()
                    )
                },
                {
                    "data_vizites": (
                        self.data_vizites()
                        + timedelta(days=1)
                    ).isoformat()
                }
            ),
        ]

        for modeli, emri, te_dhenat, ndryshimi in rastet:
            with self.subTest(moduli=emri):

                pergjigjja = self.client.post(
                    reverse(f"{emri}-list"),
                    te_dhenat
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    201,
                    pergjigjja.content
                )

                pk = pergjigjja.json()["id"]

                adresa = reverse(
                    f"{emri}-detail",
                    args=[pk]
                )

                self.assertTrue(
                    modeli.objects.filter(
                        pk=pk
                    ).exists()
                )

                self.assertEqual(
                    self.client.get(adresa).status_code,
                    200
                )

                pergjigjja = self.client.patch(
                    adresa,
                    ndryshimi,
                    content_type="application/json"
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    200,
                    pergjigjja.content
                )

                objekti = modeli.objects.get(pk=pk)

                for fusha, vlera in ndryshimi.items():
                    e_ruajtur = getattr(objekti, fusha)

                    if fusha == "data_vizites":
                        self.assertEqual(
                            e_ruajtur,
                            datetime.fromisoformat(vlera)
                        )
                    else:
                        self.assertEqual(
                            e_ruajtur,
                            vlera
                        )

                self.assertEqual(
                    self.client.delete(adresa).status_code,
                    204
                )

                self.assertFalse(
                    modeli.objects.filter(
                        pk=pk
                    ).exists()
                )

    def test_68_rregullat_e_biznesit_ne_api(self):
        self.jep_leje(
            self.admin,
            ("kerkesa", "vizita")
        )

        self.client.force_login(self.admin)

        Kerkesa.objects.create(
            prona=self.prona,
            klienti=self.klienti
        )

        data = self.data_vizites()

        Vizita.objects.create(
            prona=self.prona,
            klienti=self.klienti,
            data_vizites=data
        )

        te_dhenat = {
            "prona": self.prona.pk,
            "klienti": self.klienti.pk
        }

        prona = self.te_dhenat_prones()
        prona["qyteti"] = "12345"

        for emri, vlerat in (
            ("prona-list", prona),
            ("kerkesa-list", te_dhenat),
            (
                "vizita-list",
                {
                    **te_dhenat,
                    "data_vizites": data.isoformat()
                }
            ),
            (
                "vizita-list",
                {
                    **te_dhenat,
                    "data_vizites": (
                        timezone.now() - timedelta(days=2)
                    ).isoformat()
                }
            ),
        ):
            with self.subTest(
                endpoint=emri,
                te_dhenat=vlerat
            ):
                self.assertEqual(
                    self.client.post(
                        reverse(emri),
                        vlerat
                    ).status_code,
                    400
                )

        self.assertEqual(Prona.objects.count(), 2)
        self.assertEqual(Kerkesa.objects.count(), 1)
        self.assertEqual(Vizita.objects.count(), 1)

    def test_69_mbrojtja_csrf(self):
        klienti = Client(
            enforce_csrf_checks=True
        )

        klienti.force_login(self.agjent)

        adresa = reverse(
            "fshi_prone",
            args=[self.prona.pk]
        )

        self.assertEqual(
            klienti.post(adresa).status_code,
            403
        )

        self.assertTrue(
            Prona.objects.filter(
                pk=self.prona.pk
            ).exists()
        )

    def test_70_paneli_dhe_kerkimet_sipas_agjentit(self):
        Kerkesa.objects.create(
            prona=self.prona,
            klienti=self.klienti
        )

        Kerkesa.objects.create(
            prona=self.prona_tjeter,
            klienti=self.klienti_tjeter
        )

        Vizita.objects.create(
            prona=self.prona,
            klienti=self.klienti,
            data_vizites=self.data_vizites()
        )

        Vizita.objects.create(
            prona=self.prona_tjeter,
            klienti=self.klienti_tjeter,
            data_vizites=self.data_vizites()
        )

        for perdoruesi, numri in (
            (self.admin, 2),
            (self.agjent, 1)
        ):
            with self.subTest(
                perdoruesi=perdoruesi.username
            ):
                self.client.force_login(perdoruesi)

                pergjigjja = self.client.get(
                    reverse("paneli")
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    200
                )

                for fusha in (
                    "numri_pronave",
                    "numri_klienteve",
                    "numri_kerkesave",
                    "numri_vizitave"
                ):
                    self.assertEqual(
                        pergjigjja.context[fusha],
                        numri
                    )

        self.client.force_login(self.agjent)

        for emri in ("kerkesat", "vizitat"):
            with self.subTest(moduli=emri):

                pergjigjja = self.client.get(
                    reverse(emri),
                    {"q": "Prizren"}
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    200
                )

                self.assertEqual(
                    pergjigjja.context[emri].count(),
                    1
                )

                pergjigjja = self.client.get(
                    reverse(emri),
                    {"q": "Prishtine"}
                )

                self.assertEqual(
                    pergjigjja.status_code,
                    200
                )

                self.assertEqual(
                    pergjigjja.context[emri].count(),
                    0
                )
