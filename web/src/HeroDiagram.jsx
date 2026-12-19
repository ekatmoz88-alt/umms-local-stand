import { useState } from "react";

const nodes = [
  ["01", "C# (.NET 8)", "UmmsSoapClient", "Асинхронный HttpClient + XDocument + CancellationToken без устаревшего SoapHttpClientProtocol."],
  ["02", "SOAP 1.1", "Envelope · Body", "Строгая схема W3C (schemas.xmlsoap.org/soap/envelope/), wrapped-методы и контроль порядка тегов."],
  ["03", "Python Mock", "Vercel /api/mock", "Живая serverless-заглушка: возвращает синтетическое досье (200) или soapenv:Fault (500)."],
  ["04", "AES-256", "dat.umms", "Шифрование контейнера обмена между Мобильной и Стационарной станциями по Сценариям 1–4."]
];

export default function HeroDiagram() {
  const [idx, setIdx] = useState(0);
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "12px", padding: "20px", border: "1px solid rgba(229,255,59,0.28)", borderRadius: "18px", background: "rgba(255,255,255,0.02)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: "12px", opacity: 0.75 }}><span>ARCHITECTURE MAP · НАЖМИТЕ НА УЗЕЛ</span><span style={{ color: "#e5ff3b" }}>● LIVE</span></div>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "10px" }}>
        {nodes.map(([n, title, sub], i) => (
          <button key={n} type="button" onClick={() => setIdx(i)} style={{ textAlign: "left", padding: "14px", borderRadius: "12px", border: idx === i ? "1px solid #e5ff3b" : "1px solid #444", background: idx === i ? "rgba(229,255,59,0.1)" : "transparent", color: "inherit", cursor: "pointer" }}>
            <div style={{ fontSize: "11px", color: idx === i ? "#e5ff3b" : "#888", fontWeight: 700 }}>{n}</div>
            <div style={{ fontSize: "16px", fontWeight: 700, marginTop: "4px" }}>{title}</div>
            <div style={{ fontSize: "12px", opacity: 0.8 }}>{sub}</div>
          </button>
        ))}
      </div>
      <div style={{ padding: "12px 14px", borderRadius: "10px", background: "rgba(0,0,0,0.35)", borderLeft: "3px solid #e5ff3b", fontSize: "13px", lineHeight: 1.45 }}>{nodes[idx][3]}</div>
    </div>
  );
}
