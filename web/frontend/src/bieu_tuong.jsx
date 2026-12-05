// BIEU TUONG SVG (01/12/2026, web/DESIGN.md "Còn nợ"): thay emoji dang lam bieu tuong bang bo Lucide (lucide-react,
// giay phep ISC) - MOT net, MOT co, theo mau chu (currentColor), an voi trinh doc man hinh (nhan chu di kem da noi nghia).
//   <BT e="📍" />      -> bieu tuong cua emoji do (emoji chua co trong BANG -> giu nguyen emoji, khong vo gi)
//   bt(_t("🔎 Tìm"))   -> tach emoji DAU chuoi (da dich) thanh bieu tuong + phan chu con lai -> GIU NGUYEN khoa dich
// Emoji la NOI DUNG (cam xuc nhat ky 😍, co ⭐ danh dau o tot nhat...) va ky tu chu (→ ✓ ✕ ★) khong nam trong BANG.
import {
  AlarmClock, Backpack, Ban, Banknote, BedDouble, BookOpen, Bot, Building2, Bus, CalendarDays, Camera, Car,
  CarTaxiFront, ChartColumn, CircleCheck, CircleHelp, CircleX, ClipboardList, CloudRain, CloudSun, CloudSunRain, Coins,
  Compass, CreditCard, Dices, Download, Drama, Earth, Eye, EyeOff, FerrisWheel, FileText, FolderOpen, Footprints, Frame,
  Flower2, Palette, Globe, Hand, Handshake, Heart, History, Hotel, Hourglass, House, Image, Import, Info, Landmark, Languages,
  Leaf, Lightbulb, Link, Lock, Luggage, Map, MapPin, Megaphone, MessageCircle, Mic, Microscope, Moon, Mountain,
  MountainSnow, NotebookPen, Package, PartyPopper, Pencil, PenLine, Pin, Plane, PlaneTakeoff, Plus, Printer, RefreshCw,
  Repeat, Route, Ruler, Sailboat, Save, Scale, ScrollText, Search, Settings, Ship, ShoppingBag, ShoppingBasket,
  Siren, Smartphone, Soup, Sparkles, Sprout, Star, Store, Sun, SunMoon, Sunrise, Sunset, Target, Thermometer, ThumbsDown,
  ThumbsUp, Ticket, Timer, TrainFront, Trash2, TreePalm, Trees, TrendingUp, TriangleAlert, Trophy, Umbrella, Upload,
  User, Users, UtensilsCrossed, Volume2, Vote, Wallet, WifiOff, Wrench, Zap, Bike, Bell, CloudLightning, CloudSnow,
  Cloud, CloudFog, Flame, Tag, Shield, CornerDownRight, CircleStop, X, Waves, ArrowUpDown, SendHorizontal, Award, Circle, Droplets,
  Maximize2, Minimize2, Undo2, GripVertical, RotateCcw, ArrowLeftRight, Expand, SquareCheck, Square, Coffee,
  CornerDownLeft, BatteryLow, LifeBuoy, BadgePlus, Menu, Hospital, Pill, Fuel, Toilet, PlugZap, ShieldCheck, Accessibility,
} from "lucide-react";

// tim DAC (da luu / da chon) - Lucide chi co tim net; to day bang mau chu
const TimDay = (p) => <Heart {...p} fill="currentColor" />;

