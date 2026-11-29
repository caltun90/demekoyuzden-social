export const FILM = {
  fig: "Şekil 1",
  title: "TERMOS",
  radius: 250,
  label:
    "Bardak kapaklı paslanmaz çelik bir termos dönüyor; bardak ve tıpa çevrilip açılıyor, sonra dış şişe çıtalarına ayrılıyor ve içinde vakumla ayrılmış parlak iç şişe görünüyor, ardından yeniden birleşiyor.",
  bounds: [
    [-48, 48],
    [-48, 48],
    [0, 300],
  ],
};

export const FIGURE = {
  title: "Termos · içi nasıl?",
  start: { yaw: -30, pitch: 16 },
  label:
    "{parts} parçadan kurulmuş bir termos: bardak kapak, tıpa, dış şişe (gövde çıtaları, omuz halkası, taban) ve içinde ağızdan birleşen parlak iç şişe. Ayrılınca {assemblies} parçaya açılır.",
  keys: [
    { mark: "raised", label: "Dış şişe: gövde, omuz, taban" },
    { mark: "lit", label: "İç şişe: parlak yüzey" },
    { mark: "edge", label: "Kapak: bardak, tıpa" },
  ],
  caption: "{parts} dışbükey parça. İki şişe yalnızca ağızda birleşir; aradaki boşluk vakumdur.",
};

export const FEATURE_DEFAULTS = { cup: 0, stopper: 0 };

export const FEATURE_KEYS = [
  { key: "c", channel: "cup", name: "bardak", unit: "", values: [0, 1], ease: 0.3, verb: "bardağı açar" },
  { key: "t", channel: "stopper", name: "tıpa", unit: "", values: [0, 1], ease: 0.3, verb: "tıpayı açar" },
];

const clamp01 = (x) => Math.max(0, Math.min(1, x));

export function featureValues(s, values) {
  return {
    ...values,
    "cup.turn": -160 * clamp01(s.cup * 2),
    "cup.lift": 160 * clamp01(s.cup * 2 - 1),
    "stopper.turn": -200 * clamp01(s.stopper * 2),
    "stopper.lift": 52 * clamp01(s.stopper * 2 - 1),
  };
}

export function featureTravel(a, b) {
  return Math.max(Math.abs(b.cup - a.cup) * 200, Math.abs(b.stopper - a.stopper) * 140);
}
