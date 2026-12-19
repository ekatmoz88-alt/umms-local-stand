import { useState } from "react";

const steps = [
  ["C# (.NET 8)", "Асинхронный SOAP 1.1 клиент"],
  ["SOAP 1.1 XML", "Envelope · Body · Namespace"],
  ["Python Mock", "Живой ответ /api/mock (200 / Fault)"],
  ["AES-256", "Контейнер обмена dat.umms"]
];

export default function HeroDiagram() {
  const [i, setI] = useState(0);
  return (
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", gap: "10px" }}>
      {steps.map(([title, note], idx) => (
        <button key={title} type="button" onClick={() => setI(idx)} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "14px 18px", borderRadius: "12px", border: i === idx ? "1px solid #e5ff3b" : "1px solid rgba(255,255,255,0.12)", background: i === idx ? "rgba(229,255,59,0.07)" : "transparent", color: "inherit", cursor: "pointer", fontSize: "15px" }}>
          <strong style={{ color: i === idx ? "#e5ff3b" : "inherit" }}>{title}</strong>
          <span style={{ fontSize: "13px", opacity: 0.7 }}>{note}</span>
        </button>
      ))}
    </div>
  );
}
