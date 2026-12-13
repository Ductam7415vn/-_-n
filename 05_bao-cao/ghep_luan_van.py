#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ghép luận văn hoàn chỉnh từ các phần đã viết:
  bìa + phần đầu + Chương 1   ← Báo cáo đợt 1.docx
  Chương 2                    ← Chuong2_dac_ta.md (qua xuat_docx.py)
  Chương 3                    ← Chuong3.md (qua xuat_docx.py)
  Phụ lục (không đánh số)     ← PhuLucF.md (giao thức ghi trước, nhật ký sai lệch)
  Kết luận và hướng phát triển ← KetLuan.md (qua xuat_docx.py)
  Tài liệu tham khảo hợp nhất ← danh mục của Báo cáo đợt 1 + REFS_MOI

Chạy (cần pandoc, python-docx, docxcompose):
    python3 05_bao-cao/ghep_luan_van.py            # → 05_bao-cao/DoAnTotNghiep_NguyenDucTam.docx
Mở bằng Word và chọn "Yes" khi được hỏi cập nhật trường để mục lục điền số trang.
"""
import copy
import os
import re
import subprocess
import sys
import tempfile

from docx import Document
from lxml import etree
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt
from docxcompose.composer import Composer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sua_ooxml  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "DoAnTotNghiep_NguyenDucTam.docx")

CH2_CITE_MAP = {1: 10, 2: 11, 3: 12, 4: 13, 5: 21, 6: 14, 7: 15, 8: 16, 9: 17, 10: 3, 11: 19, 12: 18, 13: 1, 14: 2,
                15: 22, 16: 6, 17: 23, 18: 24, 19: 4, 20: 25}

REF_11 = ("[11]. PortSwigger Ltd. Burp Suite Documentation. Online: https://portswigger.net/burp/documentation "
          "[Truy cập: 11/12/2026].")
REF_21 = ("[21]. Antonishyn, M. Four Ways to Bypass Android SSL Verification and Certificate Pinning. Transfer of "
          "Innovative Technologies, Vol. 3, No. 1, 2020, pp. 96–99. DOI: 10.32347/tit2020.31.0302.")
REF_20 = ("[20]. Khan, S. A., Adnan, M., Ali, A., Raza, A., Ali, A., Naqvi, S. Z. H., Hussain, T. An Android Applications "
          "Vulnerability Analysis Using MobSF. 2024 International Conference on Engineering & Computing Technologies "
          "(ICECT), IEEE, 2024, pp. 1–7. DOI: 10.1109/ICECT61618.2024.10581312. Online: "
          "https://ieeexplore.ieee.org/document/10581312/ [Truy cập: 20/8/2026].")

REFS_SUA = [(11, "burp/documentation/community", REF_11), (20, "Armas Cabrera", REF_20), (21, "ResearchGate", REF_21)]

REFS_MOI = [
    "[22]. Google. Run apps on the Android Emulator — Android Developers. Online: "
    "https://developer.android.com/studio/run/emulator [Truy cập: 15/9/2026].",
    "[23]. Docker Inc. Docker Desktop for Mac with Apple Silicon — Documentation. Online: "
    "https://docs.docker.com/desktop/setup/install/mac-install/ [Truy cập: 15/9/2026].",
    "[24]. Pallets Projects. Flask — Web Development, One Drop at a Time. Online: https://flask.palletsprojects.com/ "
    "[Truy cập: 15/9/2026].",
    "[25]. Wohlin, C. và cộng sự. Experimentation in Software Engineering. Springer, 2012 — chương về các mối đe doạ "
    "tới tính hợp lệ của nghiên cứu thực nghiệm.",
    "[26]. F-Droid. F-Droid — Free and Open Source Android App Repository. Online: https://f-droid.org/ "
    "[Truy cập: 4/10/2026].",
    "[27]. Wilson, E. B. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American "
    "Statistical Association, Vol. 22, No. 158, 1927, pp. 209–212.",
    "[28]. Google. Shrink, obfuscate, and optimize your app — Android Developers. Online: "
    "https://developer.android.com/build/shrink-code [Truy cập: 4/10/2026].",
    "[29]. GitHub Security Lab. Advisories. Online: https://securitylab.github.com/advisories/ [Truy cập: 8/11/2026].",
    "[30]. Cohen, J. A Coefficient of Agreement for Nominal Scales. Educational and Psychological Measurement, 20(1), "
    "37–46, 1960.",
    "[31]. Object Management Group. OMG Unified Modeling Language (OMG UML), Version 2.5.1. formal/17-12-05, 2017. "
    "Online: https://www.omg.org/spec/UML/2.5.1 [Truy cập: 5/12/2026].",
    "[32]. OASIS. Static Analysis Results Interchange Format (SARIF) Version 2.1.0. OASIS Standard, 2020. Online: "
    "https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html [Truy cập: 5/12/2026].",
    "[33]. Efron, B. Bootstrap Methods: Another Look at the Jackknife. The Annals of Statistics, Vol. 7, No. 1, 1979, "
    "pp. 1–26.",
    "[34]. Spearman, C. The Proof and Measurement of Association between Two Things. The American Journal of "
    "Psychology, Vol. 15, No. 1, 1904, pp. 72–101.",
    "[35]. GitHub. Metadata for CodeQL queries — CodeQL documentation. Online: "
    "https://codeql.github.com/docs/writing-codeql-queries/metadata-for-codeql-queries/ [Truy cập: 11/12/2026].",
    "[36]. Patnayak, S. AndroGoat — Vulnerable Android Application built with Kotlin, phiên bản 2.0.1. GitHub, 2025. "
    "Online: https://github.com/satishpatnayak/AndroGoat [Truy cập: 11/12/2026].",
    "[37]. Oversecured. OVAA — Oversecured Vulnerable Android App, phiên bản 1.0.0. GitHub, 2026. Online: "
    "https://github.com/oversecured/ovaa [Truy cập: 11/12/2026].",
    "[38]. hax0rgb. InsecureShop — Intentionally Vulnerable Android Application, phiên bản 1.0. GitHub, 2022. Online: "
    "https://github.com/hax0rgb/InsecureShop [Truy cập: 11/12/2026].",
    "[39]. Tammana, R. và cộng sự. Damn Vulnerable Bank, phiên bản 1.1.0. GitHub, 2020. Online: "
    "https://github.com/rewanthtammana/Damn-Vulnerable-Bank [Truy cập: 11/12/2026].",
    "[40]. Jellyfin Project. Jellyfin — The Free Software Media System, phiên bản 10.11.11. GitHub. Online: "
    "https://github.com/jellyfin/jellyfin [Truy cập: 12/12/2026].",
    "[41]. Jellyfin Project. Collection of potential security issues in Jellyfin, issue #5415, 2021. GitHub. Online: "
    "https://github.com/jellyfin/jellyfin/issues/5415 [Truy cập: 12/12/2026].",
    "[42]. Mendoza, A., Gu, G. Mobile Application Web API Reconnaissance: Web-to-Mobile Inconsistencies & "
    "Vulnerabilities. 2018 IEEE Symposium on Security and Privacy (SP), IEEE, 2018, pp. 756–769. "
    "DOI: 10.1109/SP.2018.00039.",
    "[43]. Kim, J., Choi, H., Namkung, H., Choi, W., Choi, B., Hong, H., Kim, Y., Lee, J., Han, D. Enabling Automatic "
    "Protocol Behavior Analysis for Android Applications. Proceedings of the 12th International Conference on emerging "
    "Networking EXperiments and Technologies (CoNEXT '16), ACM, 2016, pp. 281–295. DOI: 10.1145/2999572.2999596.",
]

KY_HIEU_MOI = [
    ("AES", "Advanced Encryption Standard"),
    ("CBC", "Cipher Block Chaining"),
    ("FN", "False Negative"),
    ("FP", "False Positive"),
    ("HTML", "HyperText Markup Language"),
    ("IV", "Initialization Vector"),
    ("KTC", "Khoảng tin cậy (Confidence Interval)"),
    ("RQ", "Research Question (câu hỏi nghiên cứu)"),
    ("CLI", "Command Line Interface"),
    ("TN", "True Negative"),
    ("TP", "True Positive"),
    ("XMPP", "Extensible Messaging and Presence Protocol"),
    ("CI", "Continuous Integration (tích hợp liên tục)"),
    ("FR", "Functional Requirement (yêu cầu chức năng)"),
    ("NFR", "Non-Functional Requirement (yêu cầu phi chức năng)"),
    ("SARIF", "Static Analysis Results Interchange Format"),
    ("SHA", "Secure Hash Algorithm"),
    ("UC", "Use Case"),
    ("UML", "Unified Modeling Language"),
    ("YAML", "YAML Ain't Markup Language"),
]

NGUOI_HUONG_DAN_CU = "TS. Phạm Duy Trung"
NGUOI_HUONG_DAN_MOI = "ThS. Trần Quang Kỳ"

LOI_CAM_ON = [
    "Em xin bày tỏ lòng biết ơn sâu sắc tới Ban Giám đốc Học viện Kỹ thuật Mật mã và các thầy cô trong Khoa An toàn "
    "thông tin đã tận tình giảng dạy, trang bị cho em nền tảng kiến thức chuyên ngành trong suốt những năm học vừa qua.",
    "Em xin gửi lời cảm ơn chân thành và sâu sắc nhất tới ThS. Trần Quang Kỳ — người hướng dẫn đồ án — đã tận tình "
    "chỉ bảo và góp ý cho em trong suốt quá trình thực hiện và hoàn thiện đồ án.",
    "Em cũng xin cảm ơn cộng đồng mã nguồn mở OWASP, các nhóm phát triển MobSF, OWASP ZAP, Frida, objection, JADX, "
    "apktool, tác giả Dinesh Shetty và những người đóng góp cho dự án InsecureBankv2, cùng các nhà phát triển của 19 "
    "ứng dụng mã nguồn mở được dùng để đánh giá — mã nguồn công khai của họ là điều kiện để đồ án có thể đánh giá công "
    "cụ trên ứng dụng thực tế. Cuối cùng, em xin cảm ơn gia đình và bạn bè đã luôn động viên em trong suốt quá trình "
    "thực hiện đồ án.",
    "Do năng lực và thời gian còn hạn chế, đồ án chắc chắn không tránh khỏi thiếu sót. Em rất mong nhận được sự chỉ "
    "bảo, góp ý của các thầy cô và hội đồng.",
]

LOI_NOI_DAU = [
    "Ứng dụng Android giao tiếp với máy chủ qua API, và phần lớn dấu vết của lỗ hổng ở lớp giao tiếp này nằm sẵn "
    "trong tệp cài đặt APK: khoá API và khoá mã hoá viết cứng, địa chỉ http không mã hoá, cấu hình mạng cho phép kết "
    "nối không an toàn, thành phần mở cho ứng dụng khác gọi tới, cùng danh sách điểm cuối API và tên tham số của từng "
    "yêu cầu. Hai bộ tiêu chuẩn OWASP Mobile Top 10 (2024) và OWASP API Security Top 10 (2023) đã hệ thống hoá các "
    "nhóm lỗ hổng này, và người kiểm thử có sẵn nhiều công cụ. Tuy nhiên các công cụ đó đứng ở hai đầu của quy trình. "
    "Công cụ dịch ngược như JADX, apktool đưa ra mã nguồn nhưng không chỉ ra lỗ hổng nào; công cụ kiểm thử động như "
    "OWASP ZAP, Burp Suite quét được máy chủ nhưng không biết ứng dụng gọi những API nào; các khung quét tĩnh tự động "
    "như MobSF báo rộng để người kiểm thử tự lọc. Phần ở giữa — đọc mã dịch ngược để chỉ ra chỗ cần xem, cho biết cảnh "
    "báo nào đáng tin hơn, và chuyển danh sách API có trong mã thành đầu vào cho công cụ kiểm thử động — vẫn do người "
    "kiểm thử làm tay. Trên ứng dụng mẫu InsecureBankv2, JADX làm lộ bằng chứng cho 6 trong 12 lỗ hổng nhưng người kiểm "
    "thử phải tự đọc mã mới thấy, còn OWASP ZAP khi chỉ có địa chỉ máy chủ không quét được điểm cuối API nào (0/6).",
    "Phần ở giữa còn một khó khăn riêng là báo nhầm: một bộ luật phân tích tĩnh đơn giản bắt đúng các lỗ hổng của ứng "
    "dụng có lỗ hổng cố ý, nhưng trên ứng dụng mã nguồn mở thật, phần lớn cảnh báo của nó là báo nhầm. Vì vậy đồ án xây "
    "dựng một công cụ phân tích tĩnh có đầu ra dùng được — công cụ apiscan — cùng một phương pháp đánh giá công cụ trung "
    "thực trên ứng dụng thực tế; phần khảo sát bảy công cụ tự động là cơ sở lựa chọn kỹ thuật và đối chứng.",
    "Mục tiêu đặt ra khi thực hiện đồ án là:",
    "– Xây dựng công cụ apiscan: một lệnh từ tệp APK tới báo cáo gắn nhãn OWASP, có độ tin cậy cho từng cảnh báo và "
    "bản đồ điểm cuối API dùng được để dẫn đường cho công cụ kiểm thử động.",
    "– Không làm mất lỗ hổng tĩnh nào của bộ đáp án InsecureBankv2 khi thêm các kỹ thuật giảm báo nhầm.",
    "– Đánh giá công cụ trung thực trên ứng dụng thật: so với công cụ sẵn có trên cùng ứng dụng và cùng định nghĩa "
    "nhãn, và đo theo giao thức holdout, trong đó luật được đóng băng trước khi gặp ứng dụng mới.",
    "Ngoài phần mở đầu và kết luận, đồ án gồm ba chương:",
    "Chương 1 trình bày tổng quan về bảo mật API của ứng dụng Android: kiến trúc giao tiếp, cơ chế bảo vệ tầng vận "
    "chuyển, bề mặt tấn công, hai bộ tiêu chuẩn OWASP, ba phương pháp kiểm tra bảo mật và tổng quan các công cụ tự "
    "động, qua đó xác định khoảng trống nghiên cứu.",
    "Chương 2 phân tích yêu cầu, mô hình hoá use case, đặc tả hình thức phần lõi phân tích (cảnh báo, phạm vi mã, luật "
    "phát hiện, hàm độ tin cậy, cơ chế bỏ qua cảnh báo) và thiết kế hệ thống của công cụ apiscan bằng UML.",
    "Chương 3 trình bày cài đặt công cụ apiscan và đánh giá công cụ trên InsecureBankv2, trên 29 ứng dụng mã nguồn mở "
    "theo giao thức holdout và trên 111 lỗ hổng đã biết, đo đóng góp của từng kỹ thuật giảm báo nhầm và đối chứng với "
    "MobSF, mobsfscan. Phụ lục ghi giao thức ghi trước và các sai lệch của từng thực nghiệm.",
    "Công cụ được đánh giá trên hai nhóm ứng dụng: ứng dụng có lỗ hổng có chủ đích (InsecureBankv2, AndroGoat, OVAA, "
    "bộ chuẩn Ghera) để đo khả năng phát hiện trên đáp án biết trước, và 29 ứng dụng mã nguồn mở đang được phát hành "
    "thật trên F-Droid để đo độ chính xác trong điều kiện thực tế. Với ứng dụng của bên thứ ba, đồ án chỉ phân tích "
    "tĩnh tệp APK, không gửi yêu cầu tới máy chủ của nhà phát triển; quét động chỉ chạy trên các máy chủ dựng "
    "cục bộ trong môi trường thử nghiệm (máy chủ InsecureBankv2 và Jellyfin do sinh viên tự cài). Mọi con số đều từ lần chạy thật và có tệp minh chứng đi kèm "
    "mã nguồn của công cụ. Đồ án chắc chắn còn nhiều thiếu sót, em rất mong nhận được sự góp ý của các thầy cô để đồ "
    "án được hoàn thiện hơn.",
]

HINH_CH2_MAP = {3: None, 4: 3, 5: 4, 6: None, 7: 5, 8: None, 9: None, 10: None}
BANG_CH2_MAP = {2: None, 3: None, 4: None, 5: None, 6: 2, 7: 3, 8: None, 9: None, 10: 4, 11: 5, 12: 6, 13: 7,
                14: None, 15: 8, 16: None, 17: None, 18: 9}
E1_MO_DAU_CU = "Chương 1 đã giới thiệu tổng quan bảy công cụ và phân loại chúng"
E1_MO_DAU_MOI = (
    "Chương 1 đã giới thiệu tổng quan bảy công cụ và phân loại chúng theo ba phương pháp phân tích. Mục này tóm tắt đặc "
    "trưng kỹ thuật của chúng (Bảng E.1) và so sánh theo năm chiều có ảnh hưởng tới thiết kế thực nghiệm (mục E.1.1). Phân "
    "tích chi tiết từng công cụ được lược bỏ vì Chương 3 không dùng tới.")
E1_BO = "Nội dung cuối cùng là quan trọng nhất đối với chất lượng của phép đo"
E16_CU = "Từ phân tích ở năm tiểu mục trên"
E16_MOI = ("Bảng E.2 tổng hợp bảy công cụ theo năm chiều có ảnh hưởng trực tiếp tới thiết kế thực nghiệm: mức độ tự động "
           "hoá, khả năng điều khiển bằng kịch bản, yêu cầu về môi trường, dạng đầu ra, và vai trò được phân công trong "
           "nghiên cứu này.")

CH2_MO_DAU_CU = "Nội dung chương gồm năm phần"
CH2_MO_DAU_MOI = (
    "Nội dung chương gồm năm phần. Mục 2.1 phân tích cơ chế hoạt động, cách vận hành và ranh giới năng lực của bảy công "
    "cụ đã lựa chọn ở Chương 1, kết thúc bằng một sơ đồ quyết định ánh xạ từ đặc trưng của lỗ hổng sang công cụ phù hợp. "
    "Mục 2.2 phân tích ứng dụng đích InsecureBankv2: luồng nghiệp vụ, mô hình mối đe doạ và tập lỗ hổng đã biết đóng vai "
    "trò đáp án chuẩn. Mục 2.3 mô tả môi trường thực nghiệm và cách triển khai từng công cụ. Mục 2.4 tóm tắt mười hai "
    "kịch bản kiểm thử, mỗi kịch bản tương ứng với một lỗ hổng trong đáp án. Mục 2.5 trình bày ma trận kiểm thử, quy ước "
    "gán nhãn kết quả và các mối đe doạ tới tính hợp lệ của phép đo.")

CH2_KICH_BAN = [
    "Ma trận kiểm thử ở mục 2.5 xác định công cụ nào được dùng cho lỗ hổng nào; để thực nghiệm tái lập được, mỗi lỗ hổng "
    "còn được gắn với một kịch bản kiểm thử, đánh mã từ TC-01 đến TC-12 theo đúng thứ tự các lỗ hổng V01 đến V12. Mỗi kịch "
    "bản được mô tả theo một khuôn cố định gồm sáu phần: công cụ sử dụng, mục tiêu, tiền điều kiện, các bước thực hiện, "
    "kết quả kỳ vọng và quy tắc gán nhãn. Quy tắc gán nhãn được viết ngay từ khâu thiết kế, xác định trước kết quả nào "
    "được tính là phát hiện đúng, báo động giả hay bỏ sót, nhờ đó việc chấm điểm không còn chỗ cho suy diễn chủ quan.",
    "Theo công cụ làm chính, mười hai kịch bản chia thành ba nhóm. Nhóm phân tích tĩnh gồm TC-01, TC-05, TC-06 và TC-11, "
    "dùng phần phân tích tĩnh của MobSF rồi kiểm chứng trên mã dịch ngược bằng JADX hoặc tệp Manifest giải mã bằng "
    "apktool để tìm khoá và thông tin xác thực nhúng, thuật toán mật mã yếu, thành phần exported không bảo vệ và cờ cho "
    "phép sao lưu. Nhóm uỷ nhiệm gồm TC-02, TC-03, TC-07, TC-08, TC-09 và TC-12, dùng Burp Suite hoặc OWASP ZAP để "
    "quan sát và sửa đổi yêu cầu gửi tới máy chủ, với Frida và objection hỗ trợ vô hiệu hoá ghim chứng chỉ khi cần. Nhóm "
    "can thiệp thời gian chạy gồm TC-04 và TC-10, dùng objection và Frida để kiểm tra dữ liệu lưu trên thiết bị và nhật "
    "ký hệ thống, với phần phân tích động của MobSF làm đối chứng.",
    "Mọi kịch bản động đều bắt đầu bằng một đường cơ sở: thực hiện một thao tác hợp lệ và ghi lại yêu cầu cùng phản hồi "
    "tương ứng; lỗ hổng chỉ được xác nhận khi máy chủ phản hồi yêu cầu đã sửa đổi khác với đường cơ sở. Chẳng hạn, ở "
    "TC-08 (phân quyền mức đối tượng), người kiểm thử đăng nhập bằng tài khoản A và thực hiện một giao dịch hợp lệ, sau "
    "đó giữ nguyên phiên của A nhưng sửa tham số tài khoản nguồn thành tài khoản B. Nếu máy chủ vẫn trả về thành công, "
    "lỗ hổng được xác nhận; nếu máy chủ từ chối, kết quả được gán nhãn âm tính thật — ứng dụng an toàn ở điểm này — chứ "
    "không phải bỏ sót của công cụ. Sự phân biệt giữa âm tính thật và bỏ sót chỉ được bảo đảm khi kịch bản có đường cơ "
    "sở rõ ràng.",
]

CH2_25_MO_DAU_CU = "Mục này trình bày bốn thành phần của khung đánh giá"
CH2_25_MO_DAU_MOI = (
    "Mục này trình bày ba thành phần của khung đánh giá: ma trận kiểm thử xác định công cụ nào được dùng để kiểm tra lỗ "
    "hổng nào, quy ước gán nhãn kết quả, và các mối đe doạ tới tính hợp lệ của phép đo. Nguyên tắc xuyên suốt là toàn bộ "
    "khung được cố định trước khi chạy công cụ đầu tiên, nhằm tránh việc điều chỉnh tiêu chí cho phù hợp với kết quả đã "
    "quan sát được.")

CH2_KL_MOI_TRUONG_CU = "Về môi trường, chương đã mô tả"
CH2_KL_MOI_TRUONG = "Về môi trường, chương đã mô tả cấu hình thực nghiệm và trình tự triển khai mười bước kèm cách xác nhận."
CH2_KL_THIET_KE_CU = "Về thiết kế đánh giá, chương đã trình bày"
CH2_KL_THIET_KE_MOI = (
    "Về thiết kế đánh giá, chương đã tóm tắt mười hai kịch bản kiểm thử tương ứng mười hai lỗ hổng, xây dựng ma trận kiểm "
    "thử gồm ba mươi tư trường hợp, quy ước gán nhãn kết quả cùng ba điều kiện bổ sung, và phân tích các mối đe doạ tới "
    "tính hợp lệ của phép đo. Điểm cần nhấn mạnh là khung đo được cố định trước khi chạy công cụ đầu tiên, và quyết định "
    "lấy mẫu số của tỷ lệ phát hiện theo kỳ vọng trong ma trận thay vì theo tổng số lỗ hổng là một khác biệt về phương "
    "pháp so với các nghiên cứu đã khảo sát ở Chương 1.")

DE_DOA_SACH_CU = "(mục 2.3.5)"
DE_DOA_SACH_MOI = ("Trước mỗi lượt: cài lại ứng dụng từ tệp APK gốc, nạp lại cơ sở dữ liệu mẫu của máy chủ, xoá phiên "
                   "uỷ nhiệm và nhật ký máy ảo")

KET_LUAN_CH2_CU = "Với thiết kế đã hoàn tất và được mô tả đủ chi tiết để tái lập, Chương 3 sẽ tiến hành thực nghiệm"
KET_LUAN_CH2_MOI = (
    "Khi bắt đầu thực nghiệm, một quan sát đã làm thay đổi trọng tâm của đồ án: MobSF ở cấu hình mặc định chỉ có khoảng "
    "5 trên 100 cảnh báo đúng trên ứng dụng mã nguồn mở và bỏ sót 4/6 lỗ hổng tĩnh của InsecureBankv2 (mục 3.1, 3.5). "
    "Vì vậy, với sự "
    "đồng ý của giáo viên hướng dẫn, Chương 3 không thực hiện toàn bộ ma trận ba mươi tư trường hợp mà tập trung xây dựng "
    "và đánh giá công cụ phân tích tĩnh apiscan. Các kết quả của chương này được sử dụng tiếp như sau: bộ đáp án mười "
    "hai lỗ hổng, sau khi được hiệu chỉnh ở mục 3.3.1, dùng để đo recall của công cụ; quy ước gán nhãn ở mục 2.5.2 được "
    "mở rộng để gán nhãn cảnh báo trên ứng dụng thật; phân tích ranh giới năng lực ở mục 2.1 là cơ sở lựa chọn kỹ thuật "
    "cho công cụ. Trong bảy công cụ, phần thực nghiệm chỉ chạy nhóm công cụ tĩnh — JADX, apktool và phân tích tĩnh của "
    "MobSF — để đối chứng với apiscan (mục 3.5). Các trường hợp kiểm thử động với Burp Suite, OWASP ZAP và Frida chưa "
    "được thực hiện và được nêu là hướng phát triển ở phần Kết luận.")


def body_elements(doc):
    return [el for el in doc.element.body if el.tag != qn("w:sectPr")]


def text_of(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def find(doc, pred, start=0):
    els = body_elements(doc)
    for i in range(start, len(els)):
        if pred(text_of(els[i]).strip(), els[i]):
            return i
    raise LookupError("không tìm thấy phần tử cần thiết")


def remove_range(doc, i, j):
    for el in body_elements(doc)[i:j]:
        el.getparent().remove(el)


THAY_CAU = [
    ("cùng các nhà phát triển của 19 ứng dụng mã nguồn mở", "cùng các nhà phát triển của 29 ứng dụng mã nguồn mở"),
    ("khi thiết kế các trường hợp kiểm thử ở chương sau.", "khi thiết kế phép đánh giá ở Chương 3."),

]


def thay_cau(doc):
    for cu, moi in THAY_CAU:
        khop = [p for p in doc.element.body.iter(qn("w:p"))
                if cu in "".join(t.text or "" for t in p.iter(qn("w:t")))]
        if len(khop) != 1:
            raise LookupError(f"câu cần thay xuất hiện {len(khop)} lần: {cu[:60]}")
        p = khop[0]
        set_text(p, "".join(t.text or "" for t in p.iter(qn("w:t"))).replace(cu, moi))


def set_text(p_el, text):
    runs = p_el.findall(qn("w:r"))
    keep = next((r for r in runs if r.find(qn("w:t")) is not None), runs[0])
    for r in runs:
        if r is not keep:
            p_el.remove(r)
    for t in keep.findall(qn("w:t"))[1:]:
        keep.remove(t)
    t = keep.find(qn("w:t"))
    if t is None:
        t = OxmlElement("w:t")
        keep.append(t)
    t.text = text
    t.set(qn("xml:space"), "preserve")


def replace_paragraphs(doc, first, end, texts):
    """Thay các đoạn [first, end) bằng các đoạn mới có định dạng của đoạn first."""
    els = body_elements(doc)
    template = next(el for el in els[first:end] if el.find(qn("w:r")) is not None and text_of(el).strip())
    anchor = els[end]
    remove_range(doc, first, end)
    for text in texts:
        p = copy.deepcopy(template)
        set_text(p, text)
        anchor.addprevious(p)


def page_break_before(el):
    ppr = el.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        el.insert(0, ppr)
    pb = OxmlElement("w:pageBreakBefore")
    pos = sum(1 for c in ppr if c.tag in (qn("w:pStyle"), qn("w:keepNext"), qn("w:keepLines")))
    ppr.insert(pos, pb)


def heading_pred(prefix):
    return lambda t, el: t.startswith(prefix) and el.tag == qn("w:p")


def is_ref_entry(t, _):
    return re.match(r"\[\d+\]\.", t) is not None


def doi_so_hinh_1_2_va_1_3(doc):
    """Trong báo cáo đợt 1, hình tấn công xen giữa (mục 1.1.2) đứng trước hình bề mặt tấn công (mục 1.1.3) nhưng mang
    số 1.3; đổi số hai hình theo thứ tự xuất hiện và đổi chỗ hai dòng tương ứng trong danh mục hình."""
    swap = {"Hình 1.2": "Hình 1.3", "Hình 1.3": "Hình 1.2"}
    for t in doc.element.body.iter(qn("w:t")):
        if t.text and "Hình 1." in t.text:
            t.text = re.sub(r"Hình 1\.[23]\b", lambda m: swap[m.group(0)], t.text)
    els = body_elements(doc)
    rows = [el for el in els[:80] if re.match(r"Hình 1\.[23]\. ", text_of(el).strip())]
    if len(rows) != 2:
        raise LookupError("không thấy đủ hai dòng Hình 1.2 và 1.3 trong danh mục hình")
    if text_of(rows[0]).strip().startswith("Hình 1.3."):
        rows[1].addnext(rows[0])
    caps = [text_of(el).strip()[:9] for el in els[80:] if re.match(r"Hình 1\.[23]\. ", text_of(el).strip())]
    if caps != ["Hình 1.2.", "Hình 1.3."]:
        raise LookupError(f"thứ tự chú thích Hình 1.2/1.3 trong thân bài chưa đúng: {caps}")


CH1_THAY = [
    ("Chương này trình bày cơ sở lý thuyết nền tảng",
     "Chương này trình bày cơ sở lý thuyết nền tảng của đề tài. Trước hết, chương làm rõ cách một ứng dụng Android giao "
     "tiếp với máy chủ phía sau thông qua API và những cơ chế bảo vệ được áp dụng trên kênh truyền đó. Trên nền hiểu biết "
     "này, chương phân tích bề mặt tấn công API của ứng dụng Android, hệ thống hoá các lỗ hổng bảo mật theo hai bộ tiêu "
     "chuẩn OWASP Mobile Top 10 – 2024 và OWASP API Security Top 10 – 2023, trình bày ba phương pháp kiểm tra bảo mật hiện "
     "đang được sử dụng, khảo sát tổng quan các công cụ tự động và cuối cùng tổng hợp tình hình nghiên cứu liên quan để "
     "chỉ ra khoảng trống nghiên cứu. Toàn bộ nội dung chương là cơ sở để xác định yêu cầu và phạm vi của công cụ apiscan "
     "ở Chương 2 và chọn phương pháp đánh giá công cụ ở Chương 3."),
    ("Sự phân đôi này có hệ quả trực tiếp",
     "Sự phân đôi này có hệ quả trực tiếp tới việc lựa chọn công cụ. Các rủi ro thuần tuý nằm ở phía ứng dụng — M1, M7, "
     "M8, M9, M10 — để lại dấu vết trong mã nguồn và tệp cấu hình, do đó có thể được phát hiện bằng phân tích tĩnh trên "
     "tệp APK. Ngược lại, các rủi ro nằm ở phía máy chủ — API1, API3, API4, API5 — không để lại bất kỳ dấu vết nào trong "
     "tệp APK và chỉ có thể được phát hiện bằng cách tương tác thật với máy chủ. Nhóm rủi ro ở kênh truyền — M5, API8 — "
     "nằm ở giữa: phân tích tĩnh có thể phát hiện dấu hiệu cấu hình sai, nhưng chỉ kiểm thử động mới khẳng định được lỗ "
     "hổng thực sự tồn tại và khai thác được. Đây là lý do công cụ apiscan của đồ án lấy phân tích tĩnh làm phần lõi cho "
     "nhóm rủi ro phía ứng dụng, và dùng danh sách điểm cuối API trích từ mã để dẫn đường cho công cụ quét động khi kiểm "
     "thử nhóm rủi ro phía máy chủ."),
    ("Trong phạm vi thực nghiệm, đồ án không đặt mục tiêu",
     "Đồ án không đặt mục tiêu bao phủ toàn bộ hai mươi rủi ro của hai danh sách. Bộ luật tĩnh của công cụ apiscan hướng "
     "tới các rủi ro để lại dấu vết trong tệp APK, gồm M1, M4, M5, M8, M9 và M10 (Bảng 3.1). Phép đo trên ứng dụng đích "
     "InsecureBankv2 dùng bộ đáp án mười hai lỗ hổng (Bảng 3.3): các mục thuộc phạm vi phân tích tĩnh dùng để đo recall, "
     "còn các mục phía máy chủ được kiểm chứng bằng quét động có dẫn đường trong môi trường lab. Các rủi ro còn lại — đặc "
     "biệt là M2, M6 và API6 — mang tính quy trình hoặc tính nghiệp vụ, khó đánh giá khách quan trong môi trường phòng thí "
     "nghiệm và do đó chỉ được đề cập ở mức lý thuyết."),
    ("Bảng 1.3 cho thấy một quy luật rõ ràng",
     "Bảng 1.3 là đánh giá tổng hợp của đồ án dựa trên phân tích ở các mục 1.3.1–1.3.3 và quy trình kiểm thử của MASTG "
     "[3], không phải số đo. Bảng cho thấy một quy luật rõ ràng: cột phân tích tĩnh mạnh ở nửa trên của bảng — các lỗ "
     "hổng phía ứng dụng, trong khi cột phân tích động dựa trên máy chủ uỷ nhiệm mạnh ở nửa dưới — các lỗ hổng phía máy "
     "chủ; còn cột can thiệp thời gian chạy đảm nhiệm những trường hợp mà hai cột kia không với tới. Không có cột nào phủ "
     "được toàn bộ các hàng. Vì vậy công cụ của đồ án có phần lõi phân tích tĩnh kèm một lệnh quét động tuỳ chọn, và phần "
     "Kết luận đề xuất một quy trình kết hợp: sàng lọc tĩnh, chuyên gia rà soát, rồi kiểm thử động khi được phép."),
    ("Trên cơ sở ba phương pháp kiểm tra vừa trình bày",
     "Trên cơ sở ba phương pháp kiểm tra vừa trình bày, mục này khảo sát tổng quan bảy công cụ tự động tiêu biểu. Khảo sát "
     "là cơ sở để công cụ apiscan chọn kỹ thuật — dùng apktool và JADX để giải nén, dịch ngược tệp APK, dùng OWASP ZAP cho "
     "quét động — và chọn công cụ đối chứng (MobSF, mục 3.5). Tiêu chí lựa chọn gồm bốn điểm: công cụ phải được sử dụng "
     "rộng rãi trong thực tế kiểm thử ứng dụng di động; có tài liệu chính thức đầy đủ và được duy trì cập nhật; miễn phí "
     "hoặc có phiên bản cộng đồng đủ dùng cho mục đích nghiên cứu; và tập hợp bảy công cụ phải bao phủ được cả ba phương "
     "pháp phân tích. Hình 1.4 thể hiện cách phân loại các công cụ này."),
    ("Đặc điểm khiến MobSF đặc biệt phù hợp",
     "Đặc điểm khiến MobSF đặc biệt phù hợp với đề tài là việc công cụ cung cấp REST API cho phép tải tệp lên, kích hoạt "
     "quét và tải kết quả về dưới dạng JSON hoặc PDF một cách hoàn toàn tự động. Khả năng này cho phép tích hợp MobSF vào "
     "quy trình tích hợp liên tục; cùng với mức độ phổ biến, đây là lý do MobSF được chọn làm công cụ đối chứng cho apiscan "
     "ở mục 3.5. Ảnh Docker chính thức của MobSF hỗ trợ nhiều kiến trúc bộ xử lý, trong đó có ARM64 — điều kiện cần thiết "
     "để công cụ chạy được trên môi trường lab của đồ án."),
    ("Hướng nghiên cứu đánh giá hiệu quả",
     "Hướng nghiên cứu đánh giá hiệu quả của công cụ phân tích bảo mật Android đã được đặt ra từ khá sớm. Công trình có tính nền tảng là nghiên cứu của Ranganath và Mitra công bố năm 2018 và sau đó đăng trên tạp chí Empirical Software Engineering, trong đó nhóm tác giả đánh giá một loạt công cụ phân tích tĩnh miễn phí trên tập chuẩn Ghera gồm các lỗ hổng đã biết [19]. Kết luận đáng chú ý nhất của nghiên cứu là ngay cả khi gộp kết quả của cả mười bốn công cụ phát hiện lỗ hổng được khảo sát, các công cụ cũng chỉ phát hiện được 30 trong 42 lỗ hổng đã biết của tập chuẩn, cho thấy khoảng cách lớn giữa năng lực được quảng bá và năng lực thực tế của công cụ. Tập chuẩn Ghera do Mitra và Ranganath xây dựng [18] — ban đầu gồm 25 lỗ hổng, đến thời điểm đánh giá ở [19] đã mở rộng lên 42 — cũng chính là mô hình phương pháp luận mà đồ án tham khảo khi thiết kế ma trận kiểm thử: mỗi lỗ hổng phải được tái hiện một cách xác định, có thể lặp lại và có kết quả kỳ vọng rõ ràng thì phép đo mới có ý nghĩa."),
    ("Nhóm công trình thứ hai tập trung riêng vào MobSF",
     "Nhóm công trình thứ hai tập trung riêng vào MobSF. Khan và cộng sự (hội nghị ICECT của IEEE, 2024) phân tích lỗ hổng ứng dụng "
     "Android bằng MobSF và ghi nhận khả năng phát hiện của công cụ đối với các lỗ hổng như Janus, tiêm nhiễm câu lệnh "
     "truy vấn và các sai sót trong cài đặt mật mã, đồng thời chỉ ra hạn chế của phần phân tích động khi ứng dụng có cơ "
     "chế phát hiện thiết bị đã root [20]. Nhóm công trình thứ ba dùng phân tích tĩnh tệp APK để hiểu tầng API mà ứng "
     "dụng gọi tới. Extractocol của Kim và cộng sự (CoNEXT 2016) chỉ dùng mã nhị phân của ứng dụng để dựng lại các cặp "
     "yêu cầu – phản hồi HTTP cùng định dạng thông điệp [43]. WARDroid của Mendoza và Gu (IEEE S&P 2018) trích logic kiểm "
     "tra dữ liệu đầu vào của ứng dụng bằng phân tích tĩnh rồi đối chiếu với cách web API phía máy chủ kiểm tra, để tìm "
     "những chỗ máy chủ kiểm tra lỏng hơn ứng dụng [42]. Hai công trình này cho thấy ý tưởng dùng phân tích tĩnh để hiểu "
     "và kiểm thử tầng API đã có tiền lệ. Bảng 1.5 tổng hợp các công trình tiêu biểu đã khảo sát."),
    ("Từ tổng quan trên, có thể xác định ba khoảng trống",
     "Từ tổng quan trên, có thể xác định ba khoảng trống nghiên cứu mà đồ án hướng tới. Khoảng trống thứ nhất là độ chính "
     "xác của công cụ trên ứng dụng thực tế. Các đánh giá đã khảo sát đo khả năng phát hiện trên tập chuẩn có lỗ hổng biết "
     "trước [19] hoặc mô tả những gì công cụ phát hiện được [20]; số cảnh báo nhầm mà người kiểm thử phải đọc khi chạy công "
     "cụ trên ứng dụng thật, chưa từng dùng để chỉnh luật, ít được báo cáo. Một công cụ phát hiện tốt trên tập chuẩn nhưng "
     "báo nhiều cảnh báo nhầm trên ứng dụng thật sẽ khó được dùng trong thực tế. Khoảng trống thứ hai là góc nhìn tầng API: "
     "phần lớn đánh giá dừng ở OWASP Mobile Top 10, trong khi nhóm lỗ hổng nguy hiểm nhất với dữ liệu người dùng nằm ở tầng "
     "API. Việc dùng phân tích tĩnh để dựng lại yêu cầu API [43] hay để dẫn kiểm thử phía máy chủ [42] đã có tiền lệ, nhưng "
     "trong bảy công cụ đã khảo sát (Bảng 1.4) chưa công cụ nào đưa danh sách điểm cuối API trích từ mã vào một công cụ "
     "quét động sẵn có như OWASP ZAP, và chưa có phép đo cho biết danh sách đó giúp công cụ quét động chạm tới được bao "
     "nhiêu API, trên ứng dụng có chủ đích cũng như trên máy chủ thật. Khoảng trống thứ ba là mức chắc chắn của từng cảnh báo: "
     "các công cụ đã khảo sát xếp cảnh báo theo mức nghiêm trọng, chưa kèm độ chắc chắn của bằng chứng. Một số công cụ "
     "phân tích mã tổng quát có gắn độ chính xác, ví dụ CodeQL gắn thuộc tính precision (low, medium, high, very-high) cho "
     "mỗi truy vấn [35], nhưng giá trị này thuộc về luật, giống nhau cho mọi kết quả của cùng một luật. Độ chắc chắn theo "
     "từng cảnh báo, dựa trên tín hiệu ngữ cảnh của chính cảnh báo đó, chưa có trong các công cụ đã khảo sát, nên người "
     "kiểm thử không có căn cứ để đọc cảnh báo nào trước. Ba khoảng trống này định hướng các yêu cầu của công cụ apiscan "
     "ở Chương 2."),
    ("Chương 1 đã trình bày toàn bộ",
     "Chương 1 đã trình bày nền tảng lý thuyết của đề tài: kiến trúc giao tiếp API của ứng dụng Android và sự bất đối xứng "
     "trong khả năng kiểm soát giữa phía ứng dụng và phía máy chủ; vai trò của TLS và Certificate Pinning; bề mặt tấn công "
     "API theo ba tầng; hai bộ tiêu chuẩn OWASP Mobile Top 10 – 2024 và OWASP API Security Top 10 – 2023; và ba phương pháp "
     "kiểm tra bảo mật cùng ranh giới năng lực của từng phương pháp (Bảng 1.3). Kết luận chính là không một phương pháp "
     "đơn lẻ nào bao phủ được mọi loại lỗ hổng: phân tích tĩnh mạnh với rủi ro phía ứng dụng, còn rủi ro phía máy chủ cần "
     "kiểm thử động."),
    ("Trên nền đó, chương đã hệ thống hoá",
     "Khảo sát bảy công cụ tự động và các công trình liên quan chỉ ra ba khoảng trống: độ chính xác của công cụ trên ứng "
     "dụng thật, liên kết giữa phân tích tĩnh và kiểm thử tầng API, và mức chắc chắn của từng cảnh báo. Trên cơ sở đó, "
     "Chương 2 phân tích và thiết kế công cụ apiscan, Chương 3 trình bày cài đặt và đánh giá công cụ trên ứng dụng có lỗ "
     "hổng có chủ đích InsecureBankv2 [17] và các ứng dụng mã nguồn mở."),
]

CH1_RUT = [
    ("Giao thức TLS là cơ chế bảo vệ cơ bản nhất",
     "Giao thức TLS bảo vệ kênh truyền giữa ứng dụng và máy chủ bằng ba tính chất: bí mật, toàn vẹn và xác thực máy chủ "
     "qua chứng chỉ số; TLS 1.3 được chuẩn hoá trong RFC 8446 [8]. Từ Android 9 (API 28), hệ điều hành mặc định chặn lưu "
     "lượng HTTP không mã hoá; ứng dụng muốn dùng HTTP phải khai báo usesCleartextTraffic hoặc cấu hình Network Security "
     "Configuration [6], và trên thực tế nhiều ứng dụng vẫn khai báo ngoại lệ hoặc tắt kiểm tra chứng chỉ."),
    ("Certificate Pinning đặt ra một nghịch lý",
     "Certificate Pinning vì vậy vừa là biện pháp phòng thủ được khuyến nghị, vừa ngăn người kiểm thử hợp pháp quan sát "
     "lưu lượng API qua máy chủ uỷ nhiệm. Các công cụ can thiệp thời gian chạy như Frida và objection được dùng để tạm vô "
     "hiệu hoá cơ chế ghim chứng chỉ và khôi phục khả năng quan sát [13], [14]; trong thực nghiệm của đồ án, Frida và "
     "objection chưa được chạy (mục 3.9)."),
    ("Điểm mạnh của phân tích tĩnh nằm ở độ phủ",
     "Phân tích tĩnh quét được toàn bộ mã, kể cả nhánh hiếm khi chạy, không cần thiết bị và có thể chạy tự động trong quy "
     "trình tích hợp liên tục. Hạn chế của nó là không quan sát được hành vi thực tế nên tỉ lệ báo nhầm thường cao, kém "
     "hiệu quả với mã bị làm rối hoặc tải động, và về nguyên tắc không thấy lỗ hổng phía máy chủ vì mã máy chủ không nằm "
     "trong tệp APK."),
    ("Giá trị lớn nhất của phương pháp này không nằm ở việc quan sát thụ động",
     "Giá trị lớn nhất của phương pháp này là khả năng sửa và gửi lại yêu cầu — kỹ thuật duy nhất phát hiện được lỗ hổng "
     "phân quyền: đổi tham số định danh của tài khoản A sang giá trị của tài khoản B, nếu máy chủ trả dữ liệu của B thì "
     "API1 được xác nhận. Cùng cách đó kiểm tra được API2 (bỏ tiêu đề xác thực), API5 (gọi điểm cuối quản trị bằng token "
     "người dùng thường), API4 (gửi dồn yêu cầu), API3 (phản hồi lộ trường thừa) và API8 (thiếu tiêu đề bảo mật)."),
    ("Hạn chế của phương pháp này gồm ba điểm.",
     "Hạn chế của phương pháp là độ phủ phụ thuộc vào việc người kiểm thử kích hoạt đủ điểm cuối, bị chặn khi ứng dụng "
     "dùng Certificate Pinning, và phần lớn công việc là bán thủ công."),
    ("Trong bài toán bảo mật API, phương pháp này có ba ứng dụng chính.",
     "Trong bảo mật API, phương pháp này chủ yếu dùng để vô hiệu hoá Certificate Pinning cho công cụ uỷ nhiệm, đọc khoá "
     "và dữ liệu rõ ngay trước khi mã hoá (M10), và quan sát dữ liệu nhạy cảm được ghi xuống thiết bị (M9); objection đóng "
     "gói các kịch bản này thành lệnh dòng lệnh [14]."),
    ("Điểm hạn chế của phương pháp này là yêu cầu môi trường khắt khe",
     "Hạn chế là yêu cầu môi trường có quyền quản trị cao nhất, kiến trúc khớp với thiết bị, dễ bị ứng dụng có cơ chế "
     "chống can thiệp phát hiện, và kết luận có lỗ hổng hay không vẫn do người kiểm thử."),
    ("Bảng 1.3 là đánh giá tổng hợp của đồ án",
     "Bảng 1.3 là đánh giá tổng hợp của đồ án dựa trên các mục 1.3.1–1.3.3 và quy trình kiểm thử của MASTG [3], không "
     "phải số đo. Phân tích tĩnh mạnh với lỗ hổng phía ứng dụng, phân tích động qua máy chủ uỷ nhiệm mạnh với lỗ hổng phía "
     "máy chủ, còn can thiệp thời gian chạy đảm nhiệm phần hai phương pháp kia không với tới. Vì vậy công cụ của đồ án có "
     "phần lõi phân tích tĩnh kèm một lệnh quét động tuỳ chọn."),
    ("MobSF là khung kiểm thử bảo mật ứng dụng di động mã nguồn mở",
     "MobSF là khung kiểm thử mã nguồn mở cho Android và iOS, là công cụ duy nhất trong nhóm khảo sát kết hợp cả phân tích "
     "tĩnh lẫn động [10]. Ở chế độ tĩnh, MobSF giải nén APK, phân tích tệp kê khai, dịch ngược và quét mã bằng bộ luật, "
     "phân loại kết quả theo mức nguy hiểm, CWE và OWASP Mobile Top 10; ở chế độ động, nó cần thiết bị hoặc máy ảo để ghi "
     "lưu lượng và theo dõi thao tác tệp."),
    ("Đặc điểm khiến MobSF đặc biệt phù hợp với đề tài",
     "MobSF có REST API để tải tệp, quét và lấy kết quả JSON tự động, chạy được bằng Docker trên ARM64; đây là lý do MobSF "
     "được chọn làm công cụ đối chứng cho apiscan ở mục 3.5."),
    ("Burp Suite của PortSwigger là công cụ được sử dụng rộng rãi nhất",
     "Burp Suite của PortSwigger là công cụ uỷ nhiệm phổ biến trong kiểm thử ứng dụng web và API [11]. Khi trỏ lưu lượng "
     "của máy ảo Android qua Burp và cài chứng chỉ của Burp, mọi yêu cầu HTTPS hiện ra ở dạng rõ; Proxy Intercept, "
     "Repeater và Intruder cho phép sửa, gửi lại và thử nhiều giá trị tham số. Bản Community không có bộ quét chủ động "
     "nên phần lớn công việc là thủ công."),
    ("OWASP ZAP là công cụ uỷ nhiệm mã nguồn mở do chính OWASP phát triển",
     "OWASP ZAP là công cụ uỷ nhiệm mã nguồn mở của OWASP [12], có Active Scan tự động sinh yêu cầu tấn công tới các điểm "
     "cuối đã biết, Passive Scan chạy nền, REST API và chạy được trong Docker. Vì vậy ZAP phù hợp để điều khiển tự động và "
     "nhận danh sách điểm cuối từ phân tích tĩnh, đúng cách đồ án sử dụng ở mục 3.9."),
    ("Frida là bộ công cụ can thiệp thời gian chạy đa nền tảng",
     "Frida chèn mã JavaScript vào tiến trình đang chạy để móc hàm, đọc và sửa tham số cũng như giá trị trả về [13]; trên "
     "Android cần chạy frida-server với quyền quản trị, điều máy ảo Android Studio đáp ứng qua adb root."),
    ("Ứng dụng quan trọng nhất của Frida trong đề tài",
     "Ứng dụng chính của Frida trong kiểm thử API là vô hiệu hoá Certificate Pinning bằng cách móc vào lớp quản lý tin cậy "
     "hoặc CertificatePinner của OkHttp; trong các nhóm kỹ thuật vượt qua kiểm tra chứng chỉ được hệ thống hoá ở [21], nhóm can thiệp thời gian chạy "
     "linh hoạt nhất vì không phải sửa và ký lại APK [21]. objection đóng gói kỹ thuật này thành một lệnh [14]."),
    ("JADX là công cụ dịch ngược chuyển bytecode Dalvik",
     "JADX dịch bytecode Dalvik sang mã Java hoặc Kotlin đọc được, có giao diện đồ hoạ và dòng lệnh [15]; người kiểm thử "
     "dùng nó để lập bản đồ điểm cuối API, tìm khoá và mật khẩu cố định, và đọc logic xác thực, dù kết quả có thể sai với "
     "mã bị làm rối. apktool giải nén APK thành mã smali cùng tài nguyên và tệp kê khai dạng XML [16]: khó đọc hơn nhưng "
     "phản ánh chính xác tệp nhị phân và cho phép đóng gói lại. Hai công cụ thường được dùng bổ trợ cho nhau."),
    ("Vòng đời của một yêu cầu API điển hình gồm bốn bước.",
     "Một yêu cầu API đi qua bốn bước: ứng dụng tạo yêu cầu HTTP gồm phương thức, điểm cuối, tiêu đề xác thực "
     "(Authorization: Bearer kèm mã thông báo) và thân dữ liệu; yêu cầu được mã hoá bằng TLS và truyền đi; máy chủ xác thực "
     "bên gọi, kiểm tra quyền với tài nguyên và thực thi nghiệp vụ; cuối cùng máy chủ trả phản hồi để ứng dụng cập nhật "
     "giao diện."),
    ("Điểm cần nhấn mạnh về mặt an toàn thông tin là sự bất đối xứng",
     "Về an toàn thông tin, hai phía bất đối xứng: toàn bộ phần bên trái của Hình 1.1 — mã ứng dụng, dữ liệu trên thiết bị, "
     "cấu hình mạng — nằm trong tầm kiểm soát của người giữ thiết bị, người có thể dịch ngược và đóng gói lại ứng dụng, cài "
     "chứng chỉ riêng hay can thiệp tiến trình đang chạy. Vì vậy mọi kiểm tra chỉ đặt ở phía client không có giá trị an "
     "toàn, và đây là lý do nhóm lỗ hổng nguy hiểm nhất của OWASP API Security Top 10 là lỗi phân quyền ở phía máy chủ."),
    ("Tầng thứ nhất là bản thân ứng dụng trên thiết bị.",
     "Tầng thứ nhất là ứng dụng trên thiết bị. Vì tệp APK dịch ngược được, mọi bí mật nhúng trong mã hoặc tài nguyên — "
     "thông tin xác thực, khoá API, khoá mã hoá, điểm cuối nội bộ — đều có thể bị trích xuất; dữ liệu lưu dạng rõ trong "
     "SharedPreferences hay SQLite có thể bị đọc trên thiết bị đã root hoặc qua sao lưu khi bật allowBackup [7]; còn thành "
     "phần exported không đặt quyền cho phép ứng dụng khác gọi vào chức năng nội bộ."),
    ("Tầng thứ ba, và cũng là tầng nguy hiểm nhất",
     "Tầng thứ ba, nguy hiểm nhất, là các điểm cuối API trên máy chủ. Lỗ hổng ở tầng này không nằm trong mã ứng dụng nên "
     "không thể phát hiện bằng phân tích tệp APK; chúng chỉ lộ ra khi người kiểm thử gửi yêu cầu đã sửa đổi — đổi định danh "
     "để truy cập dữ liệu người khác, dùng lại mã thông báo hết hạn, gọi điểm cuối quản trị bằng tài khoản thường — và quan "
     "sát phản hồi. Vì vậy phân tích tĩnh không thể thay thế kiểm thử động trong bài toán bảo mật API."),
    ("So với phiên bản 2016, ba thay đổi đáng chú ý nhất như sau.",
     "So với phiên bản 2016, M1 đổi thành “Improper Credential Usage” vì phần lớn sự cố thực tế đến từ lộ thông tin xác "
     "thực; M2 “Inadequate Supply Chain Security” là mục mới; còn M9 và M10 bị đẩy xuống cuối danh sách vì nền tảng hiện "
     "đại đã có sẵn nhiều cơ chế bảo vệ mặc định [1]."),
    ("Ba mục hoàn toàn mới trong phiên bản 2023 là API6, API7 và API10.",
     "Ba mục mới của phiên bản 2023 là API6 (luồng nghiệp vụ nhạy cảm bị khai thác tự động), API7 (SSRF, khi API tự truy "
     "cập URL do người dùng cung cấp) và API10 (tin tưởng quá mức vào API bên thứ ba) [2]."),
    ("Một điểm đáng lưu ý là API1 giữ nguyên vị trí",
     "API1 giữ vị trí đầu danh sách trong cả hai phiên bản 2019 và 2023 vì đây là sai sót logic nghiệp vụ, không phải mẫu "
     "mã nhận diện được: máy chủ trả lời đúng yêu cầu nhưng cho người không có quyền hỏi. Không công cụ phân tích tĩnh nào "
     "biết bản ghi nào thuộc về ai, nên phát hiện API1 bắt buộc phải kiểm thử động với ít nhất hai tài khoản."),
    ("Hai bộ tiêu chuẩn nêu trên không thay thế mà bổ sung cho nhau",
     "Hai bộ tiêu chuẩn bổ sung cho nhau: Mobile Top 10 mô tả phần bên trái của Hình 1.1, API Security Top 10 mô tả phần "
     "bên phải, và một số rủi ro nằm ở vùng giao nhau, như M3 với API2 và M5 với API8."),
    ("Sự phân đôi này có hệ quả trực tiếp tới việc lựa chọn công cụ.",
     "Rủi ro thuần phía ứng dụng để lại dấu vết trong mã và cấu hình nên phát hiện được bằng phân tích tĩnh; rủi ro phía máy "
     "chủ (API1, API3, API4, API5) không để lại dấu vết trong APK và chỉ lộ ra khi tương tác thật với máy chủ; nhóm kênh "
     "truyền (M5, API8) nằm ở giữa. Vì vậy apiscan lấy phân tích tĩnh làm phần lõi và dùng danh sách điểm cuối trích từ mã để "
     "dẫn đường cho công cụ quét động."),
    ("Việc kiểm tra bảo mật một ứng dụng Android có thể được tiến hành theo ba hướng tiếp cận",
     "Việc kiểm tra bảo mật một ứng dụng Android dựa trên ba phương pháp: phân tích tĩnh, phân tích động qua máy chủ uỷ "
     "nhiệm và phân tích động bằng can thiệp thời gian chạy; phân tích kết hợp là cách dùng đồng thời các phương pháp này. "
     "Chúng khác nhau ở chỗ ứng dụng có được thực thi hay không, nên khác nhau về loại thông tin người kiểm thử quan sát "
     "được. Hiểu ranh giới năng lực của từng phương pháp là điều kiện để giải thích kết quả ở Chương 3: một công cụ bỏ sót "
     "lỗ hổng có thể vì công cụ yếu, nhưng cũng có thể vì phương pháp của nó về nguyên tắc không nhìn thấy lỗ hổng đó."),
]
CH1_BO_RUT = [
    "Hạn chế của phương pháp này cũng bắt nguồn từ chính bản chất",
    "apktool làm việc ở mức thấp hơn",
]

CH1_BO = [
    "Nhóm công trình thứ ba đề xuất các khung kiểm thử kết hợp",
    "Cuối cùng, chương đã khảo sát tổng quan bảy công cụ",
    "Những nội dung này là cơ sở cần thiết để Chương 2",
]


def la_tieu_de(el):
    ps = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return ps is not None and ps.get(qn("w:val")).startswith("Heading")


def sua_chuong_1(doc):
    """Chương 1 lấy từ báo cáo đợt 1, viết cho hướng benchmark bảy công cụ: tách tình hình nghiên cứu thành mục 1.5,
    viết lại khoảng trống nghiên cứu và các câu nối theo hướng công cụ apiscan, bỏ các công trình không có nguồn."""
    for prefix, text in CH1_THAY:
        replace_starting(doc, prefix, text)
    for prefix, text in CH1_RUT:
        replace_starting(doc, prefix, text)
    for prefix in CH1_BO_RUT:
        el = body_elements(doc)[find(doc, lambda t, el: t.startswith(prefix))]
        el.getparent().remove(el)
    for prefix in CH1_BO:
        el = body_elements(doc)[find(doc, lambda t, el: t.startswith(prefix))]
        el.getparent().remove(el)
    for cu, moi, cap in (("1.4.5. ", "1.5. ", "Heading2"), ("1.5. Kết luận chương 1", "1.6. Kết luận chương 1", None)):
        el = body_elements(doc)[find(doc, lambda t, el: t.startswith(cu) and la_tieu_de(el))]
        t = next(el.iter(qn("w:t")))
        t.text = t.text.replace(cu, moi, 1)
        if cap:
            el.find(qn("w:pPr") + "/" + qn("w:pStyle")).set(qn("w:val"), cap)
    bang = next(t for t in doc.tables if "Hạn chế so với đồ án" in t.rows[0].cells[-1].text)
    hang = [r for r in bang.rows if r.cells[0].text.strip().startswith("Các khung kiểm thử kết hợp")]
    if len(hang) != 1:
        raise LookupError("không thấy dòng các khung kiểm thử kết hợp trong Bảng 1.5")
    bang._tbl.remove(hang[0]._tr)
    o = [r.cells[0] for r in bang.rows if r.cells[0].text.strip() == "Nghiên cứu MobSF trên IEEE [20]"]
    if len(o) != 1:
        raise LookupError("không thấy dòng nghiên cứu MobSF trong Bảng 1.5")
    set_text(o[0].paragraphs[0]._p, "Khan và cộng sự [20]")
    mau = o[0]._tc.getparent()
    for o_moi in (
        ("Kim và cộng sự (Extractocol) [43]", "2016", "Phân tích tĩnh mã nhị phân ứng dụng Android",
         "Dựng lại các cặp yêu cầu – phản hồi HTTP và định dạng thông điệp từ APK",
         "Không phát hiện lỗ hổng; không dẫn đường cho công cụ quét động"),
        ("Mendoza & Gu (WARDroid) [42]", "2018", "Kiểm tra đầu vào của ứng dụng so với web API phía máy chủ",
         "Tìm chỗ máy chủ kiểm tra dữ liệu lỏng hơn ứng dụng",
         "Công cụ nghiên cứu riêng; không đo mức bao phủ API khi dẫn đường cho công cụ quét động sẵn có"),
    ):
        tr = copy.deepcopy(mau)
        for tc, chu in zip(tr.findall(qn("w:tc")), o_moi):
            set_text(tc.find(qn("w:p")), chu)
        bang._tbl.append(tr)




PHU_LUC_SO = {"A": "1", "B": "2", "C": "3", "D": "4", "E": "5", "F": "6"}
TIEU_DE_DOI = {
    "1.1. Tổng quan về ứng dụng Android và cơ chế giao tiếp API": "1.1. Ứng dụng Android và cơ chế giao tiếp API",
    "DANH MỤC KÍ HIỆU VÀ VIẾT TẮT": "DANH MỤC TỪ VIẾT TẮT",
    "Kí hiệu": "Từ viết tắt",
}
TIEU_DE_HOA = {"Tài liệu tham khảo": "TÀI LIỆU THAM KHẢO", "Phụ lục": "PHỤ LỤC"}


def _doi_chu(text):
    text = re.sub(r"Phụ lục ([A-F])\b", lambda m: "Phụ lục " + PHU_LUC_SO[m.group(1)], text)
    text = re.sub(r"(?<![\w.])([D-F])\.(\d+(?:\.\d+)*)", lambda m: f"PL{PHU_LUC_SO[m.group(1)]}.{m.group(2)}", text)
    text = re.sub(r"(?<![\w(-])use case", "ca sử dụng", text)
    text = re.sub(r"(?<!bản đồ )(?<![\w`-])endpoint(?![\w`-])", "điểm cuối", text)
    text = re.sub(r"(?<![\w`-])Endpoint(?![\w`-])", "Điểm cuối", text)
    text = re.sub(r"(?<![\w`-])backend(?![\w`-])", "máy chủ", text)
    return re.sub(r"(?<![\w`-])Backend(?![\w`-])", "Máy chủ", text)


def chuan_hoa_cau_truc(doc):
    """Đưa quyển về đúng mẫu trình bày của trường: phụ lục đánh số 1–6 (hình, bảng, mục thành PLn.x), tiêu đề cấp 1
    viết hoa đều và một thuật ngữ cho mỗi khái niệm (ca sử dụng, điểm cuối, máy chủ)."""
    from docx.text.paragraph import Paragraph
    body = doc.element.body
    for t in body.iter(qn("w:t")):
        if t.text:
            t.text = _doi_chu(t.text)
    for p in body.iter(qn("w:p")):
        text = "".join(t.text or "" for t in p.iter(qn("w:t")))
        st = p.find(qn("w:pPr") + "/" + qn("w:pStyle"))
        if text in TIEU_DE_DOI:
            set_text(p, TIEU_DE_DOI[text])
        elif text in TIEU_DE_HOA and st is not None and st.get(qn("w:val")).lower().startswith("heading"):
            set_text(p, TIEU_DE_HOA[text])
        sot = _doi_chu(text)
        if sot != text or re.search(r"Phụ lục [A-F]\b|(?<![\w.])[D-F]\.\d", text):
            set_text(p, sot)
    con = [("".join(t.text or "" for t in p.iter(qn("w:t")))) for p in body.iter(qn("w:p"))]
    sot = [c for c in con if re.search(r"Phụ lục [A-F]\b|(?<![\w.])[D-F]\.\d|(?<![\w(-])use case", c)]
    if sot:
        raise LookupError("còn tham chiếu cũ: " + " | ".join(c[:80] for c in sot[:5]))


MSSV = "AT190147"


TEN_DE_TAI_BIA = ("NGHIÊN CỨU CÔNG CỤ TỰ ĐỘNG PHÁT HIỆN", "LỖ HỔNG BẢO MẬT API CỦA ỨNG DỤNG ANDROID")
KHUNG_BIA = ('<w:pgBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
             '<w:top w:val="thinThickSmallGap" w:sz="24" w:space="1" w:color="000000"/>'
             '<w:left w:val="thinThickSmallGap" w:sz="24" w:space="4" w:color="000000"/>'
             '<w:bottom w:val="thickThinSmallGap" w:sz="24" w:space="1" w:color="000000"/>'
             '<w:right w:val="thickThinSmallGap" w:sz="24" w:space="4" w:color="000000"/></w:pgBorders>')


def bia_theo_mau(doc):
    """Hai trang bìa (bìa chính, bìa phụ) theo bố cục bìa đồ án khoá AT19: khối sinh viên và người hướng dẫn căn trái,
    nhãn nghiêng, tên đậm; "Hà Nội, 2026" ở chân trang. Khung viền đôi được gắn vào section bìa ở phan_trang_theo_mau."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.text.paragraph import Paragraph
    logo = os.path.join(HERE, "hinh", "logo_kma_bia.png")
    els = body_elements(doc)
    het_bia = find(doc, lambda t, el: t == "MỤC LỤC")
    if not is_page_break_only(els[het_bia - 1]):
        raise LookupError("không thấy ngắt trang trước MỤC LỤC")
    for el in els[:het_bia - 1]:
        el.getparent().remove(el)
    moc = els[het_bia - 1]

    def dong(text="", size=14, bold=False, italic=False, center=True, left=0, before=0, after=0, line=1.0):
        p_el = OxmlElement("w:p")
        moc.addprevious(p_el)
        para = Paragraph(p_el, doc._body)
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
        fmt = para.paragraph_format
        fmt.first_line_indent = Cm(0)
        fmt.left_indent = Cm(left)
        fmt.space_before, fmt.space_after, fmt.line_spacing = Pt(before), Pt(after), line
        if text:
            r = para.add_run(text)
            r.font.size, r.font.bold, r.font.italic, r.font.name = Pt(size), bold, italic, "Times New Roman"
        return para

    for trang in range(2):
        dong("BAN CƠ YẾU CHÍNH PHỦ", 13)
        dong("HỌC VIỆN KỸ THUẬT MẬT MÃ", 13, bold=True)
        dong("¯" * 16, 13)
        dong(before=30).add_run().add_picture(logo, height=Cm(4.2))
        dong("ĐỒ ÁN TỐT NGHIỆP", 14, before=36, after=24)
        for t in TEN_DE_TAI_BIA:
            dong(t, 16, bold=True, line=1.15)
        dong("Khoa: An toàn thông tin", 14, before=24)
        dong("Sinh viên thực hiện:", 14, italic=True, center=False, left=1.0, before=96)
        dong("Nguyễn Đức Tâm", 14, bold=True, center=False, left=1.5, before=3)
        dong("Mã sinh viên: " + MSSV, 14, bold=True, center=False, left=1.5, before=3)
        dong("Người hướng dẫn:", 14, italic=True, center=False, left=1.0, before=24)
        dong(NGUOI_HUONG_DAN_MOI, 14, bold=True, center=False, left=1.5, before=3)
        dong("Hà Nội, 2026", 14, bold=True, before=100)
        if trang == 0:
            dong().add_run().add_break(WD_BREAK.PAGE)