// khoa: emoji BO bien the U+FE0F (xem chuan())
export const BANG = {
  "📍": MapPin, "🧭": Compass, "⚠": TriangleAlert, "✅": CircleCheck, "➕": Plus, "🏨": Hotel, "📅": CalendarDays,
  "🗓": CalendarDays, "🔎": Search, "🔍": Search, "🍜": Soup, "✏": Pencil, "👎": ThumbsDown, "👍": ThumbsUp,
  "✨": Sparkles, "🗺": Map, "💰": Wallet, "⬇": Download, "🗑": Trash2, "🚶": Footprints, "🔊": Volume2, "⚖": Scale,
  "🚕": CarTaxiFront, "🕘": History, "💡": Lightbulb, "📝": NotebookPen, "🤖": Bot, "🚌": Bus, "✈": Plane,
  "📥": Import, "💬": MessageCircle, "🎟": Ticket, "🎫": Ticket, "💾": Save, "🎤": Mic, "❓": CircleHelp, "❔": CircleHelp,
  "🗳": Vote, "🔄": RefreshCw, "ℹ": Info, "📢": Megaphone, "🌦": CloudSunRain, "📊": ChartColumn, "❌": CircleX,
  "❤": TimDay, "💚": TimDay, "🤍": Heart, "🎭": Drama, "👥": Users, "👪": Users, "👯": Users, "💱": Coins, "📷": Camera, "📸": Camera,
  "🔁": Repeat, "🌅": Sunrise, "🌇": Sunset, "🗣": Languages, "⏳": Hourglass, "📖": BookOpen, "✍": PenLine,
  "💸": Banknote, "💵": Banknote, "📋": ClipboardList, "🚗": Car, "⛔": Ban, "🚫": Ban, "⚡": Zap, "🛫": PlaneTakeoff,
  "📄": FileText, "☔": Umbrella, "☂": Umbrella, "🚆": TrainFront, "🖨": Printer, "🎉": PartyPopper, "🔬": Microscope,
  "🗂": FolderOpen, "🛣": Route, "🛏": BedDouble, "🔔": Bell, "🔗": Link, "🔒": Lock, "🌧": CloudRain, "🌱": Sprout,
  "🛠": Wrench, "🔧": Wrench, "🖼": Palette, "🏖": TreePalm, "🏝": Leaf, "👋": Hand, "🛍": ShoppingBag, "🌐": Globe,
  "🌍": Earth, "🌓": SunMoon, "🛵": Bike, "⛴": Ship, "🛶": Sailboat, "🏠": House, "⏰": AlarmClock, "👤": User,
  "📏": Ruler, "📴": WifiOff, "⏱": Timer, "🕒": Timer, "📦": Package, "💳": CreditCard, "🚨": Siren, "🎒": Backpack,
  "📤": Upload, "🏛": Landmark, "🏯": Landmark, "⛩": Flower2, "🌳": Trees, "🌉": Building2, "🎡": FerrisWheel,
  "⛰": Mountain, "🏔": MountainSnow, "☀": Sun, "🌙": Moon, "⚙": Settings, "🧳": Luggage, "🌡": Thermometer,
  "🎯": Target, "📌": Pin, "🏪": Store, "📈": TrendingUp, "📜": ScrollText, "🎲": Dices, "🤝": Handshake,
  "🙈": EyeOff, "👁": Eye, "🏆": Trophy, "📱": Smartphone, "🍽": UtensilsCrossed, "🌤": CloudSun, "🌄": Image,
  // thoi tiet + chip may chu gui (web/backend, ung_dung)
  "⛈": CloudLightning, "🌨": CloudSnow, "☁": Cloud, "🌫": CloudFog, "⛅": CloudSun, "🌊": Waves, "🔥": Flame,
  "👨‍👩‍👧": Users, "👨‍👩‍👧‍👦": Users, "🏷": Tag, "🛡": Shield, "💑": Heart, "👉": CornerDownRight, "↕": ArrowUpDown, "💯": Award, "⬜": Circle, "💧": Droplets,
  // chi dung qua <BT e="..."> o cho da chon (khong doi ✕ trong cau chu)
  "✕": X, "⏹": CircleStop, "➤": SendHorizontal, "⤢": Maximize2, "⤡": Minimize2, "↩": Undo2,
  // 01/12/2026: tay keo dong thoi gian, lam lai, doi chieu, toan man hinh, viec da / chua xong, tu do (nghi, ca phe), Enter
  // de ghi, hoi met, khan cap
  "⠿": GripVertical, "↺": RotateCcw, "⇄": ArrowLeftRight, "⛶": Expand, "☑": SquareCheck, "☐": Square, "⏸": Coffee, "☕": Coffee, "🏥": Hospital, "💊": Pill, "🏧": Banknote, "⛽": Fuel, "🚻": Toilet, "🔌": PlugZap, "👮": ShieldCheck, "♿": Accessibility,
  "↵": CornerDownLeft, "😮‍💨": BatteryLow, "🆘": LifeBuoy, "🆕": BadgePlus, "☰": Menu,
};

