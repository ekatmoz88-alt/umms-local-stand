# UMMS NP SOAP — выборка контракта из C# proxy

> Статус: source-based extraction. Источник: библиотечный текстовый файл `UmmsNp.txt` — исходник generated C# proxy `UmmsNpImplService`, созданного `wsdl.exe 4.0.30319.17929`. В репозиторий переносится только выборка для девяти операций, не полный proxy.

## 1. Границы выборки

Включены:
- публичные синхронные сигнатуры девяти SOAP-методов;
- типы аргументов и возвращаемых значений;
- XML-настройки SOAP-методов и пространства имён;
- связанные DTO, на которые ссылаются аргументы и ответы этих операций;
- ключевые поля DTO, необходимые для чтения структуры контракта.

Не включены:
- остальные части исходного `UmmsNp.txt`;
- async-обёртки, события и служебные методы proxy;
- типы, не относящиеся к графу этих девяти операций;
- адрес сервера из конструктора исходного proxy.

## 2. Общие параметры SOAP

| Параметр | Значение из proxy |
|---|---|
| Клиентский класс | `Umms.UmmsNpImplService` |
| Базовый класс | `SoapHttpClientProtocol` |
| Binding | `UmmsNpImplPortBinding` |
| SOAP request namespace | `http://np.ws.umms.fms.gov.ru/` |
| SOAP response namespace | `http://np.ws.umms.fms.gov.ru/` |
| Use | `Literal` |
| ParameterStyle | `Wrapped` |
| Аргумент метода | Для методов с параметром — один объект `arg0`; для `getCountryDictionary` параметров нет |
| XML-элемент результата | `return`, Form=`Unqualified` |

Вложенные типы данных используют также пространства имён:
- `http://umms.fms.gov.ru/umms-np`
- `http://umms.fms.gov.ru/core`

Это пространства имён XML-контракта, а не адреса серверов.

## 3. Девять операций

Все сигнатуры ниже приведены по публичным синхронным методам класса `UmmsNpImplService`.

| № | Операция | Аргумент | Возвращаемый тип |
|---:|---|---|---|
| 1 | `getAddressDetail` | `getAddressDetailArg0` | `getAddressDetailResponseReturn` |
| 2 | `getCountryDictionary` | нет | `getCountryDictionaryResponseReturn` |
| 3 | `getDocumentDetail` | `getDocumentDetailArg0` | `getDocumentDetailResponseReturn` |
| 4 | `getPersonAddresses` | `getPersonAddressesArg0` | `getPersonAddressesResponseReturn` |
| 5 | `getPersonCasesInfo` | `getPersonCasesInfoArg0` | `getPersonCasesInfoResponseReturn` |
| 6 | `getPersonDocuments` | `getPersonDocumentsArg0` | `getPersonDocumentsResponseReturn` |
| 7 | `issueNewDocument` | `issueNewDocumentArg0` | `issueNewDocumentResponseReturn` |
| 8 | `rollbackIssueNewDocument` | `rollbackIssueNewDocumentArg0` | `rollbackIssueNewDocumentResponseReturn` |
| 9 | `searchPersonFile` | `searchPersonFileArg0` | `searchPersonFileResponseReturn` |

### 3.1 Сигнатуры методов

Каждая операция ниже имеет собственный заголовок-якорь. Ссылки из карточек веб-страницы ведут прямо к соответствующей сигнатуре.

#### getAddressDetail

```csharp
getAddressDetailResponseReturn getAddressDetail(getAddressDetailArg0 arg0);
```

#### getCountryDictionary

```csharp
getCountryDictionaryResponseReturn getCountryDictionary();
```

#### getDocumentDetail

```csharp
getDocumentDetailResponseReturn getDocumentDetail(getDocumentDetailArg0 arg0);
```

#### getPersonAddresses

```csharp
getPersonAddressesResponseReturn getPersonAddresses(getPersonAddressesArg0 arg0);
```

#### getPersonCasesInfo

```csharp
getPersonCasesInfoResponseReturn getPersonCasesInfo(getPersonCasesInfoArg0 arg0);
```

#### getPersonDocuments

