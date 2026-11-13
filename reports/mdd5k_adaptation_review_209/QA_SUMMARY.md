# QA draft adaptasi MDD-5K

Status: pemeriksaan teknis draft; tidak memberikan approval klinis atau SFT.

## Hasil

209 ID unik dan pasangan adaptasi terisi. Ditemukan 3 pasangan kandidat kemiripan teks dengan ambang 0,85 pada respons sumber atau adaptasi.

Kemiripan dihitung dari urutan karakter dengan difflib, bukan makna klinis. Kalimat penyangkalan pendek dapat mirip secara wajar; tidak ada baris dihapus otomatis. Parafrasa dengan makna sama tetapi kata berbeda bisa lolos dari pemeriksaan ini.

## Kelompok review

### A: review sensitif: 11 entri

MDD-ID-073, MDD-ID-076, MDD-ID-095, MDD-ID-096, MDD-ID-101, MDD-ID-154, MDD-ID-175, MDD-ID-178, MDD-ID-181, MDD-ID-182, MDD-ID-185

### B: makna atau waktu belum jelas: 13 entri

MDD-ID-013, MDD-ID-018, MDD-ID-019, MDD-ID-044, MDD-ID-050, MDD-ID-053, MDD-ID-066, MDD-ID-152, MDD-ID-162, MDD-ID-167, MDD-ID-196, MDD-ID-202, MDD-ID-205

### C: contoh pembeda atau konteks: 34 entri

MDD-ID-001, MDD-ID-002, MDD-ID-003, MDD-ID-005, MDD-ID-006, MDD-ID-009, MDD-ID-021, MDD-ID-023, MDD-ID-030, MDD-ID-033, MDD-ID-036, MDD-ID-045, MDD-ID-046, MDD-ID-057, MDD-ID-058, MDD-ID-059, MDD-ID-060, MDD-ID-061, MDD-ID-062, MDD-ID-077, MDD-ID-078, MDD-ID-109, MDD-ID-110, MDD-ID-116, MDD-ID-118, MDD-ID-124, MDD-ID-133, MDD-ID-134, MDD-ID-172, MDD-ID-173, MDD-ID-174, MDD-ID-190, MDD-ID-206, MDD-ID-208

### D: lanjut review konteks dan terjemahan: 151 entri

MDD-ID-004, MDD-ID-007, MDD-ID-008, MDD-ID-010, MDD-ID-011, MDD-ID-012, MDD-ID-014, MDD-ID-015, MDD-ID-016, MDD-ID-017, MDD-ID-020, MDD-ID-022, MDD-ID-024, MDD-ID-025, MDD-ID-026, MDD-ID-027, MDD-ID-028, MDD-ID-029, MDD-ID-031, MDD-ID-032, MDD-ID-034, MDD-ID-035, MDD-ID-037, MDD-ID-038, MDD-ID-039, MDD-ID-040, MDD-ID-041, MDD-ID-042, MDD-ID-043, MDD-ID-047, MDD-ID-048, MDD-ID-049, MDD-ID-051, MDD-ID-052, MDD-ID-054, MDD-ID-055, MDD-ID-056, MDD-ID-063, MDD-ID-064, MDD-ID-065, MDD-ID-067, MDD-ID-068, MDD-ID-069, MDD-ID-070, MDD-ID-071, MDD-ID-072, MDD-ID-074, MDD-ID-075, MDD-ID-079, MDD-ID-080, MDD-ID-081, MDD-ID-082, MDD-ID-083, MDD-ID-084, MDD-ID-085, MDD-ID-086, MDD-ID-087, MDD-ID-088, MDD-ID-089, MDD-ID-090, MDD-ID-091, MDD-ID-092, MDD-ID-093, MDD-ID-094, MDD-ID-097, MDD-ID-098, MDD-ID-099, MDD-ID-100, MDD-ID-102, MDD-ID-103, MDD-ID-104, MDD-ID-105, MDD-ID-106, MDD-ID-107, MDD-ID-108, MDD-ID-111, MDD-ID-112, MDD-ID-113, MDD-ID-114, MDD-ID-115, MDD-ID-117, MDD-ID-119, MDD-ID-120, MDD-ID-121, MDD-ID-122, MDD-ID-123, MDD-ID-125, MDD-ID-126, MDD-ID-127, MDD-ID-128, MDD-ID-129, MDD-ID-130, MDD-ID-131, MDD-ID-132, MDD-ID-135, MDD-ID-136, MDD-ID-137, MDD-ID-138, MDD-ID-139, MDD-ID-140, MDD-ID-141, MDD-ID-142, MDD-ID-143, MDD-ID-144, MDD-ID-145, MDD-ID-146, MDD-ID-147, MDD-ID-148, MDD-ID-149, MDD-ID-150, MDD-ID-151, MDD-ID-153, MDD-ID-155, MDD-ID-156, MDD-ID-157, MDD-ID-158, MDD-ID-159, MDD-ID-160, MDD-ID-161, MDD-ID-163, MDD-ID-164, MDD-ID-165, MDD-ID-166, MDD-ID-168, MDD-ID-169, MDD-ID-170, MDD-ID-171, MDD-ID-176, MDD-ID-177, MDD-ID-179, MDD-ID-180, MDD-ID-183, MDD-ID-184, MDD-ID-186, MDD-ID-187, MDD-ID-188, MDD-ID-189, MDD-ID-191, MDD-ID-192, MDD-ID-193, MDD-ID-194, MDD-ID-195, MDD-ID-197, MDD-ID-198, MDD-ID-199, MDD-ID-200, MDD-ID-201, MDD-ID-203, MDD-ID-204, MDD-ID-207, MDD-ID-209

Kelompok ini saling eksklusif berdasarkan urutan prioritas, bukan label kelayakan. Kelompok D belum otomatis siap training. Label kurasi, izin penggunaan, dan kolom approval tetap tidak berubah.

## Kandidat kemiripan

| Kiri | Kanan | Sumber | Adaptasi | Profil sama | Cabang sama |

| --- | --- | --- | --- | --- | --- |

| MDD-ID-077 | MDD-ID-078 | 0.944 | 0.514 | True | True |

| MDD-ID-012 | MDD-ID-040 | 0.828 | 0.883 | False | False |

| MDD-ID-005 | MDD-ID-057 | 0.400 | 0.864 | False | False |

## Keputusan sebelum split

Gunakan source_patient_id sebagai kelompok split agar cabang serta turunannya tidak tersebar ke training dan evaluasi. Jangan split acak per baris. Pasangan mirip lintas profil perlu review tambahan meskipun split per profil sudah diterapkan.

Dua profil fiktif evaluasi simulator harus tetap terpisah dari training. Pemisahan tersebut berbeda dari split berdasarkan profil sumber MDD-5K; keduanya diperlukan. Belum ada split final dibuat.

## Langkah berikutnya

Review redaksi dan konteks secara batch, dokumentasikan izin sumber, lalu susun profil yang disetujui sebelum ekspor SFT. Fondasi literatur dapat dikerjakan sebagai milestone berikutnya untuk mendukung perilaku dan SP; paket adaptasi ini sendiri belum menyediakan evidence SP1–SP4.
