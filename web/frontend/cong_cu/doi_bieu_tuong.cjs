// CONG CU 1 LAN (01/12/2026): thay emoji-lam-bieu-tuong bang <BT> / bt() trong src/*.jsx - dung CAY CU PHAP Babel (khong
// doan bang bieu thuc chinh quy) nen khong dung vao chuoi, template, chu thich, bieu thuc chinh quy.
//   (A) JSXText chua emoji CO trong BANG (src/bieu_tuong.jsx)              -> <BT e="E" />
//   (B) con JSX {_t("E ...")} / {t("E ...")} (chuoi bat dau bang emoji do) -> {bt(_t("E ..."))}  (giu khoa dich)
// Emoji khong co trong BANG (cam xuc nhat ky, ⭐ danh dau, → ✓ ✕ ★ ...) giu nguyen.
// CHAY (tu web/frontend):  node cong_cu/doi_bieu_tuong.cjs          (xem truoc)
//                          node cong_cu/doi_bieu_tuong.cjs --ghi    (ghi tep)
const fs = require("fs");
const path = require("path");
const parser = require("@babel/parser");
const traverse = require("@babel/traverse").default;

const SRC = path.join(__dirname, "..", "src");
const nguon_bt = fs.readFileSync(path.join(SRC, "bieu_tuong.jsx"), "utf8");
const BANG = new Set([...nguon_bt.split("export const BANG")[1].split("};")[0].matchAll(/"([^"\s]+)":\s*[A-Z]/g)].map((m) => m[1]));
const EM = /(?:\p{Extended_Pictographic}|[ℹ←-⇿⌀-⏿☀-➿⬀-⯿⠀-⣿])️?(?:‍\p{Extended_Pictographic}️?)*/gu;   // + Braille (tay keo ⠿), chuoi ZWJ
const chuan = (e) => e.replace(/️/g, "");
const GHI = process.argv.includes("--ghi");
const BO_QUA = new Set(["✕", "⏹"]);                // chi dung tay (nut dong chi co ✕ can giu ten cho trinh doc man hinh)
for (const e of BO_QUA) BANG.delete(e);

let tong = 0;
for (const ten of fs.readdirSync(SRC).filter((f) => f.endsWith(".jsx") && f !== "bieu_tuong.jsx").sort()) {
  const f = path.join(SRC, ten);
  const s = fs.readFileSync(f, "utf8");
  const ast = parser.parse(s, { sourceType: "module", plugins: ["jsx"] });
  const sua = [];                                  // [bat dau, ket thuc, chuoi moi, kieu]
  traverse(ast, {
    JSXText(p) {
      const raw = s.slice(p.node.start, p.node.end);
      for (const m of raw.matchAll(EM)) {
        if (BANG.has(chuan(m[0]))) sua.push([p.node.start + m.index, p.node.start + m.index + m[0].length, `<BT e="${chuan(m[0])}" />`, "A"]);
      }
    },
    JSXExpressionContainer(p) {
      const cha = p.parent;
      if (!cha || !(cha.type === "JSXElement" || cha.type === "JSXFragment")) return;      // chi CON JSX, khong thuoc tinh
      const e = p.node.expression;
      if (e?.type !== "CallExpression" || e.callee.type !== "Identifier" || !["_t", "t"].includes(e.callee.name)) return;
      const a = e.arguments[0];
      if (a?.type !== "StringLiteral") return;
      const m = a.value.match(/^(?:\p{Extended_Pictographic}|[ℹ←-⇿⌀-⏿☀-➿⬀-⯿])️?(?:‍\p{Extended_Pictographic}️?)*/u);
      if (m && BANG.has(chuan(m[0]))) sua.push([e.start, e.end, `bt(${s.slice(e.start, e.end)})`, "B"]);
    },
  });
  if (!sua.length) continue;
  sua.sort((x, y) => y[0] - x[0]);
  let moi = s;
  for (const [a, b, c] of sua) moi = moi.slice(0, a) + c + moi.slice(b);
  const can = new Set();
  if (sua.some((x) => x[3] === "A")) can.add("BT");
  if (sua.some((x) => x[3] === "B")) can.add("bt");
  const co = moi.match(/import \{([^}]*)\} from "\.\/bieu_tuong\.jsx";/);
  if (co) co[1].split(",").map((x) => x.trim()).forEach((x) => can.delete(x));
  if (can.size) {                                  // chen sau cau import cuoi cung (lay vi tri tu cay cu phap)
    const imp = parser.parse(moi, { sourceType: "module", plugins: ["jsx"] }).program.body.filter((x) => x.type === "ImportDeclaration");
    const vt = imp.length ? imp[imp.length - 1].end : 0;
    moi = moi.slice(0, vt) + `${vt ? "\n" : ""}import { ${[...can].sort().join(", ")} } from "./bieu_tuong.jsx";${vt ? "" : "\n"}` + moi.slice(vt);
  }
  parser.parse(moi, { sourceType: "module", plugins: ["jsx"] });          // kiem tra van dung cu phap
  tong += sua.length;
  console.log(`== ${ten}: ${sua.length} (A ${sua.filter((x) => x[3] === "A").length}, B ${sua.filter((x) => x[3] === "B").length})`);
  if (GHI) fs.writeFileSync(f, moi, "utf8");
}
console.log("TONG", tong, GHI ? "(da ghi)" : "(xem truoc)");