```csharp
getPersonDocumentsResponseReturn getPersonDocuments(getPersonDocumentsArg0 arg0);
```

#### issueNewDocument

```csharp
issueNewDocumentResponseReturn issueNewDocument(issueNewDocumentArg0 arg0);
```

#### rollbackIssueNewDocument

```csharp
rollbackIssueNewDocumentResponseReturn rollbackIssueNewDocument(rollbackIssueNewDocumentArg0 arg0);
```

#### searchPersonFile

```csharp
searchPersonFileResponseReturn searchPersonFile(searchPersonFileArg0 arg0);
```

## 4. Аргументы и оболочки ответа

Обёртки методов с XML-типом в пространстве имён `http://np.ws.umms.fms.gov.ru/`.

| Операция | Поле аргумента `arg0` | Тип содержимого | Поле ответа `out` | Тип содержимого |
|---|---|---|---|---|
| `getAddressDetail` | `in` | `string` | `out` | `GetAddressDetailResponseType` |
| `getCountryDictionary` | — | — | `out` | `dictionary[]` |
| `getDocumentDetail` | `in` | `string` | `out` | `GetDocumentDetailResponseType` |
| `getPersonAddresses` | `in` | `string` | `out` | `GetPersonAddressesResponseType` |
| `getPersonCasesInfo` | `in` | `string` | `out` | `GetPersonCasesInfoResponseType` |
| `getPersonDocuments` | `in` | `string` | `out` | `GetPersonDocumentsResponseType` |
| `issueNewDocument` | `in` | `IssueNewDocumentRequestType` | `out` | `IssueNewDocumentResponseType` |
| `rollbackIssueNewDocument` | `in` | `RollbackIssueNewDocumentRequestType` | `out` | `RollbackIssueNewDocumentResponseType` |
| `searchPersonFile` | `in` | `SearchParamsType` | `out` | `SearchResposeType` |

`getCountryDictionary` не принимает `arg0`: исходный proxy вызывает `Invoke("getCountryDictionary", new object[0])`.

## 5. Связанные структуры данных

Ниже перечислены только DTO, входящие в граф типов девяти операций. Поля приведены по свойствам исходных C# классов; это описание структуры, а не утверждение о бизнес-обязательности каждого поля.

### 5.1 Поиск личного дела

`SearchParamsType`:
- `PersonParams: SearchParamsTypePersonParams`
- `DocumentParams: SearchParamsTypeDocumentParams[]`
- `AddressParams: SearchParamsTypeAddressParams[]`
- `maxItems: int`
- `startPosition: int`

`SearchParamsTypePersonParams`:
- `birthDate: DateRangeType`
- `birthPlace: SearchParamsTypePersonParamsBirthPlace`
- `gender: GenderType` (`M`, `F`)
- `deadDate: DateRangeType`
- `fio: string`

`SearchParamsTypePersonParamsBirthPlace`:
- `countryId: string`
- `place: string`

`SearchParamsTypeDocumentParams`:
- `docType: DocumentType`
- `issueDate: DateRangeType`
- `issuerRegionId: string`
- `issuerId: string`
- `seriesNumber: string`
- `position: DocPositionType`
- `statusId: string`
- `reasonId: string`

`SearchParamsTypeAddressParams`:
- `addressTypeId: string`
- `addressObjectUid: string`
- `housing: SearchParamsTypeAddressParamsHousing[]`
- `actualDate: DateTime` с парным флагом `actualDateSpecified`

`SearchParamsTypeAddressParamsHousing`: `typeId: string`, `value: string`.

`DateRangeType`: `from: DateTime`, `to: DateTime` (в XML сериализуются как даты).

Ответ `SearchResposeType`:
- `countItems: int`
- `personFile: PersonInfoType[]`

`PersonInfoType` содержит идентификаторы лица/данных/документа, ФИО, даты рождения и смерти, место рождения, тип документа, серию/номер, дату выдачи, ФИО в документе и признак `isHidden`. Для дат `deathDate` и `documentIssueDate` в proxy есть парные флаги `Specified`.

### 5.2 Адреса лица

