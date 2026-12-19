export default function HeroDiagram() {
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
      <svg viewBox="0 0 360 220" width="100%" style={{ maxWidth: "360px" }} aria-label="Схема обмена SOAP 1.1">
        <defs>
          <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#e5ff3b" stopOpacity="0.2" />
            <stop offset="50%" stopColor="#e5ff3b" stopOpacity="0.9" />
            <stop offset="100%" stopColor="#10b981" stopOpacity="0.4" />
          </linearGradient>
        </defs>
        <line x1="80" y1="110" x2="280" y2="110" stroke="url(#g)" strokeWidth="2" strokeDasharray="5 5" />
        <rect x="20" y="76" width="96" height="68" rx="14" fill="rgba(255,255,255,0.03)" stroke="rgba(255,255,255,0.2)" />
        <text x="68" y="106" textAnchor="middle" fill="#fff" fontSize="14" fontWeight="700">.NET 8</text>
        <text x="68" y="124" textAnchor="middle" fill="#888" fontSize="11">SOAP 1.1</text>
        <rect x="244" y="76" width="96" height="68" rx="14" fill="rgba(229,255,59,0.06)" stroke="#e5ff3b" />
        <text x="292" y="106" textAnchor="middle" fill="#e5ff3b" fontSize="14" fontWeight="700">MOCK</text>
        <text x="292" y="124" textAnchor="middle" fill="#aaa" fontSize="11">/api/mock</text>
        <circle cx="180" cy="110" r="6" fill="#e5ff3b">
          <animate attributeName="r" values="5;10;5" dur="2.2s" repeatCount="indefinite" />
          <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite" />
        </circle>
      </svg>
      <div style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "12px", letterSpacing: "0.08em", opacity: 0.8 }}>
        <span className="pulse" /> <span>ENDPOINT /API/MOCK · READY</span>
      </div>
    </div>
  );
}
