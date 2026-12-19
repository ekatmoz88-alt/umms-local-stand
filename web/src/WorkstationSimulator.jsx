import { useState } from "react";

const sc = [
  ["Сценарий 1: Живой человек", "Поиск в ВБД → выгрузка dat.umms (AES-256) → выпуск нового паспорта → откат."],
  ["Сценарий 2: Мертвый человек", "Выгрузка досье → снятие отметки о смерти → выпуск документа → откат."],
  ["Сценарий 3: История с нуля", "Создание досье со свидетельства о рождении до паспорта → выгрузка и удаление."]
];

export default function WorkstationSimulator() {
  const [tab, setTab] = useState("s");
  const [fio, setFio] = useState("Синтетический Павел Андреевич");
  const [idx, setIdx] = useState(0);
  const [ok, setOk] = useState(false);
  const b = (a) => ({ padding: "6px 12px", borderRadius: "8px", border: a ? "1px solid #f59e0b" : "1px solid #555", background: "transparent", color: "inherit", cursor: "pointer" });

  return (
    <section className="section" id="simulator">
      <div className="section-heading compact">
        <div><div className="eyebrow">02.2 — WORKSTATION SIMULATOR</div><h2>Макет <em>МС и СС</em></h2></div>
      </div>
      <div style={{ display: "flex", gap: "8px", marginBottom: "12px" }}>
        <button type="button" style={b(tab === "s")} onClick={() => setTab("s")}>Поиск и экспорт (МС)</button>
        <button type="button" style={b(tab === "c")} onClick={() => setTab("c")}>Сценарии 1–3 (СС)</button>
      </div>
      <div style={{ padding: "14px", border: "1px solid #555", borderRadius: "10px" }}>
        {tab === "s" ? <>
          <input value={fio} onChange={e => setFio(e.target.value)} style={{ padding: "8px", marginRight: "8px", borderRadius: "6px", border: "1px solid #666", background: "transparent", color: "inherit" }} />
          <button type="button" style={b(ok)} onClick={() => setOk(true)}>{ok ? "dat.umms (AES-256) ✓" : "Экспорт в СС"}</button>
          <p style={{ marginTop: "8px", marginBottom: 0 }}><small>{fio} · Паспорт 8888 654321</small></p>
        </> : <>
          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginBottom: "8px" }}>
            {sc.map(([n], i) => <button key={n} type="button" style={b(idx === i)} onClick={() => setIdx(i)}>{n}</button>)}
          </div>
          <p style={{ margin: 0 }}>{sc[idx][1]}</p>
        </>}
      </div>
    </section>
  );
}
