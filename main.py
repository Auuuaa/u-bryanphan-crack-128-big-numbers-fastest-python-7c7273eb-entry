import os
from math import gcd, isqrt, prod

# Prima di bawah 10000, hasil kali primorial di bawah 1000, dan hasil kali
# prima 1000..10000. Dibangun sekali saat program mulai.
PRIMES = []
PRIMORIAL = 1
MEDIUM = 1


def build_tables():
    global PRIMES, PRIMORIAL, MEDIUM
    limit = 10000
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = 0
    sieve[1] = 0
    for i in range(2, 101):
        if sieve[i]:
            sieve[i * i:limit + 1:i] = b"\x00" * ((limit - i * i) // i + 1)
    primes = []
    pos = sieve.find(1, 2)
    while pos > 0:
        primes.append(pos)
        pos = sieve.find(1, pos + 1)
    PRIMES = primes
    # 168 prima pertama berada di bawah 1000.
    PRIMORIAL = prod(primes[:168])
    # Hasil kali prima sisanya dibuat dua tingkat (potongan 32 prima,
    # lalu kelompok 8 hasil potongan) agar akumulator perkalian
    # berurutan tidak tumbuh terlalu besar sejak awal; bentuk ini
    # terukur lebih murah daripada potongan 128 satu tingkat.
    rest = primes[168:]
    chunks = [prod(rest[i:i + 32]) for i in range(0, len(rest), 32)]
    MEDIUM = prod(prod(chunks[i:i + 8]) for i in range(0, len(chunks), 8))


def is_prime(n):
    # n ganjil dan lebih besar dari 61. Set basis dipilih menurut ukuran n;
    # setiap set deterministik pada rentangnya (Jaeschke, Sinclair).
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 1122004669633:
        bases = (2, 13, 23, 1662803)
    elif n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 3474749660383:
        bases = (2, 3, 5, 7, 11, 13)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    nm1 = n - 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == nm1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == nm1:
                break
        else:
            return False
    return True


def rho(n):
    # Pollard rho bentuk Brent: titik x diam selama satu ronde, y maju
    # sejauh r langkah tanpa gcd, lalu r langkah lagi sambil mengumpulkan
    # hasil kali selisih; gcd diambil tiap 32 langkah. Ronde awal 32 dan
    # batch 32 mengurangi langkah berlebih pada faktor kecil-menengah
    # dibanding 64/64 (dihitung dari langkah deterministik contoh kit).
    c = 1
    while True:
        y = 2
        q = 1
        r = 32
        g = 1
        x = y
        ys = y
        while g == 1 and r <= 1048576:
            x = y
            for _ in range(r >> 3):
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
            k = 0
            while k < r:
                ys = y
                # q dimodulo tiap 4 langkah: akumulator tetap di bawah
                # n**4 sehingga perkalian q lebih murah daripada mod
                # tiap 8 langkah, tanpa menambah jumlah gcd.
                for _ in range(8):
                    y = (y * y + c) % n; q *= x - y
                    y = (y * y + c) % n; q *= x - y
                    y = (y * y + c) % n; q *= x - y
                    y = (y * y + c) % n; q *= x - y
                    q %= n
                g = gcd(q, n)
                if g != 1:
                    break
                k += 32
            r += r
        if g == 1:
            c += 1
            continue
        if g < n:
            return g
        # gcd menangkap kedua faktor sekaligus: ulangi batch terakhir
        # selangkah demi selangkah untuk memisahkannya.
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
        if g < n:
            return g
        c += 1


def small_factors(g, start):
    # Faktor prima berbeda dari g; semua faktornya ada di PRIMES[start:]
    # dan g jauh lebih kecil dari bilangan asal, jadi trial division di
    # sini berhenti jauh lebih awal daripada pada bilangan asal.
    out = []
    for p in PRIMES[start:]:
        if p * p > g:
            break
        if g % p == 0:
            out.append(p)
            while g % p == 0:
                g //= p
            if g == 1:
                break
    if g > 1:
        out.append(g)
    return out


def collect(n, out, medium_done):
    # n > 1 dan tidak mempunyai faktor prima di bawah 1000, jadi
    # n < 1009**2 pasti prima. Bila medium_done, n juga bebas faktor
    # prima sampai 10000 (sifat ini diwarisi subfaktor rho/kuadrat/kubus
    # dari induknya), jadi ambangnya naik ke 10007**2 dan Miller-Rabin
    # bisa dilewati untuk subfaktor kecil yang pasti prima.
    if n < (100140049 if medium_done else 1018081):
        out.append(n)
        return
    if is_prime(n):
        out.append(n)
        return
    if not medium_done:
        g = gcd(n, MEDIUM)
        if g > 1:
            for p in small_factors(g, 168):
                while n % p == 0:
                    out.append(p)
                    n //= p
            if n == 1:
                return
            if n < 100140049:
                out.append(n)
                return
            if is_prime(n):
                out.append(n)
                return
    # n komposit dan bebas faktor prima di bawah 10000.
    root = isqrt(n)
    if root * root == n:
        collect(root, out, True)
        collect(root, out, True)
        return
    # Cek kubus sempurna lewat akar pangkat tiga float, lalu koreksi.
    cand = int(round(n ** (1.0 / 3.0)))
    for r in (cand - 1, cand, cand + 1):
        if r > 1 and r * r * r == n:
            collect(r, out, True)
            collect(r, out, True)
            collect(r, out, True)
            return
    d = rho(n)
    collect(d, out, True)
    collect(n // d, out, True)


def factor_line(value):
    out = []
    n = value
    g = gcd(n, PRIMORIAL)
    if g > 1:
        for p in small_factors(g, 0):
            if p == 2:
                e = (n & -n).bit_length() - 1
                out.extend([2] * e)
                n >>= e
            else:
                while n % p == 0:
                    out.append(p)
                    n //= p
    if n > 1:
        collect(n, out, False)
    out.sort()
    return " ".join(map(str, out))


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    count = nums[0]
    cache = {}
    lines = []
    for value in nums[1:1 + count]:
        line = cache.get(value)
        if line is None:
            line = factor_line(value)
            cache[value] = line
        lines.append(line)
    return "\n".join(lines) + "\n"


def main():
    in_dir = os.getenv("MAKEFUN_INPUT_DIR", "/input")
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    name = None
    for entry in names:
        if entry.endswith(".in"):
            name = entry
            break
    build_tables()
    if name is None:
        # Jalur cadangan untuk pemeriksaan contoh lewat stdin; hanya
        # dipakai bila tidak ada berkas masukan.
        data = os.read(0, 65536)
        os.write(1, solve(data).encode())
        return
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    out_dir = os.getenv("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, name.rsplit(".", 1)[0] + ".out")
    result = solve(data).encode()
    try:
        with open(out_path, "wb") as handle:
            handle.write(result)
    except FileNotFoundError:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb") as handle:
            handle.write(result)


main()
