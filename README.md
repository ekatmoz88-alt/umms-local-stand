# UMMS Local Stand — Reverse Engineering & SOAP Mock Server

![CI](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![SOAP](https://img.shields.io/badge/Protocol-SOAP_1.1-orange)

## 📌 О проекте
Исследование legacy SOAP-интеграции системы миграционного учёта (ППО «Территория» / UMMS) и локальный Mock-стенд. Названия систем и ПДн обезличены (NDA).

## 🛠 Что сделано
- **Reverse Engineering:** декомпиляция C#-клиента (`UmmsNp.cs`, `ILSpy`) и анализ Java-байткода (`WSDLGenerator`, `javap`) → восстановлен контракт.
- **Mock-сервер** (`mock_server.py`): локальный SOAP 1.1 endpoint; реализованы только `searchPersonFile`, `processS3` и `rollbackS3`. Ответы содержат синтетические данные.
- **Тесты:** 4 проверки: порядок полей `rollbackS3`, пустой SOAP-ответ, отказ при неверном порядке и проверка синтетического `searchPersonFile`-ответа по локальной XSD.
- **Документация:** [API.md](docs/API.md), [выборка SOAP-контракта](docs/proxy-contract-extract.md), [модель данных и хранение SQLite](docs/data-model-and-storage.md), [security-audit.md](docs/security-audit.md), [requirements-traceability.md](docs/requirements-traceability.md).

- **Доменная модель (.NET 8 DTO):** `dotnet-client/UmmsDomainModels.cs` (`dotnet test dotnet-client/Umms.ModernClient.csproj`) и аудит 9 классов `Common.Data.Models.Umms` в [docs/domain-models.md](docs/domain-models.md).

## Docker Compose

The Python SOAP mock can run as an isolated local container. The container listens on
`0.0.0.0:8099` internally, while Compose publishes it only on the host loopback
interface by default. Audit records are stored in the named volume
`umms-mock-data`.

```bash
docker compose up --build -d
docker compose ps
curl http://127.0.0.1:8099/health
docker compose logs -f umms-mock
docker compose down
```

To use a different host port, set `UMMS_MOCK_PUBLISHED_PORT`. The named volume is
preserved by `docker compose down`; remove it explicitly with
`docker compose down --volumes` only when you intend to delete the mock audit data.

The default non-containerized server binding remains `127.0.0.1`. Container binding
and the SQLite path are configurable through `UMMS_MOCK_HOST`,
`UMMS_MOCK_PORT`, and `UMMS_MOCK_DB_PATH`.

## Граница контракта

`docs/API.md` и `docs/proxy-contract-extract.md` описывают 9 операций, извлечённых из C# SOAP proxy. Каталог SOAP Explorer дополнительно показывает два mock-only сценария (`processS3` и `rollbackS3`). Это не означает, что все девять операций реализованы в текущем mock. Namespace `urn:example:umms:*` и XSD в `docs/schema/` используются только публичным синтетическим mock-стендом; они не объявляются исходным WSDL или подтверждённым namespace production-сервиса.

Mock не реализует авторизацию и не предназначен для подключения к рабочей сети.

## 🚀 Быстрый старт
```bash
python3 mock_server.py            # http://127.0.0.1:8099/mock
python3 -m unittest discover -s tests -v
```
