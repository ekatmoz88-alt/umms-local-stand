# Reverse Engineering & Mocking: Legacy SOAP System (UMMS)

[![Local SOAP stand CI](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ekatmoz88-alt/umms-local-stand/actions/workflows/tests.yml) 
[![Live Demo](https://img.shields.io/badge/Vercel-Live-black?logo=vercel)](https://umms-local-stand.vercel.app)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)]()
[![C#](https://img.shields.io/badge/C%23-WPF-green.svg)]()

## 📌 О проекте
Этот репозиторий — результат исследования (Reverse Engineering) устаревшей корпоративной системы на базе C# (WPF) и Java (JAX-WS), которая использовалась для учета документов и миграции. 

**Цель проекта:**
1. Восстановить утраченный SOAP-контракт (WSDL) по декомпилированному C#-клиенту.
2. Создать локальный Mock-сервер на Python для тестирования без доступа к закрытой инфраструктуре.
3. Провести аудит безопасности и задокументировать уязвимости.

> **Обезличивание:** Все реальные названия организаций, ФИО и адреса в проекте заменены на вымышленные (в соответствии с NDA). Проект не подключается к реальным серверам.

## 🛠 Ключевые компетенции (Что было сделано)
*   **Reverse Engineering:** Анализ IL-кода C# (через `ILSpy`) и байт-кода Java (`javap`) для восстановления структуры 14+ SOAP-операций (включая `processS3`, `processS4`, `rollbackS4`).
*   **Разработка Mock-сервера:** Написан локальный SOAP 1.1 сервер (`mock_server.py`), который имитирует ответы реальной системы и обрабатывает XML строго по XSD-схеме.
*   **Документирование API:** Создана спецификация [API.md](docs/API.md) с примерами запросов и ответов.
*   **Аудит безопасности:** Найдены и описаны уязвимости в [security-audit.md](docs/security-audit.md): хардкод ключей шифрования (`"password"`), передача ПДн по HTTP, логирование персональных данных в открытом виде.

## 🚀 Быстрый старт
```bash
# 1. Запуск Mock-сервера (используется только стандартная библиотека Python)
python3 mock_server.py

# 2. Проверка тестов (в другом терминале)
python3 -m unittest discover -s tests -v
