// BO NHO DEM TRUY VAN (TanStack Query – github.com/TanStack/query, MIT; 22/11/2026) cho cac API CHI DOC: the Hom nay,
// thoi tiet, lich mau, chi tiet dia diem. Mo lai -> hien ngay ban da tai, lam moi nen; lich doi ("lich:doi") -> lam moi
// the Hom nay. networkMode "offlineFirst": mat mang van goi -> service worker tra ban da luu (neu co).
import { QueryClient } from "@tanstack/react-query";

export const hangDoi = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, staleTime: 60 * 1000, refetchOnWindowFocus: false, networkMode: "offlineFirst" },
    mutations: { networkMode: "offlineFirst" },
  },
});

if (typeof window !== "undefined") {
  window.addEventListener("lich:doi", () => hangDoi.invalidateQueries({ queryKey: ["hom_nay"] }));
}