const chuan = (e) => String(e || "").replace(/️/g, "");
// emoji DAU chuoi (co the kem U+FE0F, chuoi ZWJ) + khoang trang sau no
const DAU = /^\s*((?:\p{Extended_Pictographic}|[ℹ←-⇿⌀-⏿☀-➿⬀-⯿])️?(?:‍\p{Extended_Pictographic}️?)*)\s*/u;

// ghim ban do Leaflet (chuoi HTML, khong nhan thanh phan React): Lucide "hotel" dung san (renderToStaticMarkup)
export const SVG_KHACH_SAN = '<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 22v-6.57"/><path d="M12 11h.01"/><path d="M12 7h.01"/><path d="M14 15.43V22"/><path d="M15 16a5 5 0 0 0-6 0"/><path d="M16 11h.01"/><path d="M16 7h.01"/><path d="M8 11h.01"/><path d="M8 7h.01"/><rect x="4" y="2" width="16" height="20" rx="2"/></svg>';

export const coBieuTuong = (e) => Boolean(BANG[chuan(e)]);

export function BT({ e, className = "" }) {
  const I = BANG[chuan(e)];
  if (!I) return e ? <span aria-hidden="true">{e}</span> : null;
  return <I className={`bt${className ? ` ${className}` : ""}`} aria-hidden="true" focusable="false" strokeWidth={1.9} />;
}

// MOI emoji (ca chuoi ZWJ) o bat ky vi tri nao; them khoi Braille (tay keo ⠿)
const MOI = /(?:\p{Extended_Pictographic}|[ℹ←-⇿⌀-⏿☀-➿⬀-⯿⠀-⣿])️?(?:‍\p{Extended_Pictographic}️?)*/gu;

// tach emoji CO trong BANG o giua cau -> [chu, <BT>, chu ...]; khong co -> null
function tach(s) {
  const ra = [];
  let i = 0;
  for (const m of s.matchAll(MOI)) {
    if (!BANG[chuan(m[0])]) continue;
    if (m.index > i) ra.push(s.slice(i, m.index));
    ra.push(<BT key={m.index} e={m[0]} />);
    i = m.index + m[0].length;
  }
  if (!ra.length) return null;
  if (i < s.length) ra.push(s.slice(i));
  return ra;
}

// chuoi (da dich) co emoji trong BANG -> bieu tuong SVG; emoji dau chuoi + khoang trang -> [bieu tuong, " ", con lai].
// 01/12/2026: doi ca emoji GIUA cau (vd “bấm “💾 Lưu vào tài khoản””). Khong co emoji nao trong BANG -> tra nguyen chuoi.
export function bt(s) {
  if (typeof s !== "string") return s;
  const m = s.match(DAU);
  const dau = m && BANG[chuan(m[1])];
  const con = dau ? s.slice(m[0].length) : s;
  const giua = tach(con);
  if (!dau && !giua) return s;
  // MOT span bao ca bieu tuong + chu: trong nhan dang luoi (label display:grid) khong bi tach thanh 2 hang
  return <span className="bt-chu">{dau ? <BT e={m[1]} /> : null}{dau ? " " : null}{giua || con}</span>;
}

// bo emoji (co trong BANG) o MOI vi tri - cho title / aria-label / placeholder / <option> (chi nhan chuoi)
export function boBieuTuong(s) {
  if (typeof s !== "string") return s;
  return s.replace(MOI, (e) => (BANG[chuan(e)] ? "" : e)).replace(/([“(])\s+/g, "$1").replace(/\s{2,}/g, " ").trim();
}
