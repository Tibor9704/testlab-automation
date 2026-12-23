# TestLab Automation — API & Playwright E2E Test Suite

Automatizált tesztkészlet a **TestLab Shop** demo alkalmazáshoz (`https://testlab-4ilj.onrender.com`), amely ötvözi a gyors, rétegzett **API-tesztelést** (`httpx` + `pytest` + `tenacity`) és a böngészős **Playwright E2E** teszteket.

A projekt célja, hogy valós QA/SDET szemléletet mutasson be: determinisztikus futtatás, globális állapotot módosító tesztek elkülönítése (`serial`), reziliencia-ellenőrzés (`slow`, `flaky`, `418`), önálló HTML/JUnit riportolás, és hiba esetén automatikus screenshot + trace mentés.

---

## Technológiai stack

- **Nyelv & környezet:** Python 3.11+
- **Tesztkeretrendszer:** `pytest`
- **API-tesztelés & retry:** `httpx`, `tenacity`
- **E2E / böngésző:** `playwright` (Chromium, headless)
- **Riportolás:** `pytest-html` (self-contained HTML), JUnit XML
- **CI/CD:** GitHub Actions (`.github/workflows/tests.yml`)

---

## Projektstruktúra

```text
testlab-automation/
├── pyproject.toml
├── .gitignore
├── .github/
│   └── workflows/
│       └── tests.yml
└── tests/
    ├── conftest.py              # API kliens, Render cold-start várakozás, auth, reset, Playwright artifact hook
    ├── test_health_auth.py      # Healthcheck, auth, 401/403/423 jogosultsági tesztek
    ├── test_products.py         # Listázás, rendezés, CRUD életciklus, 422 validáció
    ├── test_resilience.py       # 418 státusz, timeout-kezelés, flaky retry + backoff
    └── e2e/
        ├── test_shop_flow.py    # Keresés, szűrés, rendezés, lapozás, kosár/stock-limit, login/logout
        ├── test_registration.py # Kliensoldali regisztrációs validáció (parametrizált)
        └── test_playground.py   # Aszinkron betöltés, dialogok, modal, dinamikus ID, új fül, upload, drag&drop, iframe, Shadow DOM
```

---

## Tesztfedettség (25 teszt)

| Réteg / Fájl | Tesztek száma | Mit ellenőriz |
| :--- | :---: | :--- |
| `tests/test_health_auth.py` | 4 | `/api/health`, `/api/me` auth kötelezettség (`401`), zárolt fiók (`423`), `user` tiltás admin végponton (`403`) |
| `tests/test_products.py` | 3 | Terméklista és rendezés, admin CRUD + `POST /api/reset` (`serial`), érvénytelen kategória elutasítása (`422`) |
| `tests/test_resilience.py` | 3 | `GET /api/status/418`, `/api/slow?ms=3000` kliens timeout-kezelés, `/api/flaky` retry-logikával (`serial`) |
| `tests/e2e/test_shop_flow.py` | 3 | Keresés, kategória, rendezés, lapozás; kosár és készletkorlát (`stock`); `locked`/`user`/`admin` belépés és kilépés |
| `tests/e2e/test_registration.py` | 7 | Parametrizált negatív validációs esetek (e-mail, jelszóhossz, nagybetű, szám, egyezés, ÁSZF) + sikeres regisztráció |
| `tests/e2e/test_playground.py` | 5 | `Load data` késleltetés, `alert`/`confirm`/`prompt`/`modal`, dinamikus ID és új lap, fájlfeltöltés és drag & drop, `iframe` és Shadow DOM |
| **Összesen** | **25** | **~21 másodperc lokális futási idő** |

---

## Ismert hiba / UI–API eltérés (Bug Found)

- **Jelenség:** A `POST /api/products` végpont kötelezően validálja a `category` mezőt, és csak a `"hardware"` vagy `"accessory"` értékeket fogadja el. Minden más (vagy hiányzó) kategória esetén `422 Unprocessable Entity` választ ad:
  ```json
  {"error":"Validation failed","details":["category: hardware|accessory"]}
  ```
- **Frontend eltérés:** A felületen az admin *Add product* űrlap (`#add`) csak a `name` és `price` mezőket küldi el `POST /api/products` kérésben, `category` mező nélkül — ezért a UI-ról indított termékfelvétel validációs hibára fut.
- **Lefedettség:** A `tests/test_products.py::test_admin_create_product_rejects_invalid_category` teszt kifejezetten ellenőrzi és dokumentálja ezt a `422`-es szerződést.

---

## Párhuzamosság és izoláció

A célrendszer memóriában tárolja az adatokat, a `POST /api/reset` és a `GET /api/flaky` számláló pedig **globális állapotot** használ. Ezért a tesztek `pytest` markerekkel vannak szétválasztva:

- `smoke`: gyors életjel-ellenőrzés (`GET /api/health`)
- `serial`: globális állapotot módosító tesztek (`reset`, `flaky`) — **szekvenciálisan** futtatva
- `e2e`: böngészős Playwright tesztek

A `conftest.py` a session elején egy **cold-start várakozást** futtat (`/api/health`), hogy az ingyenes Render-példány felébredése ne okozzon fals hibát az első tesztben.

---

## Telepítés és futtatás

```bash
python -m pip install --upgrade pip
python -m pip install httpx playwright pytest pytest-html tenacity
python -m playwright install chromium
```

### Összes teszt futtatása

**PowerShell (Windows):**
```powershell
$env:TESTLAB_URL = "https://testlab-4ilj.onrender.com"
python -m pytest -v
```

**Bash (Linux/macOS):**
```bash
TESTLAB_URL=https://testlab-4ilj.onrender.com pytest -v
```

### Részhalmazok futtatása

```bash
pytest -m "not serial and not e2e" -v   # gyors API tesztek
pytest -m "serial" -v                   # reset / flaky tesztek szekvenciálisan
pytest -m "e2e" -v                      # Playwright E2E tesztek
```

---

## Riportok és artifactok

Minden futás végén automatikusan létrejön:

- **`reports/report.html`** — önálló, böngészőben megnyitható HTML riport
- **`reports/junit.xml`** — CI-barát JUnit XML összegzés
- **`reports/artifacts/`** — bukott E2E tesztekhez tartozó teljes oldalas `.png` screenshot és Playwright `.zip` trace

Lokális megnyitás PowerShellben:

```powershell
Start-Process .\reports\report.html
```