def build_front_and_ch1(path):
    doc = Document(path)
    els = body_elements(doc)
    for i, el in enumerate(els):
        if text_of(el).strip() == "BÁO CÁO ĐỢT 1":
            set_text(el, "ĐỒ ÁN TỐT NGHIỆP")
            if text_of(els[i + 1]).strip() == "ĐỒ ÁN TỐT NGHIỆP":
                els[i + 1].getparent().remove(els[i + 1])
    doi_ten = [t for el in els if text_of(el).strip().startswith("Người hướng dẫn:")
               for t in el.iter(qn("w:t")) if t.text and t.text.strip() == NGUOI_HUONG_DAN_CU]
    if not doi_ten:
        raise LookupError("không thấy tên người hướng dẫn trên bìa")
    for t in doi_ten:
        t.text = NGUOI_HUONG_DAN_MOI

    d2 = Document(os.path.join(HERE, "Báo cáo đợt 2.docx"))
    table = doc.tables[0]
    rows = {r.cells[0].text.strip(): r.cells[1].text.strip() for r in table.rows[1:]}
    for t in (d2.tables[0],):
        for r in t.rows[1:]:
            rows.setdefault(r.cells[0].text.strip(), r.cells[1].text.strip())
    for k, v in KY_HIEU_MOI:
        rows.setdefault(k, v)
    template = table.rows[1]._tr
    for r in table.rows[1:]:
        table._tbl.remove(r._tr)
    for k in sorted(rows, key=str.upper):
        tr = copy.deepcopy(template)
        tcs = tr.findall(qn("w:tc"))
        set_text(tcs[0].find(qn("w:p")), k)
        set_text(tcs[1].find(qn("w:p")), rows[k])
        table._tbl.append(tr)

    doi_so_hinh_1_2_va_1_3(doc)
    sua_chuong_1(doc)

    front = []
    for para in d2.paragraphs:
        if para.text.strip() == "LỜI CẢM ƠN":
            break
        front.append(para.text.strip())
    hinh_e = [renumber_ch2(t) for t in front if re.match(r"Hình 2\.\d+\.", t)]
    bang_e = [renumber_ch2(t) for t in front if re.match(r"Bảng 2\.\d+\.", t)]
    hinh_e = [doi_so_phu_luc_e(t) for t in hinh_e if t]
    bang_e = [doi_so_phu_luc_e(t) for t in bang_e if t]
    ch2_md = open(os.path.join(HERE, "Chuong2_dac_ta.md"), encoding="utf-8").read()
    hinh_ch2 = re.findall(r"^\*(Hình 2\.\d+\..*)\*$", ch2_md, re.M)
    bang_ch2 = re.findall(r"^\*(Bảng 2\.\d+\..*)\*$", ch2_md, re.M)
    ch3_md = open(os.path.join(HERE, "Chuong3.md"), encoding="utf-8").read()
    bang_ch3 = re.findall(r"^\*(Bảng 3\.\d+\..*)\*$", ch3_md, re.M)
    hinh_ch3 = re.findall(r"^\*(Hình 3\.\d+\..*)\*$", ch3_md, re.M)
    for prefix, extra in (("Hình 1.", hinh_ch2 + hinh_ch3), ("Bảng 1.", bang_ch2 + bang_ch3)):
        els = body_elements(doc)
        last = max(i for i, el in enumerate(els[:80]) if text_of(el).strip().startswith(prefix))
        anchor = els[last]
        for text in reversed(extra):
            p = copy.deepcopy(anchor)
            set_text(p, text)
            anchor.addnext(p)

    i = find(doc, lambda t, el: t == "LỜI CẢM ƠN")
    j = find(doc, lambda t, el: t == "SINH VIÊN THỰC HIỆN ĐỒ ÁN", i)
    k = max(n for n in range(i + 1, j) if text_of(body_elements(doc)[n]).strip())
    replace_paragraphs(doc, i + 1, k + 1, LOI_CAM_ON)

    i = find(doc, lambda t, el: t == "LỜI NÓI ĐẦU")
    j = find(doc, lambda t, el: t == "SINH VIÊN THỰC HIỆN ĐỒ ÁN", i)
    k = max(n for n in range(i + 1, j) if text_of(body_elements(doc)[n]).strip())
    replace_paragraphs(doc, i + 1, k + 1, LOI_NOI_DAU)

    i = find(doc, lambda t, el: t == "Tài liệu tham khảo")
    remove_range(doc, i, len(body_elements(doc)))
    bia_theo_mau(doc)
    return doc


