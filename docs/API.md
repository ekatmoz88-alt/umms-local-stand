# API Reference: UMMS — контракт клиентского SOAP proxy

**Версия:** 1.0 (Восстановленный контракт)  
**Протокол:** SOAP 1.1  
**Стиль:** Document/Literal Wrapped  
**Namespace (Сервис):** `http://ws.np.integration.umms.gov.ru/`  
**Namespace (Бизнес-данные):** `http://umms.fms.gov.ru/integration/np`  

> **Примечание:** Названия системы и организаций обезличены в соответствии с политикой конфиденциальности (NDA). Документ демонстрирует навыки анализа бинарных контрактов (Reverse Engineering), работы с SOAP и написания API-документации.

## 1. Общее описание
Данный API используется клиентскими приложениями (WPF) для взаимодействия с центральным сервером Legacy System (UMMS). API предназначено для поиска лиц, оформления документов и ведения учета.

**Локальный тестовый стенд:** `http://127.0.0.1:8099/mock`  
*(Имитирует сервер для локальной разработки и тестирования)*

---

## 2. Ключевые операции

### 2.1. Поиск досье (`searchPersonFile`)
Ищет записи о гражданах по заданным критериям.

*   **Метод:** `POST`
*   **Endpoint:** `/mock`
*   **Аргумент:** `arg0` (тип: `searchPersonFileArg0`)
*   **Возвращает:** `searchPersonFileResponseReturn` (обертка над `SearchResposeType`)

#### Пример запроса:
```xml
<soap:Body>
  <searchPersonFile xmlns="http://ws.np.integration.umms.fms.gov.ru/">
    <arg0>
      <in>
        <PersonParams>
          <fio>Иванов</fio>
        </PersonParams>
        <maxItems>100</maxItems>
        <startPosition>0</startPosition>
      </in>
    </arg0>
  </searchPersonFile>
</soap:Body>
