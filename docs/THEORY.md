# CƠ SỞ LÝ THUYẾT MÃ HÓA ĐƯỜNG TRUYỀN SỐ VÀ PHÂN TÍCH TÍN HIỆU (`THEORY.md`)

Tài liệu này trình bày nền tảng khoa học và toán học của hệ thống **Digital Line Coding & Signal Visualizer**, đồng thời phân biệt rõ giữa đặc tính lý thuyết (trên chuỗi ngẫu nhiên vô hạn hoặc mạch vật lý lý tưởng) và hành vi quan sát được trong mô phỏng rời rạc bản ghi hữu hạn.

---

## 1. Hệ thống truyền thông số và chuỗi bit nhị phân

Trong một hệ thống truyền thông số băng gốc (*baseband digital communication system*), thông tin nguồn sau khi số hóa được biểu diễn thành một **chuỗi bit nhị phân** (*binary bitstream*) rời rạc:

$$
b = (b_0, b_1, \dots, b_{K-1}), \quad b_k \in \{0, 1\}
$$

Chuỗi bit logic này không thể truyền trực tiếp trên môi trường vật lý (cáp đồng xoắn đôi, cáp đồng trục, đường truyền PCB) dưới dạng khái niệm trừu tượng mà cần được ánh xạ sang một tín hiệu điện áp hoặc dòng điện theo thời gian $x(t)$ gọi là **tín hiệu mã hóa đường truyền** (*line-coded baseband signal*).

Các tham số thời gian và lấy mẫu cơ bản của tín hiệu băng gốc gồm:

- **Tốc độ bit (*Bit rate*):** $R_b$ (đơn vị: $\text{bit/s}$ hay $\text{bps}$), là số bit nhị phân được truyền trong mỗi giây.
- **Chu kỳ bit (*Bit duration*):** $T_b = \dfrac{1}{R_b}$ (đơn vị: $\text{s}$).
- **Tốc độ ký hiệu / chip (*Symbol / Chip rate*):** $R_s$ (đơn vị: $\text{baud}$ hay $\text{symbol/s}$), là số khoảng mức tín hiệu rời rạc được phát trong mỗi giây. Nếu một mã nhóm $g$ bit đầu vào thành $l$ mức phát liên tiếp, ta có:
  $$
  R_s = \frac{l}{g} R_b, \qquad T_s = \frac{1}{R_s} = \frac{g}{l} T_b
  $$
  trong đó $T_s$ là **chu kỳ ký hiệu / chip** (*symbol / chip duration*, đơn vị: $\text{s}$).
- **Tần số lấy mẫu (*Sampling frequency*):** Trong mô phỏng số rời rạc, mỗi chu kỳ bit $T_b$ được biểu diễn bằng $N_{\text{spb}}$ mẫu (`SPB`, *samples per bit*), dẫn tới:
  $$
  F_s = R_b \cdot N_{\text{spb}} \quad (\text{Hz}), \qquad \Delta t = \frac{1}{F_s} \quad (\text{s})
  $$
  Số mẫu trên mỗi khoảng ký hiệu/chip là $N_{\text{sps}} = N_{\text{spb}} \cdot \dfrac{g}{l}$. Để $N_{\text{sps}}$ là số nguyên cho mọi mã từ $2\text{B1Q}$ ($g/l = 2$), Manchester ($g/l = 1/2$) đến $8\text{B6T}$ ($g/l = 4/3$), hệ thống yêu cầu $N_{\text{spb}}$ chia hết cho $6$ (cụ thể các mức $24, 60, 120$).
- **Thời lượng quan sát (*Observation duration*):** Với chuỗi sau đệm gồm $K_p$ bit và tổng số mẫu $N = K_p \cdot N_{\text{spb}}$, lưới thời gian rời rạc là $t[n] = \dfrac{n}{F_s}$ với $n = 0, 1, \dots, N - 1$, và tổng thời lượng quan sát đúng bằng $T_{\text{obs}} = \dfrac{N}{F_s} = K_p T_b$.

---

## 2. Mã hóa đường truyền (Line Coding)

**Mã hóa đường truyền** là quá trình chuyển đổi chuỗi bit nhị phân thành dạng sóng điện áp rời rạc nhiều mức hoặc hai mức nhằm đáp ứng các yêu cầu thực tế của kênh truyền vật lý:

