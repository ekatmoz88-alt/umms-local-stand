# UMMS Local SOAP Stand

[![Local SOAP stand CI](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml) · [React project site](https://umms-local-stand.vercel.app)

Локальный тестовый стенд для проверки отправки SOAP 1.1-запросов C# SOAP-прокси UMMS.

## Что проверяет

- локальный HTTP endpoint `http://127.0.0.1:8099/mock`;
- SOAP 1.1 Envelope и Body;
- имя операции из разрешённого списка;
- namespace операций UMMS;
- получение SOAP-ответа от локальной заглушки.

Стенд не подключается к рабочему серверу UMMS и не использует реальные персональные данные.

## Операции стенда

1. `getAddressDetail`
2. `getCountryDictionary`
3. `getDocumentDetail`
4. `getPersonAddresses`
5. `getPersonCasesInfo`
6. `getPersonDocuments`
7. `issueNewDocument`
8. `rollbackIssueNewDocument`
9. `searchPersonFile`

Список должен быть сверен с конкретной версией `UmmsNp.cs` перед публикацией результатов аудита.

## React-сайт и CLI-проверка

- Сайт проекта: [umms-local-stand-asme-bb0d.vercel.app](https://umms-local-stand.vercel.app)
- Исходники сайта: `web/` (React + Vite).
- Одна команда для локальной проверки Python-тестов и production-сборки сайта:

```bash
bash scripts/check.sh
```

GitHub Actions запускает Python-тесты и production-сборку React на каждый push в `main` и pull request в `main`.

## Выборка контракта из исходного proxy

- [`docs/proxy-contract-extract.md`](docs/proxy-contract-extract.md) — выборка сигнатур, XML-настроек и связанных DTO **только для этих девяти операций**, подготовленная по исходному тексту generated proxy `UmmsNp.txt`. Полный исходник в репозиторий не копируется.

## Связанный проект: атлас АРМ «Дескриптор»

[Атлас АРМ «Дескриптор» v1.37.0.0](https://github.com/ekatmoz88-alt/technical-docs-library) — автономный интерактивный HTML-справочник по архитектуре, сценариям и журналу ошибок.

- 5 вкладок с архитектурой и сценариями работы.
- Интерактивные схемы: выбор узла открывает панель с пояснениями.
- Журнал ошибок с фильтрами по SOAP-методу и типу ошибки.
- JavaScript, стили и схемы встроены в `index.html`; для просмотра интернет не нужен.
- Пересборка HTML и SVG выполняется скриптом Python 3 `build_descriptor.py`.

**Граница проекта:** атлас служит для просмотра и изучения документации. Он не является частью локальной SOAP-заглушки, не подключается к реальному SOAP-сервису и не выполняет операции АРМ «Дескриптор».

## Запуск локальной заглушки

Требуется Python 3.10+.

```bash
python -m pip install -r requirements.txt
python mock_server.py
```

Сервер слушает только loopback-интерфейс: `127.0.0.1:8099`.

В другом терминале можно выполнить тесты:

```bash
python -m unittest discover -s tests -v
```

## Проверка C# SOAP-прокси

Файл `StandTest.cs` рассчитан на сборку вместе с локальной копией сгенерированного прокси `UmmsNp.cs`. Сам прокси намеренно не включён в репозиторий: перед публикацией проверьте его лицензию, отсутствие закрытых адресов и других внутренних данных.

Для запуска нужны .NET Framework и сборка, содержащая namespace `Umms` и класс `UmmsNpImplService`, а также ссылка на `System.Web.Services.dll`. Пример компиляции в Developer Command Prompt для Visual Studio:

```bat
csc /out:StandTest.exe /r:System.Web.Services.dll UmmsNp.cs StandTest.cs
```

Запустите `python mock_server.py` отдельно, затем:

```bat
StandTest.exe
```

Тестовый клиент направляет запросы только на локальный URL, указанный в исходнике. Он вызывает методы SOAP-прокси без пользовательских данных: для параметров используются значения по умолчанию CLR. Если конкретная операция требует содержательных аргументов или особого ответа, тест может завершиться ошибкой — это фиксируется как ограничение текущей заглушки, а не как дефект реального сервиса.

## Ограничения доказательств

- Успешный ответ заглушки подтверждает только прохождение проверенного вызова через локальный HTTP/SOAP-контур.
- Это не подтверждает корректность бизнес-данных, бизнес-логику UMMS или доступность настоящего сервера.
- Это не доказывает совместимость с настоящим сервером: заглушка не является эталонной реализацией сервиса.
- Для проверки совместимости нужны разрешённый тестовый сервер, согласованные тестовые данные и отдельный протокол по каждой операции.

## Структура

- `mock_server.py` — локальная SOAP 1.1 заглушка.
- `StandTest.cs` — вызов методов установленного C# SOAP-прокси.
- `tests/` — автоматические тесты HTTP/SOAP заглушки.
- `docs/test-scope.md` — границы проверки.
- `docs/test-protocol.md` — шаблон фиксации результата.
- `docs/proxy-contract-extract.md` — выборка контракта девяти операций из исходного C# proxy.