def build_refs(path):
    doc = Document(path)
    i = find(doc, lambda t, el: t == "Tài liệu tham khảo")
    remove_range(doc, 0, i)
    els = body_elements(doc)
    page_break_before(els[0])
    entries = [el for el in els if is_ref_entry(text_of(el).strip(), el)]
    owasp = [el for el in entries if "/www-project-mobile-top-10/2023-risks/" in text_of(el)]
    for so, can_co, moi in REFS_SUA:
        el = [e for e in entries if text_of(e).startswith(f"[{so}].")]
        if len(el) != 1 or can_co not in text_of(el[0]):
            raise LookupError(f"không thấy mục [{so}] cần sửa trong danh mục tham khảo")
        set_text(el[0], moi)
    if len(owasp) != 1:
        raise LookupError("không thấy mục [1] OWASP Mobile Top 10 trong danh mục tham khảo")
    set_text(owasp[0], text_of(owasp[0]).replace("/www-project-mobile-top-10/2023-risks/", "/www-project-mobile-top-10/"))
    last = entries[-1]
    anchor = last
    for text in REFS_MOI:
        p = copy.deepcopy(last)
        set_text(p, text)
        anchor.addnext(p)
        anchor = p
    return doc


def remap_citations(doc):
    def sub(m):
        return f"[{CH2_CITE_MAP[int(m.group(1))]}]"
    for t in doc.element.body.iter(qn("w:t")):
        if t.text and "[" in t.text:
            t.text = re.sub(r"\[(\d+)\]", sub, t.text)


