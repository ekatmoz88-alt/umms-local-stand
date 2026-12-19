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

- **Модернизация на .NET 8 (`dotnet-client/`):** асинхронный клиент `UmmsSoapClient.cs` (`HttpClient` + `XDocument` + шифрование `dat.umms` AES-256), кроссплатформенный `LayoutProviders.cs` (защита от XXE, `96 DPI`) и xUnit-тесты (`LayoutProvidersTests.cs`).
- **Интерактивный веб-стенд (`web/`):** карточки 9 SOAP-операций с раскрытием полей DTO, конструктор XML с копированием и макет Сценариев №1–№4 на [umms-local-stand.vercel.app](https://vercel.app).

## Граница контракта\n\n`docs/API.md` и `docs/proxy-contract-extract.md` описывают девять операций, извлечённых из C# SOAP proxy. Это не означает, что все девять операций реализованы в текущем mock. Namespace `http://fms.gov.ru` и XSD в `docs/schema/` используются только локальным тестовым стендом; они не объявляются исходным WSDL или подтверждённым namespace production-сервиса.\n\nMock не реализует авторизацию и не предназначен для подключения к рабочей сети.\n\n## 🚀 Быстрый старт
```bash
python3 mock_server.py            # http://127.0.0.1:8099/mock
python3 -m unittest discover -s tests -v
```