1. **Cân bằng thành phần một chiều (DC Balance):** Nhiều kênh truyền có biến áp cách ly hoặc tụ ghép xoay chiều (*AC coupling*) không cho phép truyền thành phần $f = 0\,\text{Hz}$. Tín hiệu có thành phần DC lớn sẽ gây trôi đường nền (*baseline wandering*).
2. **Hỗ trợ khôi phục xung nhịp (Clock Recovery / Self-synchronization):** Các sườn chuyển mức điện áp cung cấp thông tin pha cho mạch thu đồng bộ. Chuỗi kéo dài không chuyển mức làm tăng rủi ro trượt xung nhịp.
3. **Hiệu quả băng thông (Bandwidth Efficiency):** Truyền nhiều bit trên mỗi ký hiệu (như 2B1Q, 8B6T) hoặc giảm tốc độ biến thiên cơ bản (như MLT-3) giúp thu hẹp độ rộng phổ yêu cầu.
4. **Độ phức tạp và khả năng phát hiện lỗi:** Một số mã khối như 8B6T dùng bảng từ mã dư thừa cho phép kiểm soát disparity và tách biệt từ mã dữ liệu với từ mã điều khiển.

> **Lưu ý về quy ước (Convention Disclosure):** Các giáo trình truyền thông số có thể sử dụng quy ước phân cực khác nhau cho NRZ-L, Manchester (quy ước G.E. Thomas so với IEEE 802.3) hoặc bảng ánh xạ 2B1Q. Toàn bộ hệ thống tuân thủ nhất quán quy ước trong `docs/ALGORITHMS.md`, với biên độ danh định $A > 0$ ($\text{V}$).

---

## 3. Bảy phương pháp mã hóa đường truyền

### 3.1. NRZ-L (Non-Return-to-Zero Level)

- **Nguyên lý hoạt động:** Mã cực tính hai mức không nhớ (*memoryless polar code*), ánh xạ trực tiếp giá trị logic của từng bit sang một mức điện áp hằng trong suốt chu kỳ bit $T_b$.
- **Quy tắc mã hóa:** $0 \mapsto -A$, $1 \mapsto +A$.
- **Tập mức điện áp:** $\{-A, +A\}$ ($\text{V}$).
- **Chuyển trạng thái:** Không có trạng thái nội; mức đầu ra chỉ phụ thuộc bit hiện tại.
- **Biểu diễn toán học:**
  $$
  x(t) = \sum_{k=0}^{K-1} a_k \, p_{T_b}(t - k T_b), \qquad a_k = (2b_k - 1)A
  $$
  với $p_{T}(t) = 1$ khi $0 \le t < T$ và $0$ ở nơi khác.
- **Quan hệ tốc độ:** $g = 1, l = 1 \Rightarrow R_s = R_b$, $T_s = T_b$.
- **Ví dụ minh họa (`1011`, $A = 1\,\text{V}$):** $a = [+1, -1, +1, +1]\,\text{V}$.
- **Đặc điểm và ứng dụng:** Đơn giản, công suất trung bình $A^2$, búp chính phổ lý thuyết đến $R_b$, nhưng **không cân bằng DC** và **không tự đồng bộ** khi gặp chuỗi bit `0` hoặc `1` kéo dài. Thường dùng ở mạch nội bộ tốc độ thấp hoặc giao tiếp ngắn không ghép AC (ví dụ chuẩn nối tiếp UART/RS-232 mức logic).

### 3.2. NRZ-I (Non-Return-to-Zero Inverted)

- **Nguyên lý hoạt động:** Mã hóa vi sai theo mức: thông tin nằm ở sự **có hay không chuyển mức** tại đầu chu kỳ bit, không nằm ở cực tính tuyệt đối, giúp miễn nhiễm với hiện tượng đảo dây tín hiệu (*polarity inversion*).
- **Quy tắc mã hóa:** Khởi tạo trạng thái trước $t = 0$ là $a_{-1} = -A$. Tại đầu bit $k$: gặp bit `1` thì đảo cực ($a_k = -a_{k-1}$); gặp bit `0` thì giữ nguyên mức ($a_k = a_{k-1}$).
- **Tập mức điện áp:** $\{-A, +A\}$ ($\text{V}$).
- **Chuyển trạng thái:**
  $$
  a_k = (-1)^{b_k} a_{k-1} = (-A)(-1)^{\sum_{i=0}^{k} b_i}
  $$
- **Biểu diễn toán học:** $x(t) = \sum_{k=0}^{K-1} a_k \, p_{T_b}(t - kT_b)$.
- **Quan hệ tốc độ:** $g = 1, l = 1 \Rightarrow R_s = R_b$, $T_s = T_b$.
- **Ví dụ minh họa (`1011`, $A = 1\,\text{V}$, $a_{-1} = -1$):**
  - $b_0 = 1 \Rightarrow$ đảo sang $+1$; $b_1 = 0 \Rightarrow$ giữ $+1$; $b_2 = 1 \Rightarrow$ đảo sang $-1$; $b_3 = 1 \Rightarrow$ đảo sang $+1$.
  - Kết quả: $a = [+1, +1, -1, +1]\,\text{V}$.