`GetPersonAddressesResponseType`:
- `personId: string`
- `itemCount: int`
- `lstPersonAddress: PersonAddressType[]`

`PersonAddressType`:
- `personAddressId: string`
- `addressValue: russianAddress`
- `addressType: AddressType`
- `dateFrom: DateTime` и `dateFromSpecified`
- `dateTo: DateTime` и `dateToSpecified`
- `unstructured: string`

`AddressType` содержит `type: dictionary`. Модель `russianAddress` включает `addressObject` и массив `housing`; адресный объект и элементы жилья используют типы-справочники `dictionary`.

### 5.3 Документы лица и подробности документа

`GetPersonDocumentsResponseType`:
- `personId: string`
- `itemCount: int`
- `lstPersonDocument: personDocument[]`

`personDocument` связывает `personData` и `document`.

`GetDocumentDetailResponseType` содержит, среди прочего:
- `lstOperation: OperationCase[]`
- `lstChildren: personDocument[]`
- `lstMaritalInfo: MaritalInfo[]`
- `lstDocumentSignal: SignalInfo[]`
- `lstPreviusDocumentStampInfo: previusDocumentStampInfo[]`
- флаг `militaryStatus` с `militaryStatusSpecified`

Вложенные типы описывают связанные записи/сведения документа. Полная серверная семантика этих полей из proxy не устанавливается.

### 5.4 Информация по делам и адресная детализация

`GetPersonCasesInfoResponseType`:
- `declarantCaseInfo: caseInfo[]`
- `nonDeclarantCaseInfo: caseInfo[]`

`GetAddressDetailResponseType` содержит `lstAddressSignal: SignalInfo[]`.

`caseInfo` включает связанные сведения о типе дела, подразделении, статусе, заявителе и роли лица; соответствующие справочные значения представлены типом `dictionary`.

### 5.5 Оформление и откат оформления документа

`IssueNewDocumentRequestType` включает связанные структуры:
- `basePdd: personDocument`
- `livingRegistrationAddress: russianAddress`
- `stayingRegistrationAddress: russianAddress`
- `newPersonData: personData`
- и другие поля запроса, объявленные в исходном классе.

`IssueNewDocumentResponseType`:
- `newPdd: personDocument`
- `issueNewPddCaseInfo: caseInfo`
- `invalidateBasePddCaseInfo: caseInfo`

`RollbackIssueNewDocumentRequestType` и `RollbackIssueNewDocumentResponseType` используют связанные типы:
- `previousPdd: personDocument`
- `newPdd: personDocument`
- `issueNewPddCaseInfo: caseInfo`
- `invalidateBasePddCaseInfo: caseInfo`

В запросе/ответе отката состав полей следует сверять с конкретным классом: одинаковые имена свойств не означают одинаковое назначение или одинаковую обязательность.

### 5.6 Общий тип справочника

`dictionary` (namespace `http://umms.fms.gov.ru/core`) имеет три строковых свойства:
- `type`
- `element`
- `value`

Это единый DTO справочного значения, а не доказательство наличия трёх отдельных справочников.

## 6. Что подтверждает этот источник

Подтверждается самим generated proxy:
- наличие девяти перечисленных публичных SOAP-операций;
- их имена, аргументы и типы возвращаемых значений;
- SOAP Document/Literal Wrapped и пространства имён, указанные в атрибутах;
- XML-обёртки `in` и `out` и связи DTO, отражённые в C#-типах.

Не подтверждается одним proxy:
- оригинальная серверная реализация и бизнес-правила;
- обязательность полей и допустимые значения, если это не выражено типом/атрибутом;
- фактическая последовательность вызовов в приложении;
- доступность и совместимость реального сервера;
- полный исходный WSDL и поведение сервера на произвольных данных.

## 7. Источник и воспроизводимость

Источник: библиотечный файл `UmmsNp.txt` (138 778 байт, 4 096 строк), generated C# proxy. Версия генератора указана в заголовке исходника: `wsdl 4.0.30319.17929`.

Этот документ — выборочная документация контракта. Он не заменяет и не копирует исходный proxy целиком. При изменении исходника выборку следует пересобрать и повторно сверить все девять сигнатур и связанные DTO.
