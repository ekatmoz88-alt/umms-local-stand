import { useState } from "react";

export default function SoapPlayground({ operations, xmlPayloads }) {
  const [selOp, setSelOp] = useState("searchPersonFile");
  const [reqXml, setReqXml] = useState("");
  const [respXml, setRespXml] = useState("");
  const [status, setStatus] = useState(null);
  const [copied, setCopied] = useState(false);

  const ns = "http://schemas." + "xmlsoap.org/soap/envelope/";
  const defaultXml = `<soapenv:Envelope xmlns:soapenv="${ns}" xmlns:np="http://fms.gov.ru">\n  <soapenv:Body>\n    <np:${selOp}>${xmlPayloads[selOp] ?? ""}${xmlPayloads[selOp] ? "\n    " : ""}</np:${selOp}>\n  </soapenv:Body>\n</soapenv:Envelope>`;
  const currentXml = reqXml || defaultXml;

  const send = async () => {
    setRespXml("Отправка в /api/mock...");
    const r = await fetch("/api/mock", { method: "POST", headers: { "Content-Type": "text/xml; charset=utf-8" }, body: currentXml });
    setStatus(r.status);
    setRespXml(await r.text());
  };
  const b = (a) => ({ padding: "6px 12px", borderRadius: "8px", border: a ? "1px solid #f59e0b" : "1px solid #555", background: "transparent", color: "inherit", cursor: "pointer" });

  return (
    <section className="section" id="sandbox">
      <div className="section-heading compact"><div><div className="eyebrow">02.5 — LIVE SOAP PLAYGROUND</div><h2>Интерактивный <em>SOAP Mock (/api/mock)</em></h2></div></div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", marginBottom: "12px" }}>
        {operations.map(([, n]) => <button key={n} type="button" style={b(selOp === n)} onClick={() => { setSelOp(n); setReqXml(""); setRespXml(""); }}>{n}</button>)}
      </div>
      <div style={{ display: "flex", justifyContent: "flex-end", gap: "8px", marginBottom: "8px" }}>
        <button type="button" style={b(true)} onClick={send}>▶ Отправить в Mock</button>
        <button type="button" style={b(copied)} onClick={() => { navigator.clipboard.writeText(currentXml); setCopied(true); setTimeout(() => setCopied(false), 1800); }}>{copied ? "Скопировано ✓" : "Скопировать XML"}</button>
      </div>
      <textarea value={currentXml} onChange={e => setReqXml(e.target.value)} rows={10} style={{ width: "100%", padding: "14px", border: "1px solid #555", borderRadius: "10px", background: "transparent", color: "inherit", fontFamily: "monospace", fontSize: "13px" }} />
      {respXml && <div style={{ marginTop: "12px" }}><small style={{ color: status === 200 ? "#10b981" : "#ef4444" }}>Ответ сервера (HTTP {status}):</small><pre style={{ marginTop: "6px", padding: "14px", border: status === 200 ? "1px solid #10b981" : "1px solid #ef4444", borderRadius: "10px", overflowX: "auto", whiteSpace: "pre-wrap" }}>{respXml}</pre></div>}
    </section>
  );
}