- **Đặc điểm và ứng dụng:** Miễn nhiễm đảo cực tính, mật độ chuyển mức tốt trên chuỗi bit `1` nhưng vẫn mất chuyển mức trên chuỗi bit `0` kéo dài và vẫn có nguy cơ DC trên chuỗi `0` dài. Được sử dụng trong USB (kết hợp chèn bit *bit stuffing*) và 100BASE-FX / FDDI (kết hợp mã 4B/5B).

### 3.3. Manchester (Quy ước IEEE 802.3)

- **Nguyên lý hoạt động:** Chia mỗi chu kỳ bit $T_b$ thành hai nửa chu kỳ (*chip*) dài $T_s = T_b/2$ và luôn cưỡng bức một sườn chuyển mức tại chính giữa mỗi bit.
- **Quy tắc mã hóa (IEEE 802.3):** $0 \mapsto (+A, -A)$ (chuyển từ cao xuống thấp ở giữa bit); $1 \mapsto (-A, +A)$ (chuyển từ thấp lên cao ở giữa bit).
- **Tập mức điện áp:** $\{-A, +A\}$ ($\text{V}$).
- **Chuyển trạng thái:** Không nhớ giữa các bit; mỗi bit phát 2 chip đối dấu $(c_{2k}, c_{2k+1}) = ((1 - 2b_k)A, (2b_k - 1)A)$.
- **Biểu diễn toán học:**
  $$
  x(t) = \sum_{k=0}^{K-1} (1 - 2b_k)A \left[ p_{T_b/2}(t - kT_b) - p_{T_b/2}\!\left(t - kT_b - \frac{T_b}{2}\right) \right]
  $$
- **Quan hệ tốc độ:** $g = 1, l = 2 \Rightarrow R_s = 2 R_b$, $T_s = T_b / 2$.
- **Ví dụ minh họa (`1011`, $A = 1\,\text{V}$):** $c = [-1, +1,\; +1, -1,\; -1, +1,\; -1, +1]\,\text{V}$.
- **Đặc điểm và ứng dụng:** **Triệt tiêu hoàn toàn DC trên từng bit riêng lẻ** ($\int_{kT_b}^{(k+1)T_b} x(t)\,dt = 0$), luôn có ít nhất 1 chuyển mức mỗi bit giúp khôi phục xung nhịp tin cậy, nhưng đổi lại **tốc độ chip và băng thông gấp đôi NRZ** (búp chính phổ lý thuyết lên tới $2 R_b$). Ứng dụng điển hình trong chuẩn Ethernet 10BASE-T / 10BASE5 (IEEE 802.3).

### 3.4. Differential Manchester

- **Nguyên lý hoạt động:** Kết hợp cơ chế chuyển mức giữa bit của Manchester với mã hóa vi sai ở đầu bit để vừa tự đồng bộ, vừa cân bằng DC và miễn nhiễm đảo cực tính.
- **Quy tắc mã hóa:** Khởi tạo mức nửa sau trước $t = 0$ là $e_{-1} = -A$. Với mỗi bit $k$:
  - Nếu $b_k = 0$: đảo mức tại đầu bit ($f_k = -e_{k-1}$).
  - Nếu $b_k = 1$: giữ nguyên mức tại đầu bit ($f_k = e_{k-1}$).
  - Luôn đảo mức tại giữa bit: nửa sau $e_k = -f_k$.
- **Tập mức điện áp:** $\{-A, +A\}$ ($\text{V}$).
- **Chuyển trạng thái:** Từ $e_k = -f_k$, suy ra khi $b_k = 0$ thì $e_k = e_{k-1}$ và khi $b_k = 1$ thì $e_k = -e_{k-1}$, tức là:
  $$
  e_k = (-A)(-1)^{\sum_{i=0}^{k} b_i}, \qquad f_k = -e_k
  $$
- **Biểu diễn toán học:**
  $$
  x(t) = \sum_{k=0}^{K-1} \left[ f_k \, p_{T_b/2}(t - kT_b) + e_k \, p_{T_b/2}\!\left(t - kT_b - \frac{T_b}{2}\right) \right]
  $$
- **Quan hệ tốc độ:** $g = 1, l = 2 \Rightarrow R_s = 2 R_b$, $T_s = T_b / 2$.
- **Ví dụ minh họa (`1011`, $A = 1\,\text{V}$, $e_{-1} = -1$):**
  - $b_0 = 1$: giữ đầu $-1$, giữa đảo $+1 \Rightarrow (-1, +1)$.
  - $b_1 = 0$: đảo đầu $-1$, giữa đảo $+1 \Rightarrow (-1, +1)$.
  - $b_2 = 1$: giữ đầu $+1$, giữa đảo $-1 \Rightarrow (+1, -1)$.
  - $b_3 = 1$: giữ đầu $-1$, giữa đảo $+1 \Rightarrow (-1, +1)$.
  - Kết quả: $c = [-1, +1,\; -1, +1,\; +1, -1,\; -1, +1]\,\text{V}$.
