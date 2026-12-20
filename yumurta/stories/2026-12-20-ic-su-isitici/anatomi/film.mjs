export const FILM = {
  fig: "Şekil 3",
  title: "SU ISITICISI",
  radius: 205,
  label:
    "Çelik bir su ısıtıcısı dönüyor; tabanı aşağı inince düz plakanın altındaki bakır rezistans görünüyor, sapın yan kapağı kayınca içindeki buhar kanalı ve kanalın dibindeki iki metalli disk görünüyor, disk ters dönüp kırmızı kolu itiyor, sonra kapak, ağız, gövde çıtaları, sap ve taban ayrılıyor, ardından yeniden birleşiyor.",
  bounds: [
    [-107, 140],
    [-90, 90],
    [0, 242],
  ],
};

export const FIGURE = {
  title: "Su ısıtıcısı · içi nasıl?",
  start: { yaw: -30, pitch: 16 },
  label:
    "{parts} parçadan kurulmuş bir su ısıtıcısı: güç tabanı ve soket direği, plastik etek, alt kapak, bakır rezistans, düz taban plakası, su, çelik gövde, ağız, kapak, sap gövdesi, buhar kanalı, iki metalli disk, itici ve açma-kapama kolu. Ayrılınca {assemblies} parçaya açılır.",
  keys: [
    { mark: "raised", label: "Gövde: taban, etek, çelik çıtalar, kapak, ağız" },
    { mark: "lit", label: "Isıtma: rezistans, düz plaka, su" },
    { mark: "edge", label: "Kapatma: buhar kanalı, iki metalli disk, kol" },
  ],
  caption: "{parts} dışbükey parça. Buhar sapın içindeki kanaldan diske iner; disk ters dönünce kol elektriği keser.",
};

export const FEATURE_DEFAULTS = { under: 0, cover: 0, snap: 0 };

export const FEATURE_KEYS = [
  { key: "u", channel: "under", name: "taban", unit: "", values: [0, 1], ease: 0.3, verb: "tabanı indirir" },
  { key: "k", channel: "cover", name: "sap kapağı", unit: "", values: [0, 1], ease: 0.3, verb: "sap kapağını açar" },
  { key: "d", channel: "snap", name: "disk", unit: "", values: [0, 1], ease: 0.15, verb: "diski çevirir" },
];

const clamp01 = (x) => Math.max(0, Math.min(1, x));

export function featureValues(s, values) {
  const u = clamp01(s.under);
  return {
    ...values,
    "base.drop": 95 * clamp01(u * 1.6),
    "cover.drop": 60 * clamp01(u * 1.6 - 0.3),
    "element.drop": 34 * clamp01(u * 1.6 - 0.6),
    "spine.right.reveal": 42 * clamp01(s.cover),
    "disc.snap": 2.2 * clamp01(s.snap * 2),
    lever: 24 * clamp01(s.snap * 2 - 1),
  };
}

export function featureTravel(a, b) {
  return Math.max(Math.abs(b.under - a.under) * 95, Math.abs(b.cover - a.cover) * 42, Math.abs(b.snap - a.snap) * 12);
}
