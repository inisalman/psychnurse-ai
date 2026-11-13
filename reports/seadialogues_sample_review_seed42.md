# Catatan review AI: sampel SEADialogues seed 42

Status: draft untuk diskusi dengan pemilik proyek; belum disetujui untuk training. Sampel: tiga skenario terpilih acak, empat generator per skenario. Catatan ini bukan estimasi prevalensi seluruh dataset.

| Baris | Generator | Bahasa dan format | Catatan untuk reviewer |
| --- | --- | --- | --- |
| 4025 | GPT-4o mini | Nama lengkap, titik dua; formal dan repetitif dalam sapaan. | Pergantian tampak jelas; klaim perbedaan praktik desa/kota bersifat umum dan tidak diverifikasi. |
| 4025 | Gemini | Nama lengkap; register bercampur Bu/Mbak. | Ada penanda literal `[transition]`; pembukaan sore dan penutupan malam mungkin perlu konteks waktu. |
| 4025 | Aya | Nama tebal dengan alias yang berubah dari nama lengkap menjadi nama depan. | Penanda `[transition]` terpisah; kalimat tentang desa dan acara kota terasa janggal. |
| 4025 | Llama 3.1 | Nama lengkap; gaya cukup lisan tetapi repetitif. | Ada `[transition]`; detail nenek ditambahkan oleh generator dan bukan bukti dunia nyata. |
| 4114 | GPT-4o mini | Nama lengkap; cenderung formal dan seperti diskusi yang disusun. | `[transition]` muncul di tengah giliran. Klaim mengenai pedesaan Singapura berasal dari topik sintetis; belum diverifikasi. |
| 4114 | Gemini | Nama lengkap; formal. | Ada `[transition]`; klaim tentang sekolah memerlukan verifikasi terpisah jika hendak diperlakukan sebagai fakta. |
| 4114 | Aya | Nama tebal, lalu hanya nama depan; format berganti. | `[Transisi]` berbeda kapitalisasi dan diletakkan dalam giliran. Ada klaim geografis/pendidikan yang belum diverifikasi. |
| 4114 | Llama 3.1 | Nama lengkap. | Ada `[transition]`; sapaan `Bapak` dan `Bu Nurul` pada beberapa giliran tidak konsisten dengan lawan bicara. |
| 4654 | GPT-4o mini | Nama lengkap; mudah dipisahkan secara visual. | Ada `[transition]` di akhir giliran, kemudian speaker yang sama berbicara lagi. Jangan asumsi speaker selalu bergantian. |
| 4654 | Gemini | Nama lengkap; campuran istilah Indonesia dan Inggris. | `[transition]` berdiri sendiri dan speaker yang sama berlanjut. Ada peralihan sapaan dan pengalaman yang perlu dibaca sebagai cerita sintetis. |
| 4654 | Aya | Nama tebal dengan alias. | `[transition]` dalam isi; gaya cukup panjang dan formal untuk konteks percakapan sehari-hari. |
| 4654 | Llama 3.1 | Nama lengkap; sapaan Bapak cukup sering diulang. | `[transition]` dalam giliran; giliran akhir berhenti setelah Nanda, tidak otomatis berarti korup atau terpotong. |

## Implikasi engineering

Parser perlu mendeteksi variasi label dan alias, penanda transisi yang bisa berdiri sendiri atau di tengah teks, serta giliran berurutan dari speaker sama. Penanda itu bukan ucapan pasien. Bila parsing ragu, simpan sumber mentah dan tandai review; jangan diam-diam mengubahnya.

Penilaian naturalitas masih subjektif dan tergantung konteks. Metadata persona/topik dan dialog bersifat sintetis, bukan fakta klinis. Review penggunaan hak dan kewajiban CC BY-SA tetap diperlukan. Tidak ada contoh yang dipindahkan ke training.

## Prioritas pembelajaran berikutnya

Hitung kemunculan penanda literal dan variasi format pada seluruh subset Indonesia per generator. Ini pemeriksaan permukaan; regex tidak membuktikan parser lengkap atau naturalitas. Setelah itu kumpulkan sampel kasus gagal parsing untuk ditinjau bersama sebelum menentukan format data.