- **Đặc điểm và ứng dụng:** Giữ toàn bộ ưu điểm triệt tiêu DC và tự đồng bộ của Manchester đồng thời miễn nhiễm đảo dây tín hiệu, vẫn tiêu tốn băng thông $2 R_b$. Được dùng trong mạng Token Ring (IEEE 802.5).

### 3.5. 2B1Q (2 Binary 1 Quaternary)

- **Nguyên lý hoạt động:** Mã đa mức biên độ PAM-4 không nhớ, nhóm mỗi 2 bit liên tiếp (MSB trước) thành một ký hiệu 4 mức theo mã Gray để giảm lỗi bit khi nhiễu nhỏ làm nhầm giữa hai mức kề nhau.
- **Quy tắc mã hóa (mã Gray, MSB trước):** $00 \mapsto -3A$, $01 \mapsto -A$, $11 \mapsto +A$, $10 \mapsto +3A$. Nếu độ dài chuỗi bit đầu vào lẻ, đệm phải 1 bit `0` trước khi nhóm.
- **Tập mức điện áp:** $\{-3A, -A, +A, +3A\}$ ($\text{V}$).
- **Chuyển trạng thái:** Không nhớ giữa các cặp bit (*dibit*).
- **Biểu diễn toán học:** Với $M = K_p / 2$ ký hiệu $s_m \in \{-3A, -A, +A, +3A\}$:
  $$
  x(t) = \sum_{m=0}^{M-1} s_m \, p_{2T_b}(t - 2m T_b)
  $$
- **Quan hệ tốc độ:** $g = 2, l = 1 \Rightarrow R_s = \dfrac{1}{2} R_b$, $T_s = 2 T_b$.
- **Ví dụ minh họa (`1011`, $A = 1\,\text{V}$):** Cặp `10` $\mapsto +3\,\text{V}$, cặp `11` $\mapsto +1\,\text{V} \Rightarrow s = [+3, +1]\,\text{V}$. Với chuỗi 1 bit `1`, đệm phải thành `10` $\mapsto [+3]\,\text{V}$.
- **Đặc điểm và ứng dụng:** Giảm một nửa tốc độ baud và băng thông lý thuyết (búp chính đến $0.5 R_b$), nhưng **không có cơ chế cân bằng DC cố hữu**, **không đảm bảo chuyển mức** trên chuỗi lặp, và yêu cầu tỷ số tín hiệu trên nhiễu (SNR) cao hơn do 4 mức điện áp (ở cùng đơn vị $A$, công suất trung bình lý thuyết cho bit ngẫu nhiên đều là $\frac{9 + 1 + 1 + 9}{4} A^2 = 5 A^2$, cao hơn $A^2$ của nhóm NRZ/Manchester). Ứng dụng trong đường dây thuê bao số ISDN BRI (U-interface) và HDSL.

### 3.6. 8B6T (8 Binary 6 Ternary — 100BASE-T4)

- **Nguyên lý hoạt động:** Mã khối ánh xạ từng octet 8 bit (256 giá trị `0x00`..`0xFF`, MSB trước) sang một nhóm 6 ký hiệu tam phân $6\text{T}$ ($-A, 0, +A$) lấy từ bảng mã chuẩn hóa **IEEE Std 802.3 Clause 23 / Annex 23A (Tables 23A-1a và 23A-1b)**. Trong 256 từ mã chuẩn tắc (*canonical*), có đúng **134 từ mã có tổng trọng số bằng $0$** và **122 từ mã có tổng trọng số bằng $+1$** (không có từ mã trọng số âm hay $|w| > 1$).
- **Quy tắc mã hóa & Running Disparity (Clause 23.2.1.2.1):**
  - Chuỗi đầu vào có độ dài không chia hết cho 8 được đệm phải bằng các bit `0` tới bội số của 8.
  - Biến chênh lệch tích lũy (*running disparity*) khởi tạo $D_0 = 0$.
  - Với khối thứ $m$ có từ mã chuẩn tắc $c_m = (s_0, s_1, s_2, s_3, s_4, s_5) \in \{-1, 0, +1\}^6$ và trọng số $w_m = \sum_{i=0}^{5} s_i \in \{0, +1\}$:
    - Nếu $w_m = 0$: phát nguyên bản $A \cdot c_m$; $D_{m+1} = D_m$.
    - Nếu $w_m = +1$ và $D_m = 0$: phát nguyên bản $A \cdot c_m$; $D_{m+1} = 1$.
    - Nếu $w_m = +1$ và $D_m = 1$: phát đảo cực $-A \cdot c_m$; $D_{m+1} = 0$.
  - Hệ quả: Tại mọi biên khối 6T, tổng tích lũy luôn bị chặn chặt $D_m \in \{0, 1\}$, đảm bảo **cân bằng DC dài hạn**.