def build_ch2(path):
    doc = Document(path)
    i = find(doc, heading_pred("Chương 2."))
    remove_range(doc, 0, i)
    i = find(doc, lambda t, el: t == "Phụ lục")
    remove_range(doc, i, len(body_elements(doc)))
    page_break_before(body_elements(doc)[0])
    remap_citations(doc)
    rut_gon_ch2(doc)
    i = find(doc, lambda t, el: t.startswith(KET_LUAN_CH2_CU))
    set_text(body_elements(doc)[i], KET_LUAN_CH2_MOI)
    return doc


def renumber_ch2(text):
    """Đổi số Hình/Bảng 2.x sau khi rút gọn chương 2; trả về None nếu hình/bảng đó đã bị bỏ."""
    removed = []

    def sub(m):
        mapping = HINH_CH2_MAP if m.group(1) == "Hình" else BANG_CH2_MAP
        n = int(m.group(2))
        if n not in mapping:
            return m.group(0)
        if mapping[n] is None:
            removed.append(m.group(0))
            return m.group(0)
        return f"{m.group(1)} 2.{mapping[n]}"

    out = re.sub(r"(Hình|Bảng) 2\.(\d+)", sub, text)
    return None if removed and re.match(r"(Hình|Bảng) 2\.\d+\.", text) else out


