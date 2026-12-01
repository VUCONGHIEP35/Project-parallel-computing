# Cấu hình máy đo (C)

## Phần cứng

| Mục | Giá trị |
|---|---|
| CPU | Intel Core Ultra 7 155H (Meteor Lake) |
| Core / thread (WSL thấy) | 11 core, 22 thread (2 thread/core) |
| Core thật của CPU | 6 P-core + 8 E-core + 2 LP E-core = 16 core, 22 thread (WSL ảo hoá topology nên báo 11×2) |
| Xung nhịp tối đa (Windows báo) | 3.8 GHz |
| L1d | 528 KiB (11 × 48 KiB) |
| L2 | 22 MiB (11 instance) |
| L3 | 24 MiB (chung) |
| RAM máy | 15.5 GiB |
| RAM cấp cho WSL | 7.8 GiB (swap 8 GiB), đặt bằng `.wslconfig` (`memory=8GB`, `swap=8GB`) |

## Phần mềm

| Mục | Giá trị |
|---|---|
| Host | Windows 11 Home 10.0.26300 |
| WSL | WSL2 3.0.5.0, kernel 6.18.58.1-microsoft-standard-WSL2 |
| Distro | Ubuntu 24.04.5 LTS (glibc 2.39) |
| GCC | 13.3.0 (Ubuntu 13.3.0-6ubuntu2~24.04.1) |
| GNU Make | 4.3 |
| OpenMP | `_OPENMP 201511` (OpenMP 4.5) |
| Cờ biên dịch | `-std=c11 -O3 -march=native -fopenmp -Wall -Wextra` (xem `make flags`) |

## Lưu ý khi đo

- `nproc` = 22, nhưng chỉ 6 P-core có hyper-threading (12 thread nhanh). 8 E-core chậm hơn, còn 2 LP E-core (nằm trên SoC tile, không dùng chung L3) chậm nhất. Speedup có thể gãy khúc ở khoảng 6–12 thread và gần như không tăng ở 21–22 thread; đó là đặc điểm CPU lai, không phải lỗi code.
- Topology WSL báo (11×2) là ảo, không khớp core thật, nên `OMP_PROC_BIND`/`OMP_PLACES` không ghim chính xác được vào P-core.
- Khác máy B (i7-12700H, 20 thread, WSL 3.6 GiB): khi so sánh số đo giữa hai máy, so speedup tương đối thay vì thời gian tuyệt đối.
- RAM WSL 7.5 GiB: dataset tới ~2–3 GiB vẫn an toàn; để so sánh được với máy B, giữ bộ dataset chung dưới ~1 GiB.
- Cắm sạc, chọn power mode "Best performance", đóng app nặng, chạy mỗi phép đo 3–5 lần lấy trung vị.

## Lô chính (01–02/12/2026)

| Mục | Giá trị |
|---|---|
| Lệnh | `P=16 scripts/run_all.sh` (E1–E5, E7, E6) |
| `P` | **16**, nhóm chốt theo số core thật Windows báo (WSL chỉ thấy 11). Dùng cho E2, E3, E4 (T = 16) và thêm vào dãy thread của E1, E5, E6, E7 |
| Dãy thread | 1, 2, 4, 6, 8, 12, 14, 16, 20, 22 |
| Số lần đo | 7 lần mỗi cấu hình, lấy trung vị |
| Thời gian | 22:51 → 00:00 (khoảng 1 giờ 10 phút) |
| Commit đo | `4bbe8f4` (nhánh `Huydz`, `dirty: false`) |
| Vị trí repo | `~/projects/Project-parallel-computing` (filesystem Linux, không qua `/mnt/d`) |
| Biến OpenMP | `OMP_PROC_BIND=close`, `OMP_PLACES=cores`, `OMP_DYNAMIC=false` |
| Điều kiện máy | Cắm sạc, power mode Best performance, tắt ngủ khi cắm sạc, đã đóng Chrome, Edge, Steam, Teams, OneDrive; `check_windows.ps1` 0 FAIL |
| Kết quả | `results/raw/E1..E7_<giờ>.csv` + `.env.json`; mọi dòng `ok = 1` |

Ghi chú: `P = 16` là số core thật, nhưng trong WSL `OMP_PLACES=cores` dựa trên topology ảo 11×2, nên với T > 11 WSL xếp 2 thread vào một "core" ảo; còn các CPU ảo đó chạy trên core thật nào là do Windows quyết định, không ghim được. Ở T = 20–22 số đo dao động mạnh và speedup tụt vì tranh CPU với Windows.

## Lệnh đã dùng

```bash
lsb_release -ds
uname -r
gcc --version | head -1
make --version | head -1
ldd --version | head -1
echo | gcc -fopenmp -dM -E - | grep _OPENMP
nproc
lscpu | grep -E "Model name|^CPU\(s\)|Thread|Core|Socket|L1d|L1i|L2|L3"
free -h
```

```powershell
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed
wsl --version
```