- **Tập mức điện áp:** $\{-A, 0, +A\}$ ($\text{V}$).
- **Biểu diễn toán học:** Với mỗi khối 6T gồm 6 khoảng thời lượng $T_s = \frac{4}{3} T_b$:
  $$
  x(t) = \sum_{j=0}^{6M-1} v_j \, p_{T_s}(t - j T_s), \qquad v_j \in \{-A, 0, +A\}
  $$
- **Quan hệ tốc độ:** $g = 8, l = 6 \Rightarrow R_s = \dfrac{3}{4} R_b$, $T_s = \dfrac{4}{3} T_b$.
- **Ví dụ minh họa ($A = 1\,\text{V}$, $D_0 = 0$):**
  - Byte `0x00` (`00000000`): từ mã chuẩn tắc `[+1, -1, 0, 0, +1, -1]` (trọng số $0$) $\Rightarrow$ phát `[+1, -1, 0, 0, +1, -1]\,\text{V}$, $D = 0$.
  - Hai byte `0x40 0x40` (`01000000 01000000`): `0x40` có từ mã chuẩn tắc `[+1, 0, +1, 0, 0, -1]` (trọng số $+1$). Nhóm 1 ($D=0$) phát `[+1, 0, +1, 0, 0, -1]\,\text{V}$ ($D \to 1$); nhóm 2 ($D=1$) đảo dấu phát `[-1, 0, -1, 0, 0, +1]\,\text{V}$ ($D \to 0$). Tổng điện áp của 2 nhóm bằng $0\,\text{V}$.
- **Đặc điểm và ứng dụng:** Giảm tốc độ baud xuống $0.75 R_b$, cân bằng DC rất chặt ($D \in \{0, 1\}$), mọi từ mã dữ liệu đều khác `000000` nên luôn có chuyển mức. Ứng dụng trong Ethernet 100BASE-T4 (IEEE 802.3 Clause 23). *(Lưu ý: Dự án chỉ mô phỏng bộ mã hóa dữ liệu 8B6T đơn luồng và running disparity, không mô phỏng phân luồng 3 đôi dây `TX_D1`/`BI_D3`/`BI_D4` hay từ mã điều khiển khung của tầng PHY hoàn chỉnh.)*

### 3.7. MLT-3 (Multi-Level Transmit 3)

- **Nguyên lý hoạt động:** Mã hóa ba mức theo máy trạng thái hữu hạn 4 trạng thái nhằm giảm tần số cơ bản cực đại xuống $R_b / 4$ (bằng một nửa so với NRZ-I khi gặp chuỗi toàn bit `1`), từ đó giảm phát xạ điện từ (EMI).
- **Quy tắc mã hóa:** Chu trình trạng thái $C = [0, +A, 0, -A]$ khởi tạo tại chỉ số $q_{-1} = 0$ ($0\,\text{V}$). Với mỗi bit $b_k$:
  - Nếu $b_k = 1$: tăng chỉ số trạng thái theo modulo 4: $q_k = (q_{k-1} + 1) \bmod 4$.
  - Nếu $b_k = 0$: giữ nguyên chỉ số trạng thái: $q_k = q_{k-1}$.
  - Phát mức điện áp $a_k = C[q_k]$. Lưu ý hai trạng thái $0\,\text{V}$ (chỉ số 0 và 2) là phân biệt nhau vì hướng chuyển tiếp theo khác nhau ($0 \to +A$ so với $0 \to -A$).
- **Tập mức điện áp:** $\{-A, 0, +A\}$ ($\text{V}$).
- **Chuyển trạng thái:** $q_k = \left(\sum_{i=0}^{k} b_i\right) \bmod 4$, $a_k = C[q_k]$.
- **Biểu diễn toán học:** $x(t) = \sum_{k=0}^{K-1} C[q_k] \, p_{T_b}(t - kT_b)$.
- **Quan hệ tốc độ:** $g = 1, l = 1 \Rightarrow R_s = R_b$, $T_s = T_b$.
- **Ví dụ minh họa (`1011`, $A = 1\,\text{V}$, $q_{-1} = 0$):**
  - $b_0 = 1 \Rightarrow q_0 = 1 (+1)$; $b_1 = 0 \Rightarrow q_1 = 1 (+1)$; $b_2 = 1 \Rightarrow q_2 = 2 (0)$; $b_3 = 1 \Rightarrow q_3 = 3 (-1)$.
  - Kết quả: $a = [+1, +1, 0, -1]\,\text{V}$. Chuỗi `11111` cho `[+1, 0, -1, 0, +1]\,\text{V}$ (chu kỳ 4 bit).
