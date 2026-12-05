import React from "react";
import { createRoot } from "react-dom/client";
import "leaflet/dist/leaflet.css";
// Be Vietnam Pro TU LUU trong app (01/12/2026): khong goi Google Fonts (khong lo IP nguoi dung, PWA ngoai tuyen van co
// phong); moi tep CSS chua ca bo chu tieng Viet (unicode-range -> trinh duyet chi tai bo can dung)
import "@fontsource/be-vietnam-pro/400.css";
import "@fontsource/be-vietnam-pro/500.css";
import "@fontsource/be-vietnam-pro/600.css";
import "@fontsource/be-vietnam-pro/700.css";
// Literata 600 (01/12/2026, web/DESIGN.md): CHI cho ten dia danh + tieu de trang (giong sach huong dan du lich in)
import "@fontsource/barlow-condensed/500.css";
import "@fontsource/barlow-condensed/600.css";
import "@fontsource/barlow-condensed/700.css";
import "./styles.css";
import App from "./App.jsx";
import { QueryClientProvider } from "@tanstack/react-query";
import { hangDoi } from "./truy_van.js";

// PWA: chi dang ky service worker o ban build (vite dev tra tep nguon, khong can luu)
if (import.meta.env.PROD && "serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <QueryClientProvider client={hangDoi}>
      <App />
    </QueryClientProvider>
  </React.StrictMode>,
);
