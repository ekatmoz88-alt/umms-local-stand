# UMMS — клиентский SOAP API Reference

**Источник:** выборка из generated C# proxy `UmmsNpImplService`, созданного `wsdl.exe 4.0.30319.17929`.  
**Статус:** source-based extraction; это не описание серверной реализации и не подтверждение доступности production endpoint.

## Общие параметры

| Параметр | Значение из proxy |
|---|---|
| Клиентский класс | `Umms.UmmsNpImplService` |
| Базовый класс | `SoapHttpClientProtocol` |
| Binding | `UmmsNpImplPortBinding` |
| SOAP request/response namespace | `http://np.ws.umms.fms.gov.ru/` |
| Бизнес-тип `umms-np` | `http://umms.fms.gov.ru/umms-np` |
| Бизнес-тип `core` | `http://umms.fms.gov.ru/core` |
| Стиль | SOAP 1.1, Document/Literal Wrapped |
| Аргумент | Один объект `arg0`, кроме `getCountryDictionary` |
| Элементы `in` / `out` | Unqualified |

## Операции из C# proxy

| № | Операция | Аргумент | Возвращаемый тип |
|---:|---|---|---|
| 1 | `getAddressDetail` | `getAddressDetailArg0` | `getAddressDetailResponseReturn` |
| 2 | `getCountryDictionary` | Нет | `getCountryDictionaryResponseReturn` |
| 3 | `getDocumentDetail` | `getDocumentDetailArg0` | `getDocumentDetailResponseReturn` |
| 4 | `getPersonAddresses` | `getPersonAddressesArg0` | `getPersonAddressesResponseReturn` |
| 5 | `getPersonCasesInfo` | `getPersonCasesInfoArg0` | `getPersonCasesInfoResponseReturn` |
| 6 | `getPersonDocuments` | `getPersonDocumentsArg0` | `getPersonDocumentsResponseReturn` |
| 7 | `issueNewDocument` | `issueNewDocumentArg0` | `issueNewDocumentResponseReturn` |
| 8 | `rollbackIssueNewDocument` | `rollbackIssueNewDocumentArg0` | `rollbackIssueNewDocumentResponseReturn` |
| 9 | `searchPersonFile` | `searchPersonFileArg0` | `searchPersonFileResponseReturn` |

## Структуры и точные имена

Полный перечень полей DTO, связи типов, ограничения источника и правила чтения контракта находятся в [выборке proxy](proxy-contract-extract.md). Исторические имена типов и полей, включая `SearchResposeType` и `previusDocumentStampInfo`, сохраняются как имена исходного контракта.

## Граница с локальным mock

Локальный mock в `mock_server.py` реализует только три тестовые операции: `searchPersonFile`, `processS3` и `rollbackS3`. Его namespace в публичной версии — синтетические `urn:example:umms:ws`, `urn:example:umms:integration:np` и `urn:example:umms:core`; XSD в `docs/schema/` описывают только mock-контракт. Они **не заменяют** namespace и XSD исходного C# proxy, перечисленные выше.

Тесты подтверждают поведение mock при заданных XML-примерах. Они не доказывают совместимость с настоящим сервером UMMS, серверную бизнес-логику, транзакции или изменение данных.

## Что подтверждает proxy

- имена девяти публичных методов, их аргументы и типы возвращаемых значений;
- SOAP Document/Literal Wrapped и пространства имён, указанные в proxy attributes;
- структуру связанных DTO в пределах извлечённого графа типов.

## Что proxy сам по себе не подтверждает

- бизнес-правила и серверную реализацию;
- обязательность полей, если она не задана типом/атрибутом;
- фактический порядок вызовов в приложении;
- актуальность WSDL на рабочем сервере;
- совместимость локального mock с production endpoint.
