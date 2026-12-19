export const net8Url = "https://github.com/ekatmoz88-alt/umms-local-stand/blob/main/dotnet-client/UmmsSoapClient.cs";
export const dtoFields = {
  "getAddressDetail": [
    [
      "in (arg0)",
      "string",
      "UID адреса (ADDR-UID-0001)"
    ],
    [
      "out.lstAddressSignal[]",
      "SignalInfo[]",
      "Сигналы по адресу"
    ]
  ],
  "getCountryDictionary": [
    [
      "arg0",
      "—",
      "Вызов без параметров"
    ],
    [
      "out[]",
      "dictionary[]",
      "Справочник стран: type, element, value"
    ]
  ],
  "getDocumentDetail": [
    [
      "in (arg0)",
      "string",
      "UID документа (DOC-UID-0001)"
    ],
    [
      "out.lstOperation[]",
      "OperationCase[]",
      "История операций"
    ],
    [
      "out.lstChildren[]",
      "personDocument[]",
      "Сведения о детях"
    ],
    [
      "out.lstMaritalInfo[]",
      "MaritalInfo[]",
      "Брак / расторжение"
    ],
    [
      "out.militaryStatus",
      "bool",
      "Воинская обязанность"
    ]
  ],
  "getPersonAddresses": [
    [
      "in (arg0)",
      "string",
      "UID персоны (PERSON-UID-0001)"
    ],
    [
      "out.itemCount",
      "int",
      "Число адресов"
    ],
    [
      "out.lstPersonAddress[]",
      "PersonAddressType[]",
      "Тип регистрации, адрес, период"
    ]
  ],
  "getPersonCasesInfo": [
    [
      "in (arg0)",
      "string",
      "UID персоны (PERSON-UID-0001)"
    ],
    [
      "out.declarantCaseInfo[]",
      "caseInfo[]",
      "Дела заявителя"
    ],
    [
      "out.nonDeclarantCaseInfo[]",
      "caseInfo[]",
      "Дела с иной ролью"
    ]
  ],
  "getPersonDocuments": [
    [
      "in (arg0)",
      "string",
      "UID персоны (PERSON-UID-0001)"
    ],
    [
      "out.itemCount",
      "int",
      "Число документов"
    ],
    [
      "out.lstPersonDocument[]",
      "personDocument[]",
      "Связка personData и document"
    ]
  ],
  "issueNewDocument": [
    [
      "in.basePdd",
      "personDocument",
      "Документ-основание"
    ],
    [
      "in.livingRegistrationAddress",
      "russianAddress",
      "Адрес регистрации по МЖ"
    ],
    [
      "in.newPersonData",
      "personData",
      "Новые данные гражданина"
    ],
    [
      "out.newPdd",
      "personDocument",
      "Оформленный документ и дело"
    ]
  ],
  "rollbackIssueNewDocument": [
    [
      "in.previousPdd",
      "personDocument",
      "Восстанавливаемый документ"
    ],
    [
      "in.newPdd",
      "personDocument",
      "Аннулируемый документ"
    ],
    [
      "out.issueNewPddCaseInfo",
      "caseInfo",
      "Статус отката в БД ИР"
    ]
  ],
  "searchPersonFile": [
    [
      "in.PersonParams",
      "PersonParams",
      "ФИО, пол (M/F), даты рождения/смерти"
    ],
    [
      "in.DocumentParams[]",
      "DocumentParams[]",
      "Тип, серия/номер, регион, даты (AND)"
    ],
    [
      "in.AddressParams[]",
      "AddressParams[]",
      "Тип адреса, объект, помещение (AND)"
    ],
    [
      "in.maxItems / startPosition",
      "int",
      "Постраничная выборка (100 / 0)"
    ],
    [
      "out.countItems / personFile[]",
      "int / PersonInfoType[]",
      "Число записей и массив досье"
    ]
  ]
};
