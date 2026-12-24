# UMMS Local Stand — SOAP contract research and local mock

![CI](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![SOAP](https://img.shields.io/badge/Protocol-SOAP_1.1-orange)

## Назначение

Репозиторий содержит материалы исследования legacy SOAP-интеграции UMMS / ППО «Территория», выборку контракта из generated C# proxy и локальный тестовый Mock.

Это независимая техническая реконструкция по доступным материалам. Доступа к настоящему серверу UMMS и его логам нет. Поэтому репозиторий не заявляет, что операции проверены на production-сервере.

## Что находится в репозитории

| Компонент | Содержание |
|---|---|
| C# proxy contract | Выборка 9 операций и связанных DTO из доступного generated proxy |
| Python SOAP Mock | 3 локальных обработчика: `searchPersonFile`, `processS3`, `rollbackS3` |
| Python tests | 8 тестов: 4 проверки конфигурации, 3 проверки `rollbackS3`, 1 проверка XSD-ответа `searchPersonFile` |
| Local XSD | Схема ответа `searchPersonFile` для локального Mock |
| .NET materials | DTO, клиентские материалы и тестовые проекты; запуск .NET-тестов в CI не настроен |
| Web UI | Интерактивная демонстрация SOAP-структур и сценариев; отдельные элементы являются симуляцией интерфейса |
| Docker | Dockerfile и Compose-конфигурация локального Mock |

## Девять операций из C# proxy

Каталог в [docs/API.md](docs/API.md) содержит девять методов, обнаруженных в доступной копии generated C# proxy:

1. `getAddressDetail`
2. `getCountryDictionary`
3. `getDocumentDetail`
4. `getPersonAddresses`
5. `getPersonCasesInfo`
6. `getPersonDocuments`
7. `issueNewDocument`
8. `rollbackIssueNewDocument`
9. `searchPersonFile`

Наличие метода в proxy подтверждает его описание в клиентском контракте. Оно не подтверждает, что настоящий сервер выполняет этот метод.

## Три операции локального Mock

В `mock_server.py` реализованы только:

- `searchPersonFile` — возвращает синтетический ответ;
- `processS3` — возвращает синтетический ответ;
- `rollbackS3` — проверяет порядок выбранных полей, записывает локальное событие и возвращает пустой response.

`processS3` и `rollbackS3` — имена обработчиков локального Mock; их нельзя автоматически приравнивать к одноимённым или похожим операциям исходного proxy. В частности, `rollbackS3` не является `rollbackIssueNewDocument`.

Mock использует namespace `http://fms.gov.ru` и локальную XSD. Эти материалы не объявляются исходным WSDL или production-контрактом UMMS.

## Результаты автоматической проверки

Последний зафиксированный успешный CI run относится к commit `0bda1cbb3c2ee5b853a1f725dbb4507595733aa6`:

[GitHub Actions run 51119128757](https://github.com/ekatmoz88-alt/umms-local-stand/actions/runs/51119128757)

В нём успешно завершились 8 Python-тестов, сборка Vite, проверка конфигурации Docker Compose и сборка Docker-образа.

Восемь тестов не означают восемь проверенных SOAP-операций. Разбивка тестов приведена в [Test Protocol](docs/test-protocol.md). Этот результат относится только к указанному commit.

## Запуск локального Mock

```bash
python3 -m pip install -r requirements.txt
python3 mock_server.py
```

По умолчанию endpoint доступен только локально:

- SOAP: `http://127.0.0.1:8099/mock`
- Health: `http://127.0.0.1:8099/health`

Запуск тестов:

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

Запуск через Docker Compose:

```bash
docker compose up --build -d
docker compose ps
curl http://127.0.0.1:8099/health
docker compose logs -f umms-mock
docker compose down
```

Контейнер слушает внутренний интерфейс контейнера; Compose по умолчанию публикует порт на loopback хоста. Не открывайте локальный Mock в публичную сеть без отдельной оценки безопасности.

## Границы доказательств

- **Подтверждено исходниками:** девять методов в доступной выборке C# proxy и три обработчика в локальном Python Mock.
- **Подтверждено локальными тестами:** только поведение, перечисленное в [requirements traceability](docs/requirements-traceability.md) и [test protocol](docs/test-protocol.md).
- **Не проверено на сервере:** выполнение операций настоящим UMMS, серверная бизнес-логика и обработка запросов production-сервисом.
- **Не проверено:** совместимость локального Mock с актуальным WSDL настоящего сервера.
- **Не подтверждено CI:** выполнение .NET-тестов; текущий workflow запускает Python unittest, Vite build и Docker checks.

Отсутствие серверной проверки не означает, что операция не работает. Это означает, что её выполнение нельзя подтвердить имеющимися материалами.

## Документация

- [Каталог API](docs/API.md)
- [Выборка контракта C# proxy](docs/proxy-contract-extract.md)
- [Трассировка требований и реализации](docs/requirements-traceability.md)
- [Границы проверки](docs/test-scope.md)
- [Протокол локальных тестов](docs/test-protocol.md)
- [Модель данных и локальное хранение](docs/data-model-and-storage.md)
- [Обзор безопасности](docs/security-audit.md)
