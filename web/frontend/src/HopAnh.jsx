// XEM ANH TOAN MAN HINH (yet-another-react-lightbox – github.com/igordanchenko/yet-another-react-lightbox, MIT;
// 22/11/2026): phong to (cuon / cham 2 ngon), vuot qua lai, dem anh, CHU THICH tac gia + giay phep (anh Wikimedia Commons
// bat buoc ghi nguon). Nap rieng khi nguoi dung bam vao anh.
import { useState } from "react";
import Lightbox from "yet-another-react-lightbox";
import Captions from "yet-another-react-lightbox/plugins/captions";
import Counter from "yet-another-react-lightbox/plugins/counter";
import Zoom from "yet-another-react-lightbox/plugins/zoom";
import "yet-another-react-lightbox/styles.css";
import "yet-another-react-lightbox/plugins/captions.css";
import "yet-another-react-lightbox/plugins/counter.css";
import { tt as _t } from "./giao_dien.jsx";
import { bt } from "./bieu_tuong.jsx";

export default function HopAnh({ ds, i = 0, ten, onDong }) {
  const [vt, datVt] = useState(i);
  const mot = ds.length <= 1;
  return (
    <Lightbox
      open
      index={i}
      close={() => onDong(vt)}
      on={{ view: ({ index }) => datVt(index) }}
      slides={ds.map((a, k) => ({
        src: a.url,
        alt: `${ten} – ${_t("ảnh")} ${k + 1}`,
        title: ten,
        description: a.mo_ta ?? bt(`${a.minh_hoa ? `${_t("Ảnh minh họa")}: ${_t("chụp")} ${a.chup}, ${_t("không phải ảnh nơi này")}. ` : ""}📷 ${a.tac_gia || "Wikimedia Commons"}${a.giay_phep ? `, ${a.giay_phep}` : ""}, Wikimedia Commons`),
      }))}
      plugins={mot ? [Captions, Zoom] : [Captions, Counter, Zoom]}
      carousel={{ finite: mot }}
      render={mot ? { buttonPrev: () => null, buttonNext: () => null } : undefined}
      captions={{ descriptionTextAlign: "center", descriptionMaxLines: 2 }}
      zoom={{ maxZoomPixelRatio: 3, scrollToZoom: true }}
      labels={{ Previous: _t("Ảnh trước"), Next: _t("Ảnh sau"), Close: _t("Đóng"), "Zoom in": _t("Phóng to"),
        "Zoom out": _t("Thu nhỏ"), Lightbox: _t("Xem ảnh"), Carousel: _t("Bộ ảnh"), Slide: _t("Ảnh") }}
    />
  );
}
