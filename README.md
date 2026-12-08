
# Smart Estate

### Sistemi për Menaxhimin e Agjencive të Patundshmërive

**Versioni beta – Raporti Teknik 4**

[![Aplikacioni online](https://img.shields.io/badge/Aplikacioni-Smart%20Estate-20435d)](https://smart-estate.up.railway.app/)
![Python](https://img.shields.io/badge/Python-3.14-3776AB)
![Django](https://img.shields.io/badge/Django-Web%20Framework-092E20)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1)

| Të dhënat akademike | Përshkrimi |
| --- | --- |
| Studentja | Samire Ahmeti |
| Universiteti | Universiteti “Ukshin Hoti” – Prizren |
| Programi | Dizajn Softuer Profesional |
| Lënda | Projekt – Praktikë Profesionale |
| Profesori | Prof. Ass. Dr. Endrit Fetahi |
| Semestri | V |
| Viti akademik | 2026/2027 |

**Demo online:** [smart-estate.up.railway.app](https://smart-estate.up.railway.app/)

---

## 1. Përshkrimi i projektit

Smart Estate është një aplikacion web që organizon punën e një agjencie të patundshmërive në një sistem të vetëm. Ai mundëson prezantimin publik të pronave dhe menaxhimin e pronave, klientëve, kërkesave, vizitave dhe përdoruesve përmes një paneli të integruar.

Qëllimi është të zvogëlohet puna manuale, të lehtësohet kërkimi i pronave dhe të organizohet komunikimi ndërmjet klientëve dhe agjencisë.

Projekti është zhvilluar gradualisht gjatë semestrit, nga analiza dhe projektimi deri te implementimi, testimi dhe publikimi online.

## 2. Funksionalitetet dhe rolet

| Funksionaliteti | Vizitori | Agjenti | Administratori |
| --- | :---: | :---: | :---: |
| Shfletimi dhe filtrimi i pronave | ✓ | ✓ | ✓ |
| Shikimi i detajeve dhe galerive | ✓ | ✓ | ✓ |
| Interesimi për pronë dhe kontakti | ✓ | ✓ | ✓ |
| Paneli me statistika | — | ✓ | ✓ |
| Menaxhimi i pronave | — | Pronat e veta | Të gjitha |
| Shikimi i klientëve | — | Klientët përkatës | Të gjithë |
| Krijimi, ndryshimi dhe fshirja e klientëve | — | — | ✓ |
| Menaxhimi i kërkesave dhe vizitave | — | Për pronat e veta | Të gjitha |
| Menaxhimi dhe miratimi i përdoruesve | — | — | ✓ |
| Leximi i mesazheve të kontaktit | — | — | ✓ |

### Faqet publike

- Kryefaqja.
- Lista e pronave.
- Filtrimi sipas qytetit, llojit dhe intervalit të çmimit.
- Detajet e pronave dhe galeria e fotografive.
- Shfaqja e statusit të pronave.
- Formulari “Jam i interesuar”.
- Faqja Rreth nesh.
- Faqja Shërbimet.
- Formulari Kontakt.
- Regjistrimi dhe hyrja në sistem.

### Paneli i administratorit

- Statistikat dhe përmbledhja e të dhënave.
- Menaxhimi i të gjitha pronave.
- Shtimi, ndryshimi dhe fshirja e pronave.
- Menaxhimi i fotografive dhe galerive.
- Menaxhimi i klientëve.
- Menaxhimi i kërkesave dhe interesimeve.
- Planifikimi dhe menaxhimi i vizitave.
- Menaxhimi dhe miratimi i agjentëve.
- Krijimi i administratorëve.
- Leximi i mesazheve nga formulari Kontakt.
- Shënimi i mesazheve si të lexuara.

### Paneli i agjentit

- Shfaqja e statistikave personale.
- Menaxhimi i pronave të veta.
- Shikimi i klientëve që lidhen me punën e tij.
- Menaxhimi i kërkesave për pronat e veta.
- Planifikimi dhe menaxhimi i vizitave.

Agjentët nuk kanë qasje në menaxhimin e përdoruesve, mesazhet e kontaktit apo të dhënat e rezervuara për administratorin.

## 3. Teknologjitë dhe arkitektura

| Teknologjia | Përdorimi |
| --- | --- |
| Python 3.14 | Gjuha programuese |
| Django | Backend dhe logjika e sistemit |
| Django REST Framework | REST API |
| PostgreSQL | Databaza relacionale |
| psycopg | Lidhja me PostgreSQL |
| HTML | Struktura e ndërfaqes |
| CSS | Dizajni dhe përshtatja responsive |
| JavaScript | Interaktiviteti i ndërfaqes |
| Django Templates | Integrimi i frontend-it me backend-in |
| Pillow | Përpunimi dhe validimi i fotografive |
| python-dotenv | Konfigurimi i variablave të mjedisit |
| Gunicorn | Ekzekutimi i aplikacionit online |
| WhiteNoise | Shërbimi i skedarëve statikë |
| Railway | Deployment dhe hostimi |
| Git dhe GitHub | Menaxhimi i versioneve |
| Visual Studio Code | Mjedisi i zhvillimit |

### Arkitektura e sistemit

```mermaid
flowchart LR
    A[Shfletuesi] --> B[Gunicorn / Django]
    B --> C[Views dhe Django Templates]
    B --> D[Django REST Framework]
    C --> E[Django ORM]
    D --> E
    E --> F[(PostgreSQL)]
    B --> G[Ruajtja e fotografive]
```

Django përpunon kërkesat HTTP, kontrollon të drejtat e përdoruesve, validon të dhënat dhe komunikon me PostgreSQL përmes ORM-it.

Frontend-i është i integruar me backend-in përmes Django Templates, ndërsa REST API mundëson qasje të autorizuar në modulet kryesore.

### Struktura e projektit

```text
Smart Estate/
├── agjencia/
│   ├── migrations/
│   ├── static/agjencia/
│   ├── templates/agjencia/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   ├── *_actions.py
│   ├── *_views.py
│   ├── tests.py
│   └── test_*.py
├── config/
├── docs/
├── manage.py
├── requirements.txt
├── start.sh
├── .python-version
├── .gitignore
└── README.md
```

## 4. Databaza

Sistemi përdor databazën relacionale PostgreSQL. Databaza lokale quhet `smart_estate`.

### Modelet e databazës

| Modeli | Përshkrimi |
| --- | --- |
| Perdorues | Llogaritë, autentikimi dhe rolet |
| Prona | Informacionet, çmimi, sipërfaqja, statusi dhe agjenti përgjegjës |
| FotoProne | Fotografitë shtesë të pronave |
| Klienti | Informacionet dhe kontaktet e klientëve |
| Kerkesa | Kërkesat dhe interesimet për prona |
| Vizita | Planifikimi i vizitave |
| MesazhKontakti | Mesazhet e kontaktit dhe statusi i leximit |

### Relacionet kryesore

- Një agjent mund të menaxhojë shumë prona.
- Një pronë mund të ketë shumë fotografi.
- Një pronë mund të ketë shumë kërkesa.
- Një pronë mund të ketë shumë vizita.
- Një klient mund të ketë shumë kërkesa dhe vizita.

Relacionet ndërmjet modeleve realizohen përmes `ForeignKey`, ndërsa ndryshimet në strukturën e databazës menaxhohen përmes migrimeve të Django-s.

## 5. Instalimi dhe ekzekutimi lokal

### Parakushtet

- Python 3.14.
- PostgreSQL.
- Git.
- Visual Studio Code ose një editor tjetër kodi.

Komandat e mëposhtme janë për Windows PowerShell.

### 5.1 Shkarkimi i projektit

```powershell
git clone https://github.com/samire-ahmeti/Samire-Ahmeti-Sistemi-per-Menaxhimin-e-Agjencive-te-Patundshmerive.git

cd Samire-Ahmeti-Sistemi-per-Menaxhimin-e-Agjencive-te-Patundshmerive
```

### 5.2 Krijimi i mjedisit virtual

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 5.3 Instalimi i bibliotekave

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Versionet e bibliotekave të nevojshme janë të përcaktuara në skedarin `requirements.txt`.

### 5.4 Konfigurimi i PostgreSQL

Krijoni databazën `smart_estate` në pgAdmin ose përmes komandës SQL:

```sql
CREATE DATABASE smart_estate;
```

Krijoni skedarin `.env` në dosjen kryesore të projektit, pranë `manage.py`.

```dotenv
SECRET_KEY=vendos_celesin_sekret
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=smart_estate
DB_USER=postgres
DB_PASSWORD=vendos_fjalekalimin_lokal
DB_HOST=localhost
DB_PORT=5432
```

Për gjenerimin e një çelësi sekret të ri:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Vendosni çelësin e gjeneruar në `SECRET_KEY`, mundësisht brenda thonjëzave, dhe përshtatni kredencialet sipas konfigurimit lokal të PostgreSQL.

Skedari `.env` përmban të dhëna të ndjeshme dhe nuk publikohet në GitHub.

### 5.5 Migrimet e databazës

```powershell
python manage.py migrate
```

### 5.6 Krijimi i administratorit

```powershell
python manage.py createsuperuser
```

Vendosni emrin e përdoruesit, email-in dhe fjalëkalimin.

Instalimi i ri fillon me një databazë pa të dhënat demonstrative të versionit online. Të dhënat mund të krijohen përmes panelit të menaxhimit.

### 5.7 Ekzekutimi i aplikacionit

```powershell
python manage.py check
python manage.py runserver
```

Adresat lokale:

| Faqja | Adresa |
| --- | --- |
| Aplikacioni | http://127.0.0.1:8000/ |
| Hyrja | http://127.0.0.1:8000/hyrja/ |
| Paneli | http://127.0.0.1:8000/paneli/ |
| Django Admin | http://127.0.0.1:8000/admin/ |
| REST API | http://127.0.0.1:8000/api/ |

## 6. REST API

Për zhvillimin e API-së është përdorur Django REST Framework.

| Endpoint | Përshkrimi |
| --- | --- |
| `/api/pronat/` | Menaxhimi i pronave |
| `/api/klientet/` | Menaxhimi i klientëve |
| `/api/kerkesat/` | Menaxhimi i kërkesave |
| `/api/vizitat/` | Menaxhimi i vizitave |

API-ja mbështet operacionet CRUD sipas autorizimit të përdoruesit.

- GET – Leximi i të dhënave.
- POST – Krijimi i të dhënave.
- PUT – Përditësimi i plotë.
- PATCH – Përditësimi i pjesshëm.
- DELETE – Fshirja e të dhënave.

Autentikimi, autorizimi dhe validimi i të dhënave realizohen në backend.

Agjentët nuk mund të ndryshojnë pronat e agjentëve të tjerë ose të kryejnë veprime të rezervuara për administratorin.

## 7. Testimi dhe siguria

### Testimi automatik

Gjatë zhvillimit janë implementuar 88 teste automatike që mbulojnë funksionalitetet kryesore, integrimin, validimin dhe sigurinë e sistemit.

Për ekzekutimin e testeve:

```powershell
python manage.py check
python manage.py test agjencia
```

Përdoruesi i PostgreSQL duhet të ketë leje për krijimin e databazës së testimit.

Testet përfshijnë:

- Autentikimin e përdoruesve.
- Regjistrimin dhe miratimin e agjentëve.
- Kontrollin e roleve dhe autorizimeve.
- Operacionet CRUD.
- Filtrimin e pronave.
- Validimin e çmimeve dhe sipërfaqeve.
- Validimin e fotografive.
- Menaxhimin e galerive.
- Parandalimin e kërkesave të dyfishta.
- Validimin e vizitave.
- Privatësinë e të dhënave.
- Menaxhimin e mesazheve të kontaktit.
- Parandalimin e qasjes së paautorizuar.

### Testimi manual

Funksionalitetet kryesore janë testuar edhe në versionin online të aplikacionit, duke përfshirë hyrjen, filtrimin, shtimin dhe ndryshimin e pronave, ngarkimin e fotografive, klientët, kërkesat dhe vizitat.

Rezultatet dhe korrigjimet dokumentohen në Raportin Teknik 4.

### Siguria e sistemit

Masat e implementuara të sigurisë përfshijnë:

- Ruajtjen e fjalëkalimeve me hashing.
- Autentikimin dhe autorizimin në backend.
- Kufizimin e qasjes sipas rolit.
- Mbrojtjen CSRF.
- Validimin e të dhënave në formularë dhe API.
- Validimin e llojit dhe madhësisë së fotografive.
- Kufizimin e qasjes në të dhënat e agjentëve.
- Mbrojtjen e mesazheve të kontaktit.
- Ruajtjen e kredencialeve jashtë repository-t publik.
- Përdorimin e HTTPS në versionin online.
- Konfigurimin e cookie-ve të sigurta.
- Çaktivizimin e DEBUG në versionin online.

## 8. Deployment në Railway

Aplikacioni është publikuar online përmes platformës Railway.

**Linku i aplikacionit:**

https://smart-estate.up.railway.app/

### Konfigurimi i deployment-it

- Railway – Hostimi i aplikacionit.
- PostgreSQL – Shërbimi i databazës.
- Gunicorn – Ekzekutimi i aplikacionit Django.
- WhiteNoise – Shërbimi i skedarëve statikë.
- Railway Volume – Ruajtja e fotografive.
- GitHub – Publikimi i përditësimeve të projektit.

Fotografitë ruhen në një Volume të montuar në `/data/media`, që të mbeten të disponueshme pas publikimit të versioneve të reja.

Konfigurimi online realizohet përmes variablave të mjedisit, duke përfshirë:

- `SECRET_KEY`
- `DEBUG=False`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `TRUST_HTTPS_PROXY`
- `MEDIA_ROOT`

### Nisja e aplikacionit

```sh
sh start.sh
```

Skripti `start.sh` aplikon migrimet, mbledh skedarët statikë dhe nis serverin Gunicorn.

Versioni online përmban të dhëna demonstrative për prezantimin e funksionaliteteve të sistemit.

Kredencialet e llogarive nuk publikohen në repository. Qasja për demonstrimin e panelit sigurohet veçmas nga studentja.

## 9. Dokumentacioni dhe gjendja e projektit

Dokumentacioni teknik dhe figurat e projektit gjenden në dosjen [docs](docs/).

| Raporti | Përmbajtja |
| --- | --- |
| Raporti Teknik 1 | Analiza, kërkesat dhe dizajni teknik |
| Raporti Teknik 2 | Databaza, backend-i dhe REST API |
| Raporti Teknik 3 | Frontend-i dhe integrimi funksional |
| Raporti Teknik 4 | Testimi, siguria, deployment dhe versioni beta |

Smart Estate është zhvilluar në faza të njëpasnjëshme, duke dokumentuar progresin dhe ndryshimet përmes commit-eve në GitHub.

Aktualisht projekti është në fazën beta, me funksionalitetet kryesore të implementuara dhe të publikuara online.

Mesazhet e kontaktit dhe interesimet ruhen në sistem. Dërgimi automatik i email-eve nuk është pjesë e versionit aktual.

Disponueshmëria online varet nga shërbimi i hostimit. Përpara dorëzimit final mbetet verifikimi i stabilitetit dhe realizimi i përmirësimeve sipas rekomandimeve të profesorit.

---

**Smart Estate**

Zhvilluar nga **Samire Ahmeti**

Universiteti “Ukshin Hoti” – Prizren

Dizajn Softuer Profesional

Projekt – Praktikë Profesionale | 2026/2027
