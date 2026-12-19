import { useState } from "react";

const cards = [
  ["01", "Сценарий №1: Поиск и восстановление", "Поиск в ВБД (МС) → выгрузка dat.umms (AES-256) → восстановление в БД ИР", "s1"],
  ["02", "Сценарий №2: Замена документа", "Выгрузка досье → аннулирование старого паспорта и выпуск нового → откат", "s2"],
  ["03", "Сценарий №3: Новое задание (СС → МС)", "Блок «Предыдущий документ» на СС → съёмный носитель → импорт в ИС", "s3"],
  ["04", "Сценарий №4: Новое досье / человек", "Создание досье с нуля или восстановление сведений без выпуска документа", "s4"]
];

export default function WorkstationSimulator() {
  const [open, setOpen] = useState("s1");
  const [fio, setFio] = useState("Синтетический Павел Андреевич");
  const [ok, setOk] = useState(false);

  return (
    <section className="section" id="simulator">
      <div className="section-heading compact">
        <div><div className="eyebrow">02.2 — WORKSTATION SIMULATOR</div><h2>Сценарии <em>№1–№4 (МС и СС)</em></h2></div>
        <p>Нажмите на карточку сценария, чтобы раскрыть параметры шага и протестировать выгрузку.</p>
      </div>
      <div className="operation-grid">
        {cards.map(([num, title, desc, key]) => {
          const active = open === key;
          return (
            <div className="operation" key={key} onClick={() => setOpen(active ? null : key)} style={{cursor:"pointer",flexDirection:"column",alignItems:"stretch"}}>
              <div style={{display:"flex",alignItems:"center",gap:"12px"}}>
                <span className="op-num">{num}</span>
                <div style={{flex:1}}><b>{title}</b><small>{desc}</small></div>
                <span>{active ? "▴" : "▾"}</span>
              </div>
              {active && (
                <div onClick={e => e.stopPropagation()} style={{marginTop:"10px",paddingTop:"10px",borderTop:"1px solid rgba(128,128,128,0.3)",fontSize:"12px"}}>
                  {key === "s1" ? (
                    <>
                      <input value={fio} onChange={e => setFio(e.target.value)} style={{padding:"6px",marginRight:"8px",borderRadius:"6px",border:"1px solid #666",background:"transparent",color:"inherit"}} />
                      <button type="button" onClick={() => setOk(true)} style={{padding:"6px 10px",borderRadius:"6px",border:"1px solid #f59e0b",background:"transparent",color:"inherit",cursor:"pointer"}}>{ok ? "dat.umms (AES-256) ✓" : "Выгрузить dat.umms"}</button>
                    </>
                  ) : (
                    <span>Маршрут: Стационарная станция → съёмный носитель → Мобильная станция → БД ИР → откат.</span>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
