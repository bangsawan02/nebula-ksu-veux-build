# Nebula KernelSU-Next Build (veux)

Build kernel Nebula (sm6375 / veux, Linux 5.4) dengan **KernelSU-Next built-in**
via GitHub Actions — gratis di repo publik (runner 4 core / 16 GB), pakai ccache
agar build berikutnya lebih cepat.

## Cara build

1. Buka tab **Actions** → workflow **Build Nebula KernelSU-Next (veux)**.
2. Klik **Run workflow** (branch `main`) → tunggu sampai selesai (±40–60 menit pertama kali).
3. Unduh artifact **`nebula-ksu-next-image`** — isinya file `Image` kernel.
4. Pack `Image` itu ke `boot.img` (ganti kernel di boot.img Nebula/ROM, repack),
   atau masukkan ke zip AnyKernel3, lalu flash lewat recovery/fastboot.
5. Install manager **KernelSU-Next** yang sesuai versinya untuk mengatur root.

## Isi workflow

- Clone `dev-sm6375/kernel_xiaomi_sm6375` branch `ksu`
- Integrasi KernelSU-Next mode `legacy` via `setup.sh`
- `make vendor/veux-qgki_defconfig` (`CONFIG_KSU=y`, manual hooks)
- `make Image` dengan clang + ccache, upload `Image` sebagai artifact

Catatan: runner Actions ephemeral (mulai dari nol tiap run); ccache
(`actions/cache`) yang membuat build berikutnya lebih cepat. Batas cache repo 10 GB.
