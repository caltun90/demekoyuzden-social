export const FILM = {
  fig: "Şekil 2",
  title: "DÜDÜKLÜ TENCERE",
  radius: 320,
  label:
    "Paslanmaz çelik bir düdüklü tencere dönüyor; kapağı inip çevrilerek kilitleniyor, tepedeki ağırlıklı valf buharla kalkıyor, sonra kapak, kırmızı lastik conta, valf, saplar ve gövde çıtaları ayrılıyor ve ortada su görünüyor, ardından yeniden birleşiyor.",
  bounds: [
    [-160, 228],
    [-120, 120],
    [0, 200],
  ],
};

export const FIGURE = {
  title: "Düdüklü tencere · içi nasıl?",
  start: { yaw: -30, pitch: 20 },
  label:
    "{parts} parçadan kurulmuş bir düdüklü tencere: kapsül taban, gövde çıtaları, ağız halkası, su, lastik conta, kapak (tabla, kubbe, etek, sap), ağırlıklı valf ve emniyet valfi. Ayrılınca {assemblies} parçaya açılır.",
  keys: [
    { mark: "raised", label: "Gövde: taban, duvar, ağız halkası, saplar" },
    { mark: "lit", label: "Sızdırmazlık: lastik conta" },
    { mark: "edge", label: "Kapak: valf (düdük), emniyet valfi, sap" },
  ],
  caption: "{parts} dışbükey parça. Conta buharı içeride tutar, valf basıncı ayarlar; su yaklaşık 120 °C'de kaynar.",
};

export const FEATURE_DEFAULTS = { lid: 0, valve: 0 };

export const FEATURE_KEYS = [
  { key: "k", channel: "lid", name: "kapak", unit: "", values: [0, 1], ease: 0.3, verb: "kapağı açar" },
  { key: "v", channel: "valve", name: "valf", unit: "", values: [0, 1], ease: 0.2, verb: "valfi kaldırır" },
];

const clamp01 = (x) => Math.max(0, Math.min(1, x));

export function featureValues(s, values) {
  return {
    ...values,
    "lid.turn": -40 * clamp01(s.lid * 2),
    "lid.lift": 150 * clamp01(s.lid * 2 - 1),
    "valve.lift": 12 * clamp01(s.valve),
  };
}

export function featureTravel(a, b) {
  return Math.max(Math.abs(b.lid - a.lid) * 300, Math.abs(b.valve - a.valve) * 12);
}