def replace_starting(doc, prefix, text):
    i = find(doc, lambda t, el: t.startswith(prefix))
    set_text(body_elements(doc)[i], text)


def rut_gon_ch2(doc):
    """Chương 2 viết cho hướng benchmark bảy công cụ ban đầu; giữ phần Chương 3 còn dùng (công cụ, ứng dụng đích, môi
    trường, ma trận, gán nhãn, mối đe doạ) và bỏ chi tiết của phần benchmark chưa thực hiện để luận văn về 75–85 trang."""
    i = find(doc, heading_pred("2.1.1."))
    remove_range(doc, i, find(doc, heading_pred("2.1.6."), i))
    i = find(doc, heading_pred("2.1.6."))
    set_text(body_elements(doc)[i], text_of(body_elements(doc)[i]).replace("2.1.6.", "2.1.1.", 1))
    replace_starting(doc, E1_MO_DAU_CU, E1_MO_DAU_MOI)
    el = body_elements(doc)[find(doc, lambda t, el: t.startswith(E1_BO))]
    el.getparent().remove(el)
    i = find(doc, heading_pred("2.2.4."))
    remove_range(doc, i, find(doc, heading_pred("2.2.5."), i))
    i = find(doc, heading_pred("2.2.5."))
    set_text(body_elements(doc)[i], text_of(body_elements(doc)[i]).replace("2.2.5.", "2.2.4.", 1))
    i = find(doc, heading_pred("2.3.5."))
    remove_range(doc, i, find(doc, heading_pred("2.4."), i))
    i = find(doc, heading_pred("2.4."))
    j = find(doc, heading_pred("2.5."), i)
    replace_paragraphs(doc, i + 1, j, CH2_KICH_BAN)
    i = find(doc, heading_pred("2.5.3."))
    remove_range(doc, i, find(doc, heading_pred("2.5.6."), i))
    i = find(doc, heading_pred("2.5.6."))
    set_text(body_elements(doc)[i], text_of(body_elements(doc)[i]).replace("2.5.6.", "2.5.3."))

    replace_starting(doc, CH2_MO_DAU_CU, CH2_MO_DAU_MOI)
    replace_starting(doc, CH2_25_MO_DAU_CU, CH2_25_MO_DAU_MOI)
    i = find(doc, lambda t, el: CH2_KL_MOI_TRUONG_CU in t)
    full = text_of(body_elements(doc)[i])
    set_text(body_elements(doc)[i], full[:full.index(CH2_KL_MOI_TRUONG_CU)] + CH2_KL_MOI_TRUONG)
    replace_starting(doc, CH2_KL_THIET_KE_CU, CH2_KL_THIET_KE_MOI)
    for el in body_elements(doc):
        full = text_of(el)
        if ", trình bày ở mục 2.5." in full:
            set_text(el, full.replace(", trình bày ở mục 2.5.", "."))

    i = find(doc, lambda t, el: t.startswith("Bảng 2.18."))
    tbl = body_elements(doc)[i + 1]
    for tr in list(tbl.iter(qn("w:tr"))):
        if "Likert" in text_of(tr):
            tr.getparent().remove(tr)
            continue
        for p in tr.iter(qn("w:p")):
            if DE_DOA_SACH_CU in text_of(p):
                set_text(p, DE_DOA_SACH_MOI)

    replace_starting(doc, E16_CU, E16_MOI)
    con_bo = [text_of(el) for el in body_elements(doc)
              for m in re.finditer(r"(Hình|Bảng) 2\.(\d+)\b", text_of(el))
              if (HINH_CH2_MAP if m.group(1) == "Hình" else BANG_CH2_MAP).get(int(m.group(2)), 0) is None]
    if con_bo:
        raise LookupError("còn tham chiếu tới hình/bảng đã bỏ ở chương 2: " + " | ".join(s[:80] for s in con_bo))
    for t in doc.element.body.iter(qn("w:t")):
        if t.text and re.search(r"(Hình|Bảng) 2\.\d", t.text):
            t.text = renumber_ch2(t.text) or t.text
    stale = [text_of(el) for el in body_elements(doc)
             if re.search(r"(2\.3\.[56]\b|2\.5\.[456]\b|2\.1\.[2-6]\b|2\.2\.5\b|TC-01\.)", text_of(el))]
    if stale:
        raise LookupError("còn tham chiếu tới phần đã bỏ ở chương 2: " + " | ".join(s[:80] for s in stale))


