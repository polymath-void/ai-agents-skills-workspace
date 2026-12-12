---
name: kernelsu-android-ops
description: >-
  Runbook for diagnosing KernelSU / KernelSU-Next root issues, kernel panics,
  and module conflicts on Android GKI devices (e.g. `android16-6.1` and `android17-6.18` GKI branches).
  Use when su fails, KernelSU Manager freezes/reboots, or installing/configuring
  Zygisk, Play Integrity, HMA-OSS, TreatWheel, TEESimulator, or boot-patch LKMs.
---

# KernelSU & Root Module Operations Runbook

## 1. Safe Root Invocation & Diagnostics
- **Avoid FD-wrapper crashes on Android 17 / Kernel 6.18:** Prefer `su -W -c '...'` to bypass KernelSU's terminal FD wrapper (`ksu_wrapper_release()`).
- **Diagnosing `su` `stat` OK + `execve` `ENOENT`:** When `lstat`/`access` on `/system/bin/su` succeed while `open`/`execve` return `ENOENT`, `sucompat` is intercepting `stat` but the underlying `ksud` target/allowlist or post-crash boot state is broken.
- **Panic & boot logs:** Always inspect:
  - `/sys/fs/pstore/console-ramoops-0` (look for `Oops - BTI`, `do_el1_bti`, `Comm: libksud.so`)
  - `/data/adb/ksu/log/dmesg.log` (LKM/SUSFS load logs)
  - `ksud feature list`, `ksud module list`, and `/data/adb/modules/*/{disable,remove}`

## 2. GKI `android17-6.18` BTI & LKM Verification
- Before recommending or flashing an LKM `.ko`, verify `readelf -n <file.ko>` for `aarch64 feature: BTI, PAC` and `strings <file.ko> | grep vermagic=`.
- On `KernelSU-Next v3.4.2` + `android17-6.18` kernels using `paciasp` (`0xd503233f`) syscall prologues, `ksud susfs` (`susfs_guard_lkm`) skips `kstat`/`opath` hooks and can trigger `Oops - BTI`—disable with `ksud susfs autoload disable` unless running a verified post-2026-11-30 build or SUSFS-compiled kernel.
- Never flash `init_boot` blindly: compare `sha256sum` of `/dev/block/by-name/init_boot_<slot>` against existing patched images first, and test-patch with `ksud boot-patch -b <stock_init_boot.img> -o <tmpdir>`.

## 3. Module Stack Compatibility & Alignment Rules
- **Single Zygisk provider only:** Never enable `rezygisk` and `zygisksu` (`Zygisk Next`) together (`HMA-OSS` aborts; `TreatWheel` requires `ReZygisk >= 508` and rejects `nohello`/`zygisk_assistant`). Verify active provider in `/data/adb/rezygisk/state.json`.
- **Play Integrity Fork + TEESimulator alignment:**
  - With `TEESimulator`: keep `spoofProvider=0` in `/data/adb/modules/playintegrityfix/custom.pif.prop` and match `/data/adb/teesim/config.json` `patchLevel` (`system`/`vendor`/`boot`) to `ro.build.version.security_patch`. Note `TEESimulator` requires `/data/adb/teesim/keybox.xml` for hardware attestation; Android's WebUI picker only browses `/sdcard/`, not `/data/adb/`.
  - Without `keybox.xml`: uninstall `teesim`, `rm -rf /data/adb/teesim` (it lacks `uninstall.sh`), set `spoofProvider=1`, and run `killpi.sh`.
- **Thermal / CPU governor exclusivity:** Never pair `pacman-powerguard` with another `scaling_max_freq` writer (`nt_thermal_boost_pacman`); check `pg_ctl status` and `module.prop` metadata integrity (`flock` + `id=` guard).
