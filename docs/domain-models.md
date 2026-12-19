# Доменная модель шлюза UMMS (Common.Data.Models.Umms)

Сводка 9 доменных сущностей, восстановленных из декомпилированной сборки `Common.Data` (2014), и их типизированная реализация в `dotnet-client/UmmsDomainModels.cs` (.NET 8).

| Модель | Назначение | Ключевые поля и коллекции |
| :--- | :--- | :--- |
| `UmmsPersonModel` | Карточка физлица | `Id`, `PersonId`, `Name`, `DateOfBirth`, `DateOfDeath`, `PlaceOfBirth`, `LastIssuedDocument`, `HidingAttribute`, `Created` |
| `UmmsCaseModel` | Учётное / миграционное дело | `Id`, `UmmsCaseId`, `Number`, `FinishDate`, `Status`, `StatusDate`, `CaseType` |
| `UmmsDocumentModel` | Центральный агрегат документа | `Id`, `DocumentId`, `Date`, `FactDate`, `Type`, `Series`, `Number`, `IssuerCode`, `Issuer`, `Reason`, `IsUpToDate`, ФИО, `Operations`, `Children`, `Signals`, `Maritals`, `PrevDocuments` |
| `UmmsAddressModel` | Адресная регистрация | `Id`, `UmmsAddressId`, `AddressType`, `AddressFrom`, `AddressTo`, `Address`, `Signals` |
| `UmmsSignalModel` | Сигнал / сторожевая отметка | `Period`, `Content`, `Message`, `Type` |

| `UmmsPreviousDocModel` | Ранее выданный документ | `AuthorityCode`, `DocumentType`, `Series`, `Number`, `IssuedDate` |
| `UmmsMaritalModel` | Сведения о браке | `AuthorityOrgan`, `Name`, `BirthDate`, `DocumentNumber`, `DateFrom`, `DateTo` |
| `UmmsDocumentOperationModel` | Операция по документу | `Date`, `Type` |
| `UmmsChildModel` | Сведения о ребёнке | `Name`, `BirthDate` |

## Findings: выявленные особенности и дефекты легаси-реализации (2014)

1. **Дефект инициализации в конструкторе `UmmsCaseModel`:** в исходном коде `FinishDate = Guid.NewGuid().ToString();` ошибочно записывает случайный UUID в поле даты завершения дела. В `.NET 8` DTO-версии поле исправлено на `DateOnly? FinishDate = null`.
2. **Строковая типизация дат и флагов:** все календарные поля (`DateOfBirth`, `DateOfDeath`, `Date`, `FactDate`, `IssuedDate`, `AddressFrom`, `AddressTo`, `FinishDate`, `StatusDate`) и признак актуальности `IsUpToDate` в оригинале объявлены как `string`. В `UmmsDomainModels.cs` они приведены к `DateOnly?` и `bool`.
3. **Смешение доменного и транспортного слоёв:** `UmmsDocumentModel` напрямую хранит автогенерированные WSDL-объекты `Umms.document` и `Umms.personData` (`using Umms;`). В новой модели доменные `record`-типы полностью изолированы от SOAP-прокси.
