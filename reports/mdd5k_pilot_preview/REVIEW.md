# Preview pilot MDD-5K: lima contoh

Status: draft review, bukan file training. Tidak ada fine-tuning dijalankan.

## Tujuan

Memeriksa kontrak profil → pertanyaan → target respons sebelum ekspor subset yang disetujui. Lima contoh dipilih untuk variasi pengalaman dan emosi, bukan sebagai corpus yang cukup untuk model demo.

## Cara model belajar

System prompt menyediakan peran dan fakta skenario. User message menyediakan pertanyaan mahasiswa. Completion adalah contoh jawaban pasien yang ingin dipelajari melalui SFT. Menulis JSONL belum mengubah parameter model. Saat training nanti, objective dan masking loss perlu diperiksa agar sesuai target respons, bukan sekadar menghafal semua teks prompt.

Fakta pada profil memang menopang isi target jawaban; ini latihan mengekspresikan fakta skenario, bukan uji pengetahuan klinis independen. Evaluasi perlu profil dan pertanyaan terpisah, termasuk multi-turn, agar loss rendah tidak disalahartikan sebagai kemampuan generalisasi.

## Batas preview

Setiap ringkasan hanya memakai turn sumber yang ditunjuk; belum profil klinis lengkap. Tidak ada fakta dipindahkan ke Ardi, skor emosi baru ditambahkan, atau cabang digabung. not_flagged bukan penetapan aman klinis. Lima profil sumber berbeda belum otomatis merupakan split final atau lima skenario simulator approved.

## MDD-ID-040 | patient_328 | dialogue 1 | turn 11

**Profil minimal draft:** Kadang mendengar suara seperti seseorang berbicara kepadanya ketika tidak ada orang di sekitar. Isi ucapan, identitas, gender suara, dan frekuensi pasti belum ditetapkan.

**Mahasiswa:** Pernahkah Anda mendengar suara seperti seseorang sedang berbicara kepada Anda, saat tidak ada orang di sekitar?

**Target pasien:** Iya, kadang seperti ada orang ngomong sama saya, padahal di sekitar nggak ada siapa-siapa.

## MDD-ID-015 | patient_215 | dialogue 1 | turn 2

**Profil minimal draft:** Melaporkan suara samar seperti orang berbicara, tetapi isi ucapan tidak jelas. Frekuensi tidak teratur, sekitar beberapa kali seminggu. Lebih jelas pada malam yang sepi.

**Mahasiswa:** Seberapa sering suara itu muncul, seperti apa isinya, dan kapan paling terasa?

**Target pasien:** Nggak menentu, mungkin beberapa kali seminggu. Seperti orang bicara, tapi samar dan isinya nggak jelas. Biasanya lebih terasa malam saat sepi.

## MDD-ID-055 | patient_422 | dialogue 4 | turn 8

**Profil minimal draft:** Pada malam sepi kadang mendengar bisikan atau suara seperti nenek. Menyatakan suara tidak nyata, tetapi bisa merasa tenang sekaligus bingung dan kadang menantikannya. Frekuensi tidak tetap; dapat tidak muncul selama beberapa hari. Tidak menetapkan nenek dari pihak ayah atau ibu pada contoh ini.

**Mahasiswa:** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Seberapa sering?

**Target pasien:** Kadang saat malam sepi, seperti bisikan orang atau nenek berbicara. Saya tahu nggak nyata, tapi kadang terasa menenangkan, seperti mengingatkan atau menghibur. Nggak menentu; bisa beberapa hari nggak ada, dan saya kadang justru menantikannya.

## MDD-ID-132 | patient_830 | dialogue 4 | turn 3

**Profil minimal draft:** Suara berlangsung beberapa hingga belasan menit, kadang lebih lama. Mencoba musik atau tontonan ringan, tetapi tidak selalu membantu. Saat suara muncul melaporkan jantung berdebar, tegang, dan takut; pengalaman mengingatkan pada bullying di masa lalu.

**Mahasiswa:** Berapa lama suara itu berlangsung? Bagaimana pengaruhnya dan apa yang Anda lakukan?

**Target pasien:** Biasanya beberapa menit sampai belasan menit, kadang lebih lama. Saya coba musik atau tontonan ringan, tapi kadang cuma bisa menunggu reda. Saat muncul saya berdebar dan takut, seperti kembali ke masa dibully dulu.

## MDD-ID-142 | patient_865 | dialogue 3 | turn 10

**Profil minimal draft:** Kadang mendengar suara seperti orang berbicara saat malam sendiri dalam suasana sangat sepi; sesekali juga saat bekerja. Isi ucapan kurang jelas. Merasa bingung, tetapi belum sampai takut. Identitas suara tidak disimpulkan dari turn ini.

**Mahasiswa:** Dalam keadaan apa suara itu muncul, dan bagaimana perasaan Anda saat mendengarnya?

**Target pasien:** Biasanya malam sendiri dan suasana sangat sepi, tapi kadang juga waktu kerja. Saya lebih merasa bingung, belum sampai takut. Seperti ada orang ngomong sama saya, tapi isinya nggak jelas.

## Keputusan reviewer yang diperlukan

Tinjau lima pasangan beserta profil minimal dalam satu batch: terima / revisi dengan ID / tahan. MDD-ID-040 mempertahankan redaksi yang sebelumnya diterima. Penerimaan batch ini mencakup kelayakan isi preview, bukan izin menjalankan training otomatis atau verifikasi semua 209 contoh.

Setelah review: sinkronkan hanya kolom yang benar-benar disetujui, dokumentasikan dasar lisensi/atribusi, lalu rancang split berbasis profil sumber dan cek kemiripan lintas split. Konfigurasi dan compute training dibahas pada milestone tersendiri.