- **Đặc điểm và ứng dụng:** Giảm mạnh phổ cao tần (năng lượng tập trung dưới $0.5 R_b$), nhưng **không tự đồng bộ** và có thể giữ nguyên mức điện áp hằng trên chuỗi bit `0` kéo dài (ví dụ nếu dừng ở $+A$ hoặc $-A$ sẽ sinh DC cục bộ, còn chuỗi toàn `0` từ đầu giữ $0\,\text{V}$). Trong thực tế (Fast Ethernet 100BASE-TX), MLT-3 luôn đi kèm mã 4B/5B và bộ xáo trộn (*scrambler*) để giới hạn chuỗi `0` liên tiếp.

---

## 4. Biến đổi Fourier, Phổ biên độ FFT và Mật độ phổ công suất (PSD)

### 4.1. Biến đổi Fourier rời rạc (DFT) và FFT một phía

Cho bản ghi tín hiệu rời rạc thực $x[n]$ gồm $N$ mẫu ($n = 0, \dots, N-1$) lấy mẫu tại tần số $F_s$ ($\text{Hz}$). Biến đổi Fourier rời rạc (DFT) được tính nhanh bằng thuật toán FFT thực (`numpy.fft.rfft`):

$$
X[k] = \sum_{n=0}^{N-1} x[n] \, e^{-j 2\pi k n / N}, \qquad k = 0, 1, \dots, \left\lfloor \frac{N}{2} \right\rfloor
$$

Tần số ứng với mỗi bin là $f_k = k \Delta f$ với độ phân giải tần số $\Delta f = \dfrac{F_s}{N}$ ($\text{Hz}$).

Do $x[n]$ là tín hiệu thực nên phổ hai phía có tính đối xứng liên hợp ($|X[N-k]| = |X[k]|$). Để biểu diễn **phổ biên độ một phía** (*one-sided amplitude spectrum*, đơn vị $\text{V}$), năng lượng các cặp tần số âm-dương được gộp về phía tần số dương bằng hệ số trọng số $c[k]$:

$$
c[k] = \begin{cases}
1, & k = 0 \text{ (DC)} \\
1, & k = N/2 \text{ khi } N \text{ chẵn (tần số Nyquist)} \\
2, & \text{các bin tần số dương ghép cặp còn lại}
\end{cases}
$$

(với $N = 1$ thì $c = [1]$). Phổ biên độ một phía không nhân cửa sổ và không zero-padding ngầm là:

$$
A_{\text{1-sided}}[k] = \frac{c[k] \cdot |X[k]|}{N} \quad (\text{V})
$$

Với sóng sin trùng tâm bin $x[n] = A_0 \sin(2\pi k_0 n / N)$ ($0 < k_0 < N/2$), công thức trên trả về đúng $A_{\text{1-sided}}[k_0] = A_0\,\text{V}$; với tín hiệu hằng $x[n] = V_0$, tại bin DC ta có $A_{\text{1-sided}}[0] = |V_0|\,\text{V}$.

### 4.2. Mật độ phổ công suất (One-sided Periodogram PSD) và Định lý Parseval

Để đánh giá phân bố công suất tín hiệu trên từng đơn vị băng thông ($\text{V}^2/\text{Hz}$), hệ thống sử dụng ước lượng **Periodogram một phía bảo toàn DC** (không khử trung bình mặc định). Với cửa sổ thực $w[n]$ có năng lượng $U_w = \sum_{n=0}^{N-1} w^2[n] > 0$:

$$
X_w[k] = \text{rfft}(x \cdot w)[k], \qquad P_{xx}[k] = \frac{c[k] \cdot |X_w[k]|^2}{F_s \sum_{n=0}^{N-1} w^2[n]} \quad \left(\frac{\text{V}^2}{\text{Hz}}\right)
$$

Hai cửa sổ được hỗ trợ là cửa sổ chữ nhật (*boxcar*, $w[n] = 1$) và cửa sổ Hann tuần hoàn (*periodic / DFT-even Hann*, $w[n] = 0.5 - 0.5\cos(2\pi n / N)$). Ước lượng này thỏa mãn chính xác **định lý Parseval rời rạc** theo tổng bin (không dùng quy tắc hình thang):

$$
\sum_{k=0}^{\lfloor N/2 \rfloor} P_{xx}[k] \cdot \Delta f = \frac{\sum_{n=0}^{N-1} (x[n]w[n])^2}{\sum_{n=0}^{N-1} w^2[n]}
$$

Khi dùng cửa sổ chữ nhật, vế phải chính là công suất trung bình thực đo $\frac{1}{N}\sum_{n=0}^{N-1} x^2[n]$ và thành phần tại bin DC thỏa mãn $P_{xx}[0] \cdot \Delta f = \bar{x}^2 = P_{\text{DC}}$.

