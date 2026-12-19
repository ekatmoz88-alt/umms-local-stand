import { useState } from "react";
import { dtoFields, net8Url } from "./dtoFields";
import WorkstationSimulator from "./WorkstationSimulator";
const contractUrl = "https://github.com/ekatmoz88-alt/umms-local-stand/blob/main/docs/proxy-contract-extract.md";

const operations = [
  ["01", "getAddressDetail", "Детализация адреса", "getaddressdetail"],
  ["02", "getCountryDictionary", "Справочник стран", "getcountrydictionary"],
  ["03", "getDocumentDetail", "Детализация документа", "getdocumentdetail"],
  ["04", "getPersonAddresses", "Адреса лица", "getpersonaddresses"],
  ["05", "getPersonCasesInfo", "Сведения о делах лица", "getpersoncasesinfo"],
  ["06", "getPersonDocuments", "Документы лица", "getpersondocuments"],
  ["07", "issueNewDocument", "Оформление нового документа", "issuenewdocument"],
  ["08", "rollbackIssueNewDocument", "Откат оформления", "rollbackissuenewdocument"],
  ["09", "searchPersonFile", "Поиск личного дела", "searchpersonfile"]
];

const checks = [
  ["Unit-тест", "Синтетические записи searchPersonFile"],
  ["Unit-тест", "Экранирование XML-текста в ответе"],
  ["Contract-тест", "SOAP Envelope, namespaces и поля ответа searchPersonFile"]
];

const mockOperations = [
  "searchPersonFile", "getPersonDocuments", "getDocumentDetail",
  "issueNewDocument", "processS2", "processS3", "processS4",
  "rollbackIssueNewDocument", "rollbackS2", "rollbackS3",
  "rollbackS4", "authorize"
];

function Icon({ children }) {
  return <span className="icon" aria-hidden="true">{children}</span>;
}

const xmlPayloads = {
  getAddressDetail: `
      <arg0>
        <in>ADDR-UID-0000-SYNTHETIC-01</in>
      </arg0>`,
  getCountryDictionary: "",
  getDocumentDetail: `
      <arg0>
        <in>DOC-UID-0000-SYNTHETIC-01</in>
      </arg0>`,
  getPersonAddresses: `
      <arg0>
        <in>PERSON-UID-0000-SYNTHETIC-01</in>
      </arg0>`,
  getPersonCasesInfo: `
      <arg0>
        <in>PERSON-UID-0000-SYNTHETIC-01</in>
      </arg0>`,
  getPersonDocuments: `
      <arg0>
        <in>PERSON-UID-0000-SYNTHETIC-01</in>
      </arg0>`,
  issueNewDocument: `
      <arg0>
        <in>
          <basePdd>
            <documentId>DOC-BASE-0001</documentId>
          </basePdd>
          <newPersonData>
            <fio>Синтетический Павел Андреевич</fio>
          </newPersonData>
        </in>
      </arg0>`,
  rollbackIssueNewDocument: `
      <arg0>
        <in>
          <previousPdd>
            <documentId>DOC-BASE-0001</documentId>
          </previousPdd>
          <newPdd>
            <documentId>DOC-NEW-0002</documentId>
          </newPdd>
        </in>
      </arg0>`,
  searchPersonFile: `
      <arg0>
        <in>
          <PersonParams>
            <fio>Синтетический Павел Андреевич</fio>
            <gender>M</gender>
          </PersonParams>
          <DocumentParams>
            <seriesNumber>8888 654321</seriesNumber>
          </DocumentParams>
          <maxItems>10</maxItems>
          <startPosition>0</startPosition>
        </in>
      </arg0>`
};

