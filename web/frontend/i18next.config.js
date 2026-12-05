// CAU HINH i18next-cli (github.com/i18next/i18next-cli, MIT; 22/11/2026): quet chuoi giao dien trong src -> src/locales.
//   npx i18next-cli extract     them khoa moi (vi.json: khoa = chu tieng Viet; en.json: KHONG them cho trong -> i18next tu
//                               hien tieng Viet khi chua dich)
//   npx i18next-cli status en   liet ke chuoi chua co ban tieng Anh
// Khoa dong (vd t(nhan) voi nhan lay tu mang) khong quet duoc -> removeUnusedKeys: false de khong xoa ban dich cua chung.
import { defineConfig } from "i18next-cli";

export default defineConfig({
  locales: ["vi", "en"],
  extract: {
    input: ["src/**/*.{js,jsx}"],
    ignore: ["src/locales/**"],
    output: "src/locales/{{language}}.json",
    defaultNS: false,
    functions: ["t", "_t", "tt", "*.t"],
    keySeparator: false,
    nsSeparator: false,
    primaryLanguage: "vi",
    omitMissingKeys: ["en"],
    removeUnusedKeys: false,
    sort: true,
    indentation: 2,
  },
  status: { ignoreKeys: ["Wikimedia Commons"] },          // ten rieng - giong nhau o 2 ngon ngu
});