---

## 5. Thành phần DC và cân bằng DC

Trên bản ghi hữu hạn không nhân cửa sổ $x[0 \dots N-1]$, các đại lượng DC được định nghĩa như sau:

- **Điện áp trung bình có dấu:** $\bar{x} = \dfrac{1}{N} \sum_{n=0}^{N-1} x[n]$ ($\text{V}$).
- **Công suất DC:** $P_{\text{DC}} = \bar{x}^2$ ($\text{V}^2$).
- **Tổng công suất trung bình:** $P_{\text{total}} = \dfrac{1}{N} \sum_{n=0}^{N-1} x^2[n]$ ($\text{V}^2$).
- **Tỷ phần công suất DC:**
  $$
  \eta_{\text{DC}} = \begin{cases}
  \dfrac{P_{\text{DC}}}{P_{\text{total}}}, & P_{\text{total}} > 0 \\
  0, & P_{\text{total}} = 0
  \end{cases}
  $$
- **Phát hiện DC:** $\text{has\_dc} = (P_{\text{total}} > 0) \land (\eta_{\text{DC}} > \theta)$, với ngưỡng mặc định $\theta = 0.01$ ($1\%$).

---

## 6. Trôi đường nền (Baseline Wandering)

Khi tín hiệu băng gốc đi qua mạch ghép xoay chiều (tụ nối tầng hoặc biến áp cách ly), kênh truyền đóng vai trò một bộ lọc thông cao RC bậc nhất với hằng số thời gian $\tau = R C = (\tau / T_b) \cdot T_b$ ($\text{s}$). Trong miền thời gian rời rạc tại tần số lấy mẫu $F_s$, mô hình nhân quả bậc nhất được biểu diễn bằng phương trình truy hồi:

$$
\alpha = e^{-1 / (F_s \tau)}, \qquad \beta = 1 - \alpha = -\text{expm1}\!\left(-\frac{1}{F_s \tau}\right)
$$
$$
b[n] = \alpha \, b[n-1] + \beta \, x[n], \qquad y[n] = x[n] - b[n], \qquad b[-1] = 0\,\text{V}
$$

trong đó $b[n]$ là đường nền tích lũy (*estimated baseline*) và $y[n]$ là tín hiệu thu sau ghép AC. Khi đầu vào duy trì mức hằng $x[n] = +A$ kéo dài, nghiệm giải tích là:

$$
b[n] = A \left(1 - \alpha^{n+1}\right), \qquad y[n] = A \, \alpha^{n+1}
$$

Điều này cho thấy tín hiệu thu suy giảm mũ về $0\,\text{V}$ (*droop*): hằng số $\tau / T_b$ càng nhỏ, suy giảm càng nhanh và dễ đẩy tín hiệu vượt qua ngưỡng quyết định, gây lỗi thu. Các mã cân bằng DC (Manchester, Differential Manchester, 8B6T) làm $b[n]$ dao động nhỏ quanh $0\,\text{V}$, hạn chế tích lũy trôi đường nền.

---

## 7. Đồng bộ xung nhịp và Lệch xung nhịp (Clock Desynchronization)

Để giải mã đúng mức điện áp, bộ thu cần lấy mẫu tại tâm mỗi khoảng ký hiệu/chip lý tưởng $t_j^{\text{nom}} = (j + 0.5) T_s$ ($j = 0, \dots, M-1$). Khi dao động nội bộ thu có sai lệch tần số tương đối $\varepsilon = \text{ppm} \times 10^{-6}$ ($\varepsilon > -1$) và sai lệch pha ban đầu $\varphi$ (tính theo phần của $T_s$), chu kỳ xung nhịp thu là:

$$
T_r = \frac{T_s}{1 + \varepsilon}
$$

(với $\text{ppm} > 0$, xung nhịp thu chạy nhanh hơn phát nên $T_r < T_s$, các điểm lấy mẫu dịch dần về phía sớm hơn; ngược lại với $\text{ppm} < 0$, các điểm lấy mẫu dịch dần về phía trễ hơn).

Trong mô hình **lấy mẫu vòng hở số điểm cố định** (*open-loop fixed-count sampling*) của hệ thống (không có vòng khóa pha PLL/CDR):