export default function App() {
  const [q, setQ] = useState("");
  const [selOp, setSelOp] = useState("searchPersonFile");
  const [copied, setCopied] = useState(false);
  const [openOp, setOpenOp] = useState("searchPersonFile");
  const fOps = operations.filter(([, n, l]) => !q || n.toLowerCase().includes(q.toLowerCase()) || l.toLowerCase().includes(q.toLowerCase()));
  const fMocks = mockOperations.filter((n) => !q || n.toLowerCase().includes(q.toLowerCase()));
  return (
    <main>
      <header className="topbar">
        <a className="brand" href="#top"><span className="brand-mark">U</span> UMMS <span className="muted">/ LOCAL STAND</span></a>
        <nav>
          <a href="#scope">Область проверки</a>
          <a href="#operations">Операции</a>
          <a href="#simulator">Макет МС/СС</a>
          <a href={net8Url} target="_blank" rel="noreferrer">.NET 8 код ↗</a>
          <a className="github-link" href="https://github.com/ekatmoz88-alt/umms-local-stand" target="_blank" rel="noreferrer">GitHub <span>↗</span></a>
        </nav>
      </header>

      <section className="hero" id="top">
        <div className="hero-copy">
          <div className="eyebrow"><span className="pulse" /> LOCAL TEST ENVIRONMENT <span className="eyebrow-line" /></div>
          <h1>UMMS SOAP<br /><em>Local Stand</em></h1>
          <p className="lead">Исследование SOAP-контракта и проверка обмена через локальную тестовую заглушку.</p>
          <div className="hero-actions">
            <a className="primary-button" href="https://github.com/ekatmoz88-alt/umms-local-stand" target="_blank" rel="noreferrer">Открыть репозиторий <span>↗</span></a>
            <a className="text-button" href="#scope">Посмотреть устройство <span>↓</span></a>
          </div>
        </div>
        <div className="hero-visual" aria-label="Схема локального SOAP обмена">
          <div className="orbit orbit-one" /><div className="orbit orbit-two" />
          <div className="core"><span>SOAP</span><small>1.1</small></div>
          <div className="node node-client"><b>C#</b><small>proxy</small></div>
          <div className="node node-mock"><b>MOCK</b><small>127.0.0.1</small></div>
          <div className="connector connector-a" /><div className="connector connector-b" />
          <div className="visual-caption">REQUEST <span>→</span> RESPONSE</div>
        </div>
        <div className="hero-foot">
          <span>01 / TECHNICAL INVESTIGATION</span>
          <span>SOAP 1.1 <i>•</i> C# PROXY <i>•</i> PYTHON MOCK</span>
        </div>
      </section>

      <section className="metrics" aria-label="Состав проекта">
        <div><strong>09</strong><span>legacy-методов C# proxy</span></div>
        <div><strong>12</strong><span>обработчиков Python Mock</span></div>
        <div><strong>03</strong><span>Python-теста</span></div>
        <div><strong>0</strong><span>вызовов настоящего сервера</span></div>
      </section>

      <section className="section" id="scope">
        <div className="section-heading">
          <div><div className="eyebrow">01 — SCOPE</div><h2>Что именно<br /><em>проверяется</em></h2></div>
          <p>Стенд принимает SOAP 1.1-запросы на loopback-интерфейсе и возвращает минимальный тестовый ответ. Это проверка транспортного контура, а не реализация UMMS.</p>
        </div>
        <div className="flow">
          <div className="flow-card"><span className="step">01</span><Icon>⌘</Icon><b>C# SOAP proxy</b><small>Сгенерированный клиент</small></div>
          <div className="flow-arrow">→</div>
          <div className="flow-card"><span className="step">02</span><Icon>⇄</Icon><b>SOAP 1.1</b><small>Envelope · Body · Namespace</small></div>
          <div className="flow-arrow">→</div>
          <div className="flow-card accent"><span className="step">03</span><Icon>▣</Icon><b>Python mock</b><small>127.0.0.1:8099/mock</small></div>
          <div className="flow-arrow">→</div>
          <div className="flow-card"><span className="step">04</span><Icon>✓</Icon><b>Test response</b><small>Минимальный SOAP-ответ</small></div>
        </div>
        <div className="scope-note"><span>!</span><p><b>Важно:</b> заглушка работает только на 127.0.0.1. Она не предназначена для публикации в интернет и не содержит бизнес-логики UMMS.</p></div>
      </section>

      <section className="section operations-section" id="operations">
        <div className="section-heading compact">
          <div><div className="eyebrow">02 — CONTRACT MAP</div><h2>Девять legacy SOAP-<em>методов</em></h2></div>
          <p>Этот список восстановлен по доступному C# proxy. Это legacy-набор клиента, а не перечень обработчиков Python Mock.</p>
        </div>
        <input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="Поиск по операциям..." style={{width:"100%",padding:"10px",marginBottom:"14px",borderRadius:"8px",border:"1px solid #666",background:"transparent",color:"inherit"}} />
        <div className="operation-grid">
        {fOps.map(([num, name, label, anchor]) => {
          const isOpen = openOp === name;
          return (
            <div className="operation" key={name} id={`op-${name}`} onClick={() => setOpenOp(isOpen ? null : name)} style={{cursor:"pointer",flexDirection:"column",alignItems:"stretch"}}>
              <div style={{display:"flex",alignItems:"center",gap:"12px"}}>
                <span className="op-num">{num}</span>
                <div style={{flex:1}}><b>{name}</b><small>{label}</small></div>
                <a href={`${contractUrl}#${anchor}`} target="_blank" rel="noreferrer" onClick={e => e.stopPropagation()} title="Контракт">↗</a>
                <span style={{fontSize:"12px",opacity:0.8}}>{isOpen ? "▴" : "▾"}</span>
              </div>
              {isOpen && dtoFields[name] && (
                <div onClick={e => e.stopPropagation()} style={{marginTop:"10px",paddingTop:"10px",borderTop:"1px solid rgba(128,128,128,0.3)",fontSize:"12px"}}>
                  {dtoFields[name].map(([f, t, d]) => (
                    <div key={f} style={{marginBottom:"6px"}}><code>{f}</code> <span style={{opacity:0.7}}>({t})</span> — {d}</div>
                  ))}
                  <a href={net8Url} target="_blank" rel="noreferrer" style={{display:"inline-block",marginTop:"4px",fontWeight:600}}>Открыть реализацию на C# (.NET 8) ↗</a>
                </div>
              )}
            </div>
          );
        })}
        </div>
        <a className="inline-link" href={contractUrl} target="_blank" rel="noreferrer">Читать выборку контракта и DTO <span>↗</span></a>
        <div className="section-heading compact" style={{marginTop: "42px"}}>
          <div><div className="eyebrow">MOCK IMPLEMENTATION</div><h2>12 обработчиков <em>Python Mock</em></h2></div>
          <p>Расширенный набор локальной заглушки. Эти обработчики не следует считать подтверждёнными операциями исходного legacy-сервиса.</p>
        </div>
        <div className="operation-grid">
          {fMocks.map((name, i) => <div className="operation" key={name}><span className="op-num">{String(i + 1).padStart(2, "0")}</span><div><b>{name}</b><small>Python Mock handler</small></div></div>)}
        </div>
      </section>

      <WorkstationSimulator />

      <section className="section" id="sandbox"><div className="section-heading compact"><div><div className="eyebrow">02.5 — SOAP 1.1 BUILDER</div><h2>Конструктор тестового <em>XML-запроса</em></h2></div></div><div style={{display:"flex",flexWrap:"wrap",gap:"8px",marginBottom:"12px"}}>{operations.map(([, name]) => <button key={name} type="button" onClick={() => setSelOp(name)} style={{padding:"6px 12px",borderRadius:"8px",border:selOp===name?"1px solid #f59e0b":"1px solid #555",background:"transparent",color:"inherit",cursor:"pointer"}}>{name}</button>)}</div><div style={{display:"flex",justifyContent:"flex-end",marginBottom:"8px"}}><button type="button" onClick={e => { const xml = e.currentTarget.parentElement.nextSibling.textContent; navigator.clipboard.writeText(xml); setCopied(true); setTimeout(() => setCopied(false), 1800); }} style={{padding:"6px 12px",borderRadius:"8px",border:copied?"1px solid #10b981":"1px solid #666",background:"transparent",color:copied?"#10b981":"inherit",cursor:"pointer"}}>{copied ? "Скопировано ✓" : "Скопировать XML"}</button></div><pre style={{padding:"14px",border:"1px solid #555",borderRadius:"10px",overflowX:"auto"}}>{`<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:np="http://fms.gov.ru">\n  <soapenv:Body>\n    <np:${selOp}>${xmlPayloads[selOp] ?? ""}${xmlPayloads[selOp] ? "\n    " : ""}</np:${selOp}>\n  </soapenv:Body>\n</soapenv:Envelope>`}</pre></section>
      <section className="section evidence-section" id="evidence">
        <div className="section-heading">
          <div><div className="eyebrow">03 — VALIDATION</div><h2>Проверки и<br /><em>границы доказательств</em></h2></div>
          <p>Сейчас Python-набор содержит два Unit-теста и один Contract-тест. Contract-тест проверяет только структуру ответа searchPersonFile.</p>
        </div>
        <div className="evidence-layout">
          <div className="check-list">
            {checks.map(([name, desc], i) => <div className="check-row" key={name}><span className="check-index">0{i + 1}</span><span className="check-icon">✓</span><div><b>{name}</b><small>{desc}</small></div><span className="check-state">IN TESTS</span></div>)}
          </div>
          <aside className="not-proven">
            <div className="not-proven-head"><span>BOUNDARIES</span><span className="warning-dot" /></div>
            <h3>Не подтверждено</h3>
            <ul>
              <li>Contract-покрытие остальных 11 Mock-обработчиков</li>
              <li>Полная XSD-валидация: достоверная схема не получена</li>
              <li>Совместимость с настоящим сервером UMMS</li>
              <li>Бизнес-правила, авторизация и рабочая сеть</li>
            </ul>
          </aside>
        </div>
        <div className="result-strip"><span className="result-label">CURRENT PYTHON TEST SUITE</span><strong>3 / 3</strong><span>tests passed</span><i>·</i><strong className="zero">0</strong><span>failures</span><small>Локальный прогон unittest; Contract-тест охватывает только searchPersonFile.</small></div>
      </section>

      <section className="section docs-section">
        <div className="section-heading compact">
          <div><div className="eyebrow">04 — PROJECT FILES</div><h2>Документы и <em>исходники</em></h2></div>
          <p>Материалы для повторения проверки и изучения восстановленного контракта.</p>
        </div>
        <div className="docs-grid">
          <a href="https://github.com/ekatmoz88-alt/umms-local-stand/blob/main/README.md" target="_blank" rel="noreferrer"><span>DOC / 01</span><b>README</b><small>Запуск стенда и команды</small><i>↗</i></a>
          <a href={contractUrl} target="_blank" rel="noreferrer"><span>DOC / 02</span><b>Contract extract</b><small>9 операций и связанные DTO</small><i>↗</i></a>
          <a href="https://github.com/ekatmoz88-alt/umms-local-stand/blob/main/docs/test-scope.md" target="_blank" rel="noreferrer"><span>DOC / 03</span><b>Test scope</b><small>Что проверяется и что нет</small><i>↗</i></a>
          <a href="https://github.com/ekatmoz88-alt/umms-local-stand/blob/main/docs/test-protocol.md" target="_blank" rel="noreferrer"><span>DOC / 04</span><b>Test protocol</b><small>Форма фиксации результатов</small><i>↗</i></a>
        </div>
      </section>

      <footer>
        <a className="brand" href="#top"><span className="brand-mark">U</span> UMMS <span className="muted">/ LOCAL STAND</span></a>
        <span>Independent technical investigation · Local mock only</span>
        <a href="https://github.com/ekatmoz88-alt/umms-local-stand" target="_blank" rel="noreferrer">SOURCE ON GITHUB ↗</a>
      </footer>
    </main>
  );
}
