# Prototipe perilaku kontekstual v1

Status: aturan draft untuk review pemilik; belum validasi klinis dan belum terhubung ke UI, classifier, atau Qwen.

Profil pengembangan yang sudah ada adalah `data/scenarios/ardi_v1_1.json`. Ardi berusia 32 tahun, melaporkan suara memanggil namanya terutama malam saat sendiri; identitas dan gender suara belum diketahui. Profil ini original synthetic dengan clinical review pending. Jangan menggabungkan fakta Ardi dengan profil MDD patient_830 dari eksperimen sebelumnya. Fakta keselamatan tetap mengikuti profil; tidak disimpulkan dari trust atau openness.

Engine baru menerima event eksplisit, bukan menebak niat dari teks. Penetapan event saat ini tanggung jawab developer/reviewer. Penghakiman pertama menurunkan trust dan openness 10 poin, pengulangan 15 poin. Permintaan maaf yang sesuai atau dukungan menaikkan trust 3 dan openness 2; maaf disertai penghakiman diperlakukan sebagai penghakiman. Tiga kejadian penghakiman dengan openness paling tinggi 10 menutup sesi. Permintaan pasien mengakhiri sesi juga menutup sesi tanpa otomatis menurunkan trust. Semua angka adalah parameter prototipe, bukan skala psikologis atau ketentuan klinis.

Engine hanya menghasilkan kandidat keadaan dan intent. Integrasi berikutnya perlu memvalidasi respons sebelum commit state/turn secara atomik, sesuai SDD. Model tidak boleh mengubah fakta atau state. Riwayat hubungan mahasiswa yang sama dipertahankan pada pertemuan baru. Mahasiswa lain mendapat hubungan awal yang terpisah dalam prototipe ini; efek keadaan umum pasien lintas pertemuan belum dimodelkan. Penyimpanan hubungan banyak mahasiswa secara persisten belum diimplementasikan.

Yang harus direview berikutnya: ambang penutupan, besarnya perubahan, varian ucapan guarded/cautious/end_session, dan keadaan umum pasien ketika berganti mahasiswa. Setelah itu hubungkan ke simulator serta evaluasi lintas profil. Prototipe ini tidak membuktikan model sudah membaik dan tidak menyelesaikan implementasi SP1–SP4 atau voice.
