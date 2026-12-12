# UMMS Local Stand: Legacy SOAP Analysis & Mock Testing

[![Local SOAP stand CI](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)

Репозиторий демонстрирует исследование legacy SOAP-интеграции UMMS и создание локального стенда, который позволяет проверять SOAP-взаимодействие без подключения к закрытой инфраструктуре.

Проект объединяет два направления работы.

## 1. System Documentation

- Анализ архитектуры клиент-серверного взаимодействия по доступным артефактам.
- Восстановление и описание SOAP-контракта в [API Reference](docs/API.md).
- Документирование ограничений и результатов исследования.
- [Отчет по безопасности](docs/security-audit.md).

## 2. Reverse Engineering & Local Testing

- Анализ декомпилированного C#-кода с помощью ILSpy и исследование Java-артефактов.
- Реализация локального SOAP 1.1 Mock-сервера на Python в `mock_server.py`.
- Автоматические тесты на Python (`unittest`).
- Вспомогательный C# smoke-test-клиент `StandTest.cs` для девяти legacy-методов из локально полученного SOAP proxy.

## Возможности и ограничения стенда

- Mock-сервер содержит обработчики **12 именованных SOAP-операций**: `searchPersonFile`, `getPersonDocuments`, `getDocumentDetail`, `issueNewDocument`, `processS2`, `processS3`, `processS4`, `rollbackIssueNewDocument`, `rollbackS2`, `rollbackS3`, `rollbackS4` и `authorize`.
- `StandTest.cs` проверяет девять методов legacy proxy. Это smoke test доступности методов, а не проверка всей бизнес-логики.
- Сервер разбирает XML, ищет SOAP Body в пространстве имен SOAP 1.1 и извлекает имя операции. Он **не выполняет полную XSD-валидацию** и не проверяет namespace самой операции.
- Успешный ответ Mock-сервера подтверждает только работу заглушки, но не доказывает соответствие поведения реального сервера.
- В ответах текстовые значения экранируются перед вставкой в XML.
- Используются синтетические тестовые записи. Реальные персональные данные в тестовые наборы добавлять нельзя.

## Быстрый старт

Требуется Python 3.10 или новее. Внешние Python-пакеты для Mock-сервера не нужны.

```bash
# Запуск локального SOAP Mock-сервера
python3 mock_server.py

# Запуск тестов в другом терминале
python3 -m unittest discover -s tests -v
```

Сервер принимает POST-запросы по адресу `http://127.0.0.1:8099/mock`. Проверка состояния доступна по адресу `http://127.0.0.1:8099/health`.

## Пример SOAP-запроса

```bash
curl -X POST "http://127.0.0.1:8099/mock" \
  -H "Content-Type: text/xml; charset=utf-8" \
  -d '<?xml version="1.0"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <searchPersonFile xmlns="http://ws.np.integration.umms.fms.gov.ru/"/>
  </soap:Body>
</soap:Envelope>'
```

Подробности контракта и примеры операций приведены в [docs/API.md](docs/API.md).

## Границы доказательств

Этот репозиторий описывает результаты анализа доступных артефактов и поведение локальной заглушки. Он не содержит полного исходного кода промышленной системы, не подключается к ее серверам и не заменяет проверку оригинального WSDL, XSD или интеграционные испытания с реальным сервисом.