PHU_LUC_E_TIEU_DE = "Phụ lục E. Công cụ, ứng dụng đích và môi trường thực nghiệm"
PHU_LUC_E_MO_DAU = (
    "Phụ lục này trình bày phần khảo sát và chuẩn bị thực nghiệm làm cơ sở cho Chương 3. Mục E.1 tóm tắt đặc trưng và so "
    "sánh bảy công cụ đã giới thiệu ở Chương 1, kết thúc bằng sơ đồ quyết định ánh xạ từ đặc trưng của lỗ hổng sang công "
    "cụ phù hợp. Mục E.2 trình bày ứng dụng đích InsecureBankv2: luồng nghiệp vụ, các điểm cuối API và tập lỗ hổng đã "
    "biết đóng vai trò đáp án chuẩn. Mục E.3 mô tả môi trường thực nghiệm và cách triển khai "
    "từng công cụ. Mục E.4 tóm tắt mười hai kịch bản kiểm thử. Mục E.5 trình bày ma trận kiểm thử, quy ước gán nhãn kết "
    "quả và các mối đe doạ tới tính hợp lệ của phép đo.")
PHU_LUC_E_DOAN_CU = "Chương 1 đã kết luận rằng không một phương pháp kiểm tra đơn lẻ nào"
PHU_LUC_E_DOAN_MOI = (
    "Phần khảo sát và chuẩn bị trong phụ lục này là cơ sở lựa chọn kỹ thuật và đối chứng cho công cụ apiscan; ma trận "
    "kiểm thử bảy công cụ mới được chạy một phần (JADX, apktool, MobSF và OWASP ZAP). Các kết quả của phụ lục được dùng ở "
    "Chương 3: bộ đáp án InsecureBankv2 để đo recall, quy ước gán nhãn để "
    "gán nhãn cảnh báo trên ứng dụng thật, và phân tích ranh giới năng lực để chọn kỹ thuật cho công cụ.")
