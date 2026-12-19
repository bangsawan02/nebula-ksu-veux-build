# Nebula FolkPatch no-CFI Build (veux)

Build kernel Nebula (sm6375 / veux, Linux 5.4) **tanpa CFI_CLANG dan tanpa
Shadow Call Stack**, lalu patch dengan **KernelPatch (FolkPatch)** — via
GitHub Actions, gratis di repo publik (runner 4 core / 16 GB), pakai ccache.

Kenapa no-CFI: KernelPatch yang disuntikkan ke kernel ber-CFI/ber-SCS dari
luar rawan bentrok saat hook jalan di awal boot. Kernel yang di-build khusus
tanpa CFI/SCS membuat hook KernelPatch aman.

## Cara build

1. Buka tab **Actions** → workflow **Build Nebula FolkPatch no-CFI (veux)**.
2. Klik **Run workflow** (branch `main`) → tunggu selesai (±40–60 menit pertama).
3. Unduh artifact **`nebula-folkpatch-nocfi-image`** — isinya:
   - `Image_patched` — kernel Nebula no-CFI yang sudah dipatch FolkPatch/KP 0.13.9
   - `Image` — kernel no-CFI murni (belum dipatch), untuk cadangan
4. Pack `Image_patched` ke `boot.img` (ganti kernel di boot.img, repack
   pakai kptools) atau masukkan ke zip AnyKernel3, lalu flash.
5. Buka manager **FolkPatch** (yang bundle KP 0.13.9) untuk mengatur root.

## Langkah workflow

- Clone `dev-sm6375/kernel_xiaomi_sm6375` branch `main`
- `make vendor/veux-qgki_defconfig`, lalu matikan `CONFIG_CFI_CLANG` dan
  `CONFIG_SHADOW_CALL_STACK` (`scripts/config` + `olddefconfig`)
- `make Image` dengan clang + ccache
- Patch `Image` pakai `kptools-linux` + `kpimg-android` KernelPatch 0.13.9
  (`patch_with_fallback.py` — termasuk fallback deteksi kallsyms bila perlu)
- Upload `Image_patched` sebagai artifact

Catatan: runner Actions ephemeral (mulai dari nol tiap run); ccache
(`actions/cache`) yang membuat build berikutnya lebih cepat.
