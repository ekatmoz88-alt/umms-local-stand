# UMMS Local Stand — Reverse Engineering & SOAP Mock Server

![CI](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![SOAP](https://img.shields.io/badge/Protocol-SOAP_1.1-orange)

## 📌 О проекте
Исследование legacy SOAP-интеграции системы миграционного учёта (ППО «Территория» / UMMS) и локальный Mock-стенд. Названия систем и ПДн обезличены (NDA).

## 🛠 Что сделано
- **Reverse Engineering:** декомпиляция C#-клиента (`UmmsNp.cs`, `ILSpy`) и анализ Java-байткода (`WSDLGenerator`, `javap`) → восстановлен контракт.
- **Mock-сервер** (`mock_server.py`): SOAP 1.1, 12 обработчиков, XML-экранирование, синтетические данные.
- **Тесты:** 3 автотеста (Unit: escaping + синтетика; Contract: структура `searchPersonFile` + XSD).
- **Документация:** [API.md](docs/API.md), [выборка SOAP-контракта](docs/proxy-contract-extract.md), [модель данных и хранение SQLite](docs/data-model-and-storage.md), [security-audit.md](docs/security-audit.md), [requirements-traceability.md](docs/requirements-traceability.md).

## 🚀 Быстрый старт
```bash
python3 mock_server.py            # http://127.0.0.1:8099/mock
python3 -m unittest discover -s tests -v
```