HEADING_HA_CAP = {"Heading1": "Heading2", "Heading2": "Heading3", "Heading3": "Heading4"}


def doi_so_phu_luc_e(text):
    text = re.sub(r"\b(Hình|Bảng|[Mm]ục) 2\.(\d)", r"\1 E.\2", text)
    text = re.sub(r"^2\.(\d)", r"E.\1", text)
    text = text.replace("Nguyên tắc xuyên suốt của chương", "Nguyên tắc xuyên suốt của phụ lục")
    return text.replace("Chương này", "Phụ lục này").replace("chương này", "phụ lục này")


def build_phu_luc_e(path):
    """Chương 2 của Báo cáo đợt 2 (hướng benchmark) trở thành Phụ lục E: hạ một cấp tiêu đề, đánh số 2.x → E.x, bỏ mục
    kết luận chương để luận văn giữ đúng ba chương, chương 2 dành cho đặc tả công cụ."""
    doc = build_ch2(path)
    els = body_elements(doc)
    set_text(els[0], PHU_LUC_E_TIEU_DE)
    i = find(doc, heading_pred("2.6."))
    remove_range(doc, i, len(body_elements(doc)))
    replace_starting(doc, CH2_MO_DAU_MOI[:40], PHU_LUC_E_MO_DAU)
    replace_starting(doc, PHU_LUC_E_DOAN_CU, PHU_LUC_E_DOAN_MOI)
    for p in doc.element.body.iter(qn("w:p")):
        st = p.find(qn("w:pPr") + "/" + qn("w:pStyle"))
        if st is not None and st.get(qn("w:val")) in HEADING_HA_CAP:
            st.set(qn("w:val"), HEADING_HA_CAP[st.get(qn("w:val"))])
    for t in doc.element.body.iter(qn("w:t")):
        if t.text:
            t.text = doi_so_phu_luc_e(t.text)
    stale = [text_of(el) for el in body_elements(doc)
             if re.search(r"(Hình|Bảng|[Mm]ục) 2\.\d|^2\.\d", text_of(el))]
    if stale:
        raise LookupError("Phụ lục E còn số cũ: " + " | ".join(s[:80] for s in stale))
    return doc