- Thời điểm lấy mẫu dự kiến: $t_j = (j + 0.5) T_r + \varphi T_s$, $j = 0, \dots, M-1$.
- Điểm lấy mẫu $j$ hợp lệ khi và chỉ khi $0 \le t_j < T_{\text{obs}} = N / F_s$; các điểm ngoài miền được đánh dấu `invalid` (không cắt ép vào biên).
- Chỉ số mẫu lấy được là $n_j = \lfloor t_j F_s \rfloor$; giá trị điện áp lấy mẫu được lượng tử hóa về mức hợp lệ gần nhất trong bảng chữ cái điện áp của mã (khi đúng điểm giữa hai mức, quy ước chọn mức điện áp thấp hơn).
- Hai chỉ số đo lường phân biệt hoàn toàn nhau:
  1. **Trượt ô thời gian (*Temporal slip*):** xảy ra ở mẫu hợp lệ $j$ khi $\lfloor t_j / T_s \rfloor \ne j$ (điểm lấy mẫu đã rơi sang khoảng ký hiệu khác).
  2. **Sai khác mức quyết định (*Decision mismatch*):** xảy ra ở mẫu hợp lệ $j$ khi mức lượng tử hóa khác với mức phát dự kiến $v_j$. Chỉ số này **không phải Bit Error Rate (BER)** đầu-cuối: ví dụ trên chuỗi toàn bit `1` của NRZ-L, độ lệch lớn vẫn gây hàng trăm lần trượt ô thời gian (`slips > 0`) nhưng `mismatch = 0` vì mọi ô đều có cùng điện áp $+A$.

---

## 8. Phân biệt đặc tính lý thuyết và hành vi mô phỏng hữu hạn

| Khía cạnh | Đặc tính lý thuyết (Vô hạn / Lý tưởng) | Hành vi quan sát trong mô phỏng hữu hạn |
|---|---|---|
| **Mật độ phổ công suất (PSD)** | Kỳ vọng thống kê (*ensemble PSD*) mượt, liên tục trên quá trình ngẫu nhiên dừng vô hạn (ví dụ $\text{sinc}^2(fT_b)$ cho NRZ-L). | Periodogram trên một bản ghi hữu hạn $N$ mẫu có phương sai lớn (dao động mạnh giữa các bin kế tiếp), độ phân giải hữu hạn $\Delta f = F_s / N$ và rò rỉ phổ do cửa sổ hữu hạn. |
| **Thành phần DC** | NRZ-L/2B1Q với bit ngẫu nhiên đối xứng $P(0)=P(1)=0.5$ có kỳ vọng DC bằng $0$. | Một chuỗi ngẫu nhiên hữu hạn vẫn có chênh lệch số bit `0`/`1`, tạo ra $\bar{x} \ne 0$ và $P_{\text{DC}} > 0$. Ngược lại, Manchester/Diff Manchester triệt tiêu DC chính xác trên mọi bản ghi nguyên bit. |
| **Đệm bit nhóm (Padding)** | Dòng dữ liệu liên tục không có biên kết thúc. | Chuỗi độ dài bất kỳ phải đệm phải `0` cho 2B1Q (bội 2) và 8B6T (bội 8); bit đệm ảnh hưởng trực tiếp đến phổ và công suất của bản ghi ngắn. |
| **Trôi đường nền RC** | Xét ở trạng thái xác lập hoặc chuỗi vô hạn. | Bao gồm đáp ứng quá độ ban đầu từ điều kiện $b[-1] = 0\,\text{V}$ trong suốt thời lượng quan sát hữu hạn. |
| **Lệch xung nhịp** | Máy thu thực tế dùng mạch CDR/PLL bám pha và giải mã khung để tính BER. | Mô phỏng vòng hở không PLL, đo trượt ô (`slips`) và sai khác mức chip/symbol (`mismatch`), không đồng nhất với BER. |

---

## 9. Tài liệu tham khảo

1. IEEE Computer Society, *IEEE Std 802.3-2012 (Revision of IEEE Std 802.3-2008): IEEE Standard for Ethernet, Section Two*, Clause 23 & Annex 23A (*100BASE-T4 8B6T code tables 23A-1a and 23A-1b*).
2. IEEE Computer Society, *IEEE Std 802.3-2005: Section Two*, Clause 23.2.1.2.1 (*DC balance encoding rules*) & Annex 23A (*Tables 23A-1a and 23A-1b*).
3. Gilbert Held, *Ethernet Networks: Design, Implementation, Operation, Management* (4th ed.), Chapter 6, Table 6.3 (*8B6T Encoding*).
4. NumPy Developers, *Discrete Fourier Transform (`numpy.fft`) Documentation* (`rfft`, `rfftfreq`), https://numpy.org/doc/stable/reference/routines.fft.html.
5. SciPy Developers, *`scipy.signal.periodogram` & Signal Processing Tutorial*, https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html.
6. Tài liệu đặc tả toán học nội bộ dự án: [ALGORITHMS.md](ALGORITHMS.md), [REFERENCES.md](REFERENCES.md) và hồ sơ kiểm chứng nguồn bảng mã [provenance.md](../src/linecoding/data/provenance.md).
