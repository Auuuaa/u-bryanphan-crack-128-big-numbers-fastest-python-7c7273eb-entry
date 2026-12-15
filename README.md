# Crack 128 Big Numbers: Fastest Python Factorer

[![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Auuuaa/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb-entry/rank.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Auuuaa/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb-entry/reward.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Solver Python 3.13 (stdlib saja) yang memfaktorkan sampai 128 bilangan
hingga 2^62-1 menjadi faktor prima terurut menaik beserta multiplisitasnya.
Program membaca satu berkas `.in` dari direktori masukan
(`MAKEFUN_INPUT_DIR`, bawaan `/input`) dan menulis berkas `.out` yang
bersesuaian ke direktori keluaran (`MAKEFUN_OUTPUT_DIR`, bawaan `/output`);
bila tidak ada berkas masukan, program memakai stdin ke stdout untuk
pemeriksaan contoh. Hasil bilangan yang berulang disimpan dalam cache.

Pendekatan, dari yang termurah:

- **Strip faktor kecil lewat satu gcd primorial.** Prima di bawah 10000
  dibangun dengan sieve bytearray. Satu `math.gcd` dengan hasil kali semua
  prima di bawah 1000 menggantikan trial division 168 prima; bila gcd
  lebih dari 1, faktor-faktornya diekstrak dari nilai gcd yang jauh lebih
  kecil (trial division di sana berhenti jauh lebih awal), lalu tiap
  faktor dibagi keluar dari bilangan asal beserta multiplisitasnya
  (faktor 2 lewat bit terendah).
- **Miller-Rabin deterministik bertingkat menurut ukuran.** Set basis
  terkecil yang terbukti untuk rentangnya: {2, 7, 61} di bawah
  4.759.123.141, {2, 13, 23, 1662803} di bawah 1.122.004.669.633,
  basis prima pertama secukupnya sampai 3.474.749.660.383, dan tujuh
  basis Sinclair untuk sisanya di bawah 2^64. Sisa di bawah kuadrat prima
  terkecil yang mungkin langsung dinyatakan prima tanpa tes. Ini menolak
  strong pseudoprime dan bilangan Carmichael yang menipu basis kecil.
- **Strip faktor medium hanya untuk komposit.** Bilangan yang terbukti
  komposit di-gcd sekali dengan hasil kali prima 1000..10000, sehingga
  faktor medium terlepas tanpa rho, sementara bilangan prima tidak
  membayar gcd besar itu.
- **Cek pangkat sempurna sebelum rho.** Kuadrat sempurna lewat
  `math.isqrt` dan kubus sempurna lewat akar pangkat tiga float yang
  dikoreksi, sehingga pangkat prima besar tidak masuk rho.
- **Pollard rho bentuk Brent yang di-unroll.** Titik acuan diam selama
  satu ronde; ronde maju sejauh r langkah murni, lalu r langkah sambil
  mengumpulkan hasil kali selisih (mod diambil tiap 8 langkah, gcd tiap
  64 langkah), r berlipat dua tiap ronde. Parameter deterministik
  (mulai y=2, c=1, c naik bila gagal), batch terakhir diulang selangkah
  demi selangkah bila gcd menangkap kedua faktor sekaligus. Kedua belahan
  hasil split diproses rekursif dan faktor akhir diurutkan.

make.fun referral: j8zsssgk
