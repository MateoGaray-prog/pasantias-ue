# Pasantías en la UE

Agregador de ofertas de pasantía, prácticas y trainee en los 27 países de la Unión Europea y el Reino Unido, clasificadas por carrera y especialidad.

## Cómo funciona

```
collector/            Recolector en Python (solo biblioteca estándar)
  collect.py          Junta todo, filtra, quita duplicados y escribe los datos
  classify.py         Detecta si un aviso es pasantía (20+ idiomas) y le asigna área y especialidad
  specialties.py      Las ~75 especialidades por área (Aeroespacial, Civil, Enfermería, Abogacía…)
  geo.py              Países UE-27 y detección de país por ciudad o nombre
  sources/eures.py    EURES, el portal de empleo de la Comisión Europea (fuente principal)
  sources/boards.py   Arbeitnow, Jobicy y portales de empresas (Greenhouse, Ashby)
  sources/adzuna.py   Adzuna (GB, FR, ES, IT, PL, BE, AT, DE, NL), claves gratuitas
  sources/reed.py     Reed.co.uk (Reino Unido), clave gratuita
  sources/infojobs.py InfoJobs (España), claves gratuitas
data/offers.json      Resultado de la última recolección
web/index.html        Página: buscador, filtros por carrera, país, modalidad y fuente
web/offers.json       Copia de los datos que lee la página
```

1. **Recolección**: EURES se consulta con su filtro oficial de pasantías y además por título en 22 palabras clave (internship, Praktikum, stage, prácticas, tirocinio, estágio, stażysta, harjoittelija, pripravnik…). Las otras fuentes se leen completas y se filtran por título.
2. **Filtro**: se descartan los puestos senior, los aprendizajes de formación profesional (Ausbildung, apprentissage) y los usos de "stage" que no significan pasantía.
3. **País**: EURES lo trae; en las demás fuentes se deduce de la ciudad. Los avisos remotos abiertos a Europa van en "Remoto (Europa)". Todo lo que queda fuera de la UE-27 se descarta.
4. **Carrera, en dos niveles**: primero el área (Ingeniería, Salud, Derecho…) y después la especialidad (Ingeniería aeroespacial, Enfermería, Compliance…). Se usan palabras clave del título en varios idiomas; si no alcanzan, el código de ocupación ISCO-08 de EURES y, por último, la descripción. Una oferta puede tener hasta 3 especialidades. Para sumar una, agregar una línea en `specialties.py`.
5. **Duplicados**: se unifican los avisos con la misma empresa, título y país.

## Uso

```bash
python3 collector/collect.py          # recolección completa (~3 min)
python3 collector/collect.py --quick  # versión corta para probar
cd web && python3 -m http.server 8000 # abrir http://localhost:8000
```

## Actualización automática (GitHub Actions + GitHub Pages)

`.github/workflows/actualizar.yml` corre el recolector cada 6 horas y publica `web/` en GitHub Pages.

1. **Settings → Pages → Source: GitHub Actions** (una sola vez).
2. **Settings → Secrets and variables → Actions → New repository secret**, una por clave que tengas:

| Secret | Fuente | Dónde se obtiene (gratis) |
|---|---|---|
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | Adzuna (FR, ES, Reino Unido y 6 países más) | https://developer.adzuna.com/ |
| `REED_API_KEY` | Reed (Reino Unido) | https://www.reed.co.uk/developers/jobseeker |
| `INFOJOBS_CLIENT_ID`, `INFOJOBS_CLIENT_SECRET` | InfoJobs (España) | https://developer.infojobs.net/ |

Las fuentes sin clave se saltean sin error. También se puede correr a mano desde la pestaña **Actions → Actualizar pasantías → Run workflow**.

## Cómo ampliar

- **Más empresas**: sumar su identificador a `GREENHOUSE` o `ASHBY` en `sources/boards.py`.
- **Adzuna** ya está integrado. Registrarse gratis en https://developer.adzuna.com/, y antes de correr el recolector definir:
  `export ADZUNA_APP_ID=...` y `export ADZUNA_APP_KEY=...`. Sin claves, la fuente se saltea.
  En GitHub Actions, guardarlas como *secrets* del repositorio.
- **Mejor clasificación**: reemplazar las palabras clave por un modelo de IA que lea la descripción completa.

## Legal

Se muestra solo el título, la empresa y un extracto breve, y cada oferta enlaza al aviso original. Antes de lanzar públicamente, revisar las condiciones de uso de cada fuente.