def build_appendix(path):
    doc = Document(path)
    i = find(doc, lambda t, el: t == "Phụ lục")
    remove_range(doc, 0, i)
    i = find(doc, lambda t, el: t == "Tài liệu tham khảo")
    remove_range(doc, i, len(body_elements(doc)))
    page_break_before(body_elements(doc)[0])
    for t in doc.element.body.iter(qn("w:t")):
        if t.text and re.search(r"(Hình|Bảng|[Mm]ục) 2\.\d", t.text):
            t.text = doi_so_phu_luc_e(renumber_ch2(t.text) or t.text)
    return doc


def from_markdown(md, tmp):
    out = os.path.join(tmp, os.path.basename(md).replace(".md", ".docx"))
    subprocess.run([sys.executable, os.path.join(HERE, "xuat_docx.py"), md, out], check=True, stdout=subprocess.DEVNULL)
    doc = Document(out)
    page_break_before(body_elements(doc)[0])
    return doc


def fix_styles(doc):
    """Các style Heading, Body Text, Caption của bản gốc là mặc định của Word (Cambria xanh, không thụt dòng); chương
    1–2 định dạng trực tiếp nên không bị ảnh hưởng, còn chương 3 và kết luận dùng style thuần và nhận định nghĩa
    style của bản gốc khi ghép, nên các style này phải đúng định dạng luận văn."""
    spec = {"Heading 1": (28, True, False, True), "Heading 2": (26, True, False, False),
            "Heading 3": (26, True, True, False), "Caption": (24, False, True, True)}
    for name, (size, bold, italic, center) in spec.items():
        st = doc.styles[name]
        f = st.font
        f.name = "Times New Roman"
        f.size = Pt(size / 2)
        f.bold = bold
        f.italic = italic
        rfonts = st.element.rPr.find(qn("w:rFonts"))
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rfonts.attrib.pop(qn(a), None)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(a), "Times New Roman")
        color = st.element.rPr.find(qn("w:color"))
        if color is not None:
            st.element.rPr.remove(color)
        if center:
            st.paragraph_format.alignment = 1
        st.paragraph_format.space_before = Pt(6)
        st.paragraph_format.space_after = Pt(6)
    body = doc.styles["Body Text"].paragraph_format
    body.first_line_indent = Pt(28.35)
    body.alignment = 3
    body.space_after = Pt(6)


def to_a4(doc):
    """Đổi mọi section sang A4 (giữ lề) và co các bảng có độ rộng cố định vượt vùng chữ mới theo tỉ lệ."""
    for section in doc.sections:
        section.page_width, section.page_height = Cm(21), Cm(29.7)
    sect = doc.sections[-1]
    text_w = int((sect.page_width - sect.left_margin - sect.right_margin) / 635)
    for tbl in doc.element.body.iter(qn("w:tbl")):
        grid = tbl.find(qn("w:tblGrid"))
        cols = grid.findall(qn("w:gridCol")) if grid is not None else []
        total = sum(int(c.get(qn("w:w"))) for c in cols)
        if total <= text_w:
            continue
        ratio = text_w / total
        for c in cols:
            c.set(qn("w:w"), str(int(int(c.get(qn("w:w"))) * ratio)))
        for tcw in tbl.iter(qn("w:tcW")):
            if tcw.get(qn("w:type")) == "dxa":
                tcw.set(qn("w:w"), str(int(int(tcw.get(qn("w:w"))) * ratio)))


TIEU_DE_PHAN_DAU = ("MỤC LỤC", "DANH MỤC KÍ HIỆU VÀ VIẾT TẮT", "DANH MỤC HÌNH VẼ", "DANH MỤC BẢNG", "LỜI CẢM ƠN",
                    "LỜI NÓI ĐẦU")


def is_page_break_only(el):
    return (el.tag == qn("w:p") and not text_of(el).strip()
            and any(br.get(qn("w:type")) == "page" for br in el.iter(qn("w:br"))))


def phan_trang_theo_mau(doc):
    """Bìa không đánh số, phần đầu đánh i, ii, …, từ Chương 1 đánh lại 1, 2, … như mẫu đồ án của Học viện; tiêu đề phần
    đầu có outline level để vào mục lục. Đoạn chỉ chứa ngắt trang được thay bằng pageBreakBefore để mục lục dài đúng bội
    số trang không đẩy ra một trang trắng."""
    els = body_elements(doc)
    muc_luc = next(i for i, el in enumerate(els) if text_of(el).strip() == "MỤC LỤC")
    ch1 = next(i for i, el in enumerate(els) if text_of(el).strip().startswith("Chương 1. "))
    for i in range(muc_luc, ch1):
        if text_of(els[i]).strip() in TIEU_DE_PHAN_DAU:
            ppr = els[i].find(qn("w:pPr"))
            lvl = OxmlElement("w:outlineLvl")
            lvl.set(qn("w:val"), "0")
            ppr.append(lvl)

    body_sect = doc.element.body.find(qn("w:sectPr"))

    def section_break(el, roman):
        prev = el.getprevious()
        el.getparent().remove(el)
        ppr = prev.find(qn("w:pPr"))
        if ppr is None:
            ppr = OxmlElement("w:pPr")
            prev.insert(0, ppr)
        sect = copy.deepcopy(body_sect)
        for ref in sect.findall(qn("w:footerReference")):
            if not roman:
                sect.remove(ref)
        if roman:
            pg = OxmlElement("w:pgNumType")
            pg.set(qn("w:fmt"), "lowerRoman")
            pg.set(qn("w:start"), "1")
            sect.find(qn("w:pgMar")).addnext(pg)
        ppr.append(sect)

    if not (is_page_break_only(els[muc_luc - 1]) and is_page_break_only(els[ch1 - 1])):
        raise LookupError("không thấy ngắt trang trước MỤC LỤC hoặc trước Chương 1")
    section_break(els[muc_luc - 1], roman=False)
    sect_bia = els[muc_luc - 2].find(qn("w:pPr")).find(qn("w:sectPr"))
    sect_bia.find(qn("w:pgMar")).addnext(etree.fromstring(KHUNG_BIA))
    cuoi_phan_dau = els[ch1 - 1].getprevious()
    section_break(els[ch1 - 1], roman=True)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), "1")
    body_sect.find(qn("w:pgMar")).addnext(pg)

    for i in range(muc_luc, ch1 - 1):
        el = els[i]
        if is_page_break_only(el) and els[i + 1].tag == qn("w:p"):
            page_break_before(els[i + 1])
            el.getparent().remove(el)

    for pbb in cuoi_phan_dau.iter(qn("w:pageBreakBefore")):
        pbb.getparent().remove(pbb)
    p = cuoi_phan_dau.getprevious()
    while (p is not None and p.tag == qn("w:p") and not text_of(p).strip()
           and next(p.iter(qn("w:drawing")), None) is None):
        truoc = p.getprevious()
        p.getparent().remove(p)
        p = truoc


def sua_bo_cuc(doc):
    """Bảng 1.2 của báo cáo đợt 1 thiếu dấu "Mới" ở API7 (SSRF là mục mới của bản 2023 [2]); Chương 3 ghép sau Chương 2 qua
    docxcompose không tự sang trang như các chương khác."""
    for tbl in doc.tables:
        rows = {r.cells[0].text.strip(): r for r in tbl.rows}
        if "API6" in rows and "API7" in rows:
            mau = rows["API6"].cells[-1]._tc
            dich = rows["API7"].cells[-1]._tc
            for p_el in dich.findall(qn("w:p")):
                dich.remove(p_el)
            for p_el in mau.findall(qn("w:p")):
                dich.append(copy.deepcopy(p_el))
            break
    else:
        raise LookupError("không thấy Bảng 1.2 có dòng API6/API7")
    els = body_elements(doc)
    i = next(n for n, el in enumerate(els) if text_of(el).strip().startswith("Chương 3. "))
    if not is_page_break_only(els[i - 1]) and els[i].find(qn("w:pPr")).find(qn("w:pageBreakBefore")) is None:
        page_break_before(els[i])


def tieu_de_chuong_theo_mau(doc):
    """Mẫu ghi tiêu đề chương là "Chương N. TÊN IN HOA" (mục lục giữ nguyên dạng này, thân bài hiển thị in hoa toàn bộ);
    chương 1–2 lấy từ báo cáo đợt viết thường, chương 3 từ Markdown viết hoa toàn bộ."""
    for el in body_elements(doc):
        m = re.match(r"(?i)chương (\d)\. (.+)", text_of(el).strip())
        if not m or el.find(qn("w:pPr")) is None or el.find(qn("w:pPr")).find(qn("w:pStyle")) is None:
            continue
        set_text(el, f"Chương {m.group(1)}. {m.group(2).upper()}")
        r = el.find(qn("w:r"))
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            r.insert(0, rpr)
        if rpr.find(qn("w:caps")) is None:
            caps = OxmlElement("w:caps")
            anchor = next((c for c in rpr if c.tag in (qn("w:smallCaps"), qn("w:strike"), qn("w:dstrike"),
                                                       qn("w:outline"), qn("w:shadow"), qn("w:emboss"),
                                                       qn("w:imprint"), qn("w:noProof"), qn("w:snapToGrid"),
                                                       qn("w:vanish"), qn("w:webHidden"), qn("w:color"),
                                                       qn("w:spacing"), qn("w:w"), qn("w:kern"), qn("w:position"),
                                                       qn("w:sz"), qn("w:szCs"), qn("w:highlight"), qn("w:u"),
                                                       qn("w:effect"), qn("w:vertAlign"), qn("w:lang"))), None)
            if anchor is None:
                rpr.append(caps)
            else:
                anchor.addprevious(caps)


def ask_update_fields(doc):
    settings = doc.settings.element
    el = settings.find(qn("w:updateFields"))
    if el is None:
        el = OxmlElement("w:updateFields")
        settings.append(el)
    el.set(qn("w:val"), "true")


def main():
    d1 = os.path.join(HERE, "Báo cáo đợt 1.docx")
    d2 = os.path.join(HERE, "Báo cáo đợt 2.docx")
    with tempfile.TemporaryDirectory() as tmp:
        master = build_front_and_ch1(d1)
        fix_styles(master)
        composer = Composer(master)
        composer.append(from_markdown(os.path.join(HERE, "Chuong2_dac_ta.md"), tmp))
        composer.append(from_markdown(os.path.join(HERE, "Chuong3.md"), tmp))
        composer.append(from_markdown(os.path.join(HERE, "KetLuan.md"), tmp))
        composer.append(build_refs(d1))
        composer.append(from_markdown(os.path.join(HERE, "PhuLucF.md"), tmp))
        thay_cau(composer.doc)
        to_a4(composer.doc)
        phan_trang_theo_mau(composer.doc)
        tieu_de_chuong_theo_mau(composer.doc)
        chuan_hoa_cau_truc(composer.doc)
        sua_bo_cuc(composer.doc)
        ask_update_fields(composer.doc)
        composer.save(OUT)
    sua_ooxml.normalize(OUT)
    print("Đã ghép:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
