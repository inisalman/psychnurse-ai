# Paket review adaptasi MDD-5K: 209 respons

Tanggal: 13 November 2026. Status: DRAFT, belum approved untuk SFT.

## Cara membaca

Ini paket redaksi pertanyaan mahasiswa dan respons pasien dalam Bahasa Indonesia. Jawaban panjang diringkas; hasilnya adaptasi editorial, bukan terjemahan lengkap. Sebagian detail sumber sengaja tidak dibawa untuk membuat dialog lebih ringkas. Bandingkan dengan Mandarin sebelum menyetujui. Tidak ada identitas, skor emosi, fakta obat baru, atau hubungan sebab-akibat klinis yang sengaja ditambahkan.

Seluruh 209 pasangan terpilih dibaca untuk penyusunan draft. Kecocokan lineage diperiksa otomatis terhadap file mentah. Seluruh cabang sumber disertakan pada source_contexts.json untuk review kontekstual lanjutan; ini bukan klaim review klinis independen atas seluruh isi cabang. source_curation dan teks asli lengkap tersedia pada drafts.jsonl. Tidak ada data diunggah ke layanan penerjemahan eksternal oleh script pengemasan ini.

MDD-5K memuat percakapan sintetis menurut README lokal. Izin training tidak dinyatakan selesai melalui paket ini. Kolom izin false berarti belum dinyatakan clear pada paket ini, bukan kesimpulan hukum bahwa penggunaan dilarang.

## Ringkasan

- 209 respons; 19 profil sumber; 95 cabang dialog.

- Label kurasi: denied: 17; ordinary_sound: 9; present: 167; unrelated: 9; ambiguous: 7.

- 11 respons dengan flag review keselamatan dari kurasi sumber; tidak dihapus atau dinormalisasi menjadi aman.

- Keputusan redaksi terdahulu untuk patient_328/dialogue 1/turn 11 dipertahankan sebagai catatan, tanpa approval SFT.

- Seluruh sumber dan dua queue utama tetap utuh; approval otomatis: 0.

## Temuan lintas data

1. Satu source_patient_id dapat memiliki cabang yang menyangkal suara dan cabang yang melaporkannya. Unit konteks adalah profil + cabang, bukan profil saja. Split dataset juga harus menjaga seluruh turunan profil sumber bersama untuk membatasi kebocoran.

2. Label present tidak selalu berarti turn ini sedang menjelaskan suara baru. Ada jawaban tentang konsentrasi, ingatan, tidur, dan risiko yang merujuk pengalaman sebelumnya. Jangan memaksanya menjadi jawaban untuk pertanyaan skrining suara.

3. Rasa diawasi, suara lingkungan, metafora pikiran, pengalaman tidur/mimpi dan pengalaman mendengar suara harus dipisahkan. Label lama dipertahankan; catatan baru bukan relabel otomatis.

4. Emosi bervariasi: beberapa suara menakutkan, sebagian membingungkan, ada yang menenangkan. Tidak ada skor trust/distress/openness yang diturunkan otomatis dari kalimat ini.

5. Pertanyaan sumber sering panjang, memuat penjelasan sebab yang spekulatif, menyebut diri dokter, atau menjanjikan bantuan. Adaptasi menghilangkan unsur tersebut dan memfokuskan eksplorasi. Beberapa pernyataan dukungan diubah menjadi pertanyaan tindak lanjut; perubahan khusus ditandai.

6. Respons berulang dan jawaban yang tidak menjawab pertanyaan masih ada. Jangan memperbaiki gap dengan mengarang informasi. Deduplikasi semantik dan audit seluruh cabang tetap diperlukan sebelum training.

7. Materi obat, ide menyakiti diri, alkohol, dan konteks obstetri memerlukan review tersendiri. Penyangkalan tindakan tidak meniadakan ide; penyangkalan ide tidak membuktikan tingkat risiko keseluruhan.

## Urutan review yang disarankan

Mulai dari respons berflag keselamatan: MDD-ID-073, MDD-ID-076, MDD-ID-095, MDD-ID-096, MDD-ID-101, MDD-ID-154, MDD-ID-175, MDD-ID-178, MDD-ID-181, MDD-ID-182, MDD-ID-185. Berikutnya label ambiguous, waktu selain current_or_unspecified, lalu catatan khusus. not_flagged berarti tidak diberi flag pada kurasi sebelumnya, bukan sudah dinilai aman secara menyeluruh.

Untuk setiap entri, beri keputusan: terima redaksi / revisi / tahan. Approval training tetap langkah terpisah setelah konteks, profil, terjemahan, izin, dan split selesai. Tidak perlu mereview semuanya sekaligus.

## Draft lengkap

### MDD-ID-001 | patient_19 | dialogue 1 | turn 20

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain?

**Pasien (adaptasi ringkas):** Nggak pernah. Kadang saya merasa diawasi, tapi itu pikiran saya, bukan suara yang benar-benar saya dengar.

**Pertanyaan Mandarin asli:** 在我们讨论这些身体上的反应时，我还想了解一下，你平时有没有听到一些别人听不到的声音呢？比如说，在你一个人的时候，可能会突然听到有人说话或者其他声音，而实际上周围并没有人或者那些声音并不存在。这种情况有时候会跟情绪和压力有关，我们需要全面了解你的感受，以便更好地帮助你。面对这种情况是很不容易的，我在这里支持你。

**Respons Mandarin asli:** 没有听到过别人听不到的声音。我一直很清楚周围的环境，从来没有在一个人的时候突然听到什么人说话或者其他奇怪的声音。虽然我有时会觉得有人在监视我，但这些都是我的想法，没有实际听到任何异常的声音。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-002 | patient_19 | dialogue 2 | turn 4

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bisa ceritakan kejadian di tempat kerja yang membuat Anda merasa diejek atau dijauhi? Apa pengaruhnya pada pekerjaan Anda?

**Pasien (adaptasi ringkas):** Pernah saya dengar beberapa rekan berbisik, lalu mereka melihat saya dan tertawa. Saya merasa mereka mengejek saya. Setelah pernah dikritik di depan orang lain, saya makin takut salah; malah pekerjaan saya jadi lebih sering keliru.

**Pertanyaan Mandarin asli:** 每次开会或团队活动你都会感到特别紧张，害怕说错话或者被误解。那在具体的会议或者协作项目中，有没有发生过什么事情，让你觉得同事们在嘲笑或者排斥你？这些感觉会不会影响到你的工作表现，比如工作效率、完成任务的质量等？

**Respons Mandarin asli:** 我记得有一次公司开会时，我无意中听到几个同事在低声说话，虽然没听清具体内容，但他们看了我一眼后就笑了，这让我觉得他们在嘲笑我。还有一次，我们团队需要提交一个重要报告，我负责的部分出了点小问题，结果项目负责人当众批评了我。这件事之后，我感觉同事们对我的态度更冷淡了，好像都在背后议论我不专业、不可靠。我现在每次和他们开会或者协作项目时，总是小心翼翼地尽量不出错，但越是这样，越容易犯错。这样反而影响了我的工作效率和任务完成质量。有时候明明只是简单的任务，也会因为过度紧张而做不好，导致工作表现越来越差。我真的很难融入这个团队，每天上班都觉得压力巨大。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Percakapan rekan kerja adalah suara lingkungan; dugaan diejek bukan bukti halusinasi.

### MDD-ID-003 | patient_19 | dialogue 2 | turn 12

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Kalau pernah, kapan biasanya terjadi?

**Pasien (adaptasi ringkas):** Nggak pernah. Saya kadang merasa diawasi atau dibicarakan, tapi itu perasaan saya, bukan suara aneh yang saya dengar.

**Pertanyaan Mandarin asli:** 你提到最近这种症状加重，我想了解一下，你平时有没有听到一些别人听不到的声音？比如有人在你耳边说话或者其他奇怪的声音，这种情况频繁吗？是在特定情境下发生，还是随时都可能出现？

**Respons Mandarin asli:** 没有，我从来没有听到过别人听不到的声音。虽然有时候会觉得有人在监视我或者议论我，但那都是我自己感觉的，并不是听到什么奇怪的声音。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-004 | patient_19 | dialogue 3 | turn 23

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti orang berbicara, padahal tidak ada orang yang sedang berbicara di sekitar?

**Pasien (adaptasi ringkas):** Iya, kadang seperti ada orang berbisik membicarakan saya. Pernah waktu masak saya dengar orang di belakang, tapi saat menoleh nggak ada siapa-siapa. Saya takut dan susah fokus; menyalakan TV atau musik juga nggak banyak membantu.

**Pertanyaan Mandarin asli:** 那么在这些情绪波动和身体不适的情况下，你有没有听到一些不存在的声音呢？比如有人在耳边说话或者低声议论，但周围其实没有人在说话。这种感觉有时候也会让人更加紧张和不安。了解这部分可以帮助我们更全面地评估你的情况。

**Respons Mandarin asli:** 嗯，平时确实会有一些幻听的情况，有时候能听到一些不存在的声音，比如有人在耳边低声议论，虽然明知道周围没有人在说话，但还是会感到非常真实。有一次，我在家里做饭，突然听到有人在我身后说话，可是转头看了看，根本没有人，那一瞬间真的让我很害怕。还有几次，我一个人在房间里休息，也会感觉有人在耳边讲悄悄话，好像是在讨论我什么事一样，这种感觉特别让人紧张和不安。我也试过开着电视或者放音乐来掩盖这些声音，但效果不太好。这种幻听有时候还会出现在公司，尤其是在工作压力大的时候，我总觉得同事们在背后议论我，即使他们其实没有说什么。我知道这些声音是不真实的，但就是控制不住地去想。这些幻听让我更加怀疑周围的人，总觉得自己被针对或者监控，很难专心工作。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-005 | patient_19 | dialogue 4 | turn 19

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Apakah itu memengaruhi perasaan atau tindakan Anda?

**Pasien (adaptasi ringkas):** Nggak pernah. Saya nggak mengalami suara seperti itu.

**Pertanyaan Mandarin asli:** 你在平时有没有听到一些别人听不到的声音？比如有人跟你说话，或者听到一些奇怪的声音？这些声音会不会影响你的情绪或者行为？

**Respons Mandarin asli:** 没有，我从来没有听到过那些别人听不到的声音，也没有人跟我说话或者奇怪的声音。这些事情从来没发生过。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-006 | patient_19 | dialogue 5 | turn 20

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara tanpa sumber yang jelas? Apa yang Anda rasakan saat itu?

**Pasien (adaptasi ringkas):** Nggak, saya nggak mendengar suara seperti itu. Saya sering merasa nggak aman, seperti dibicarakan atau diawasi, tapi itu pikiran saya, bukan suara yang terdengar.

**Pertanyaan Mandarin asli:** 你平时会不会听到一些不存在的声音，比如有人在说话或者其他奇怪的声音？这些声音会让你感到更加紧张或不安吗？

**Respons Mandarin asli:** 嗯，我平时不会听到一些不存在的声音，从来没有听过有人在说话或者其他奇怪的声音。不过，我经常会有那种不安全感，总觉得别人可能在背后议论我或者针对我，但这些都是我自己脑子里的想法，没有实际的声音。上次带妈妈去看病的时候，那种心里压抑和喘不过气来的感觉特别明显，但也没有出现幻听。一直以来，我更多是感到自己被监视或者控制，而不是听到什么异常的声音。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-007 | patient_81 | dialogue 1 | turn 16

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Seberapa sering?

**Pasien (adaptasi ringkas):** Kadang seperti ada bisikan, tapi saya nggak jelas dengar isinya. Biasanya saat sepi, terutama menjelang tidur, dan itu bikin saya gelisah. Kadang saya juga merasa ponsel mengeluarkan sinyal yang orang lain nggak dengar.

**Pertanyaan Mandarin asli:** 在过去的这些时间里，有没有经历过幻听的情况？比如听到一些别人听不到的声音或者语言，这种情况出现得频繁吗？

**Respons Mandarin asli:** 有时候会听到一些奇怪的声音，感觉好像有人在低语，但又听不清楚说的是什么。大多数时候是在安静的时候出现，尤其是晚上准备睡觉的时候，让我觉得很不安。不过这些声音不是特别频繁，就是偶尔会冒出来。有时候我也会觉得手机好像在发出一些别人听不到的信号，总之感觉挺奇怪的。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-008 | patient_81 | dialogue 2 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Saat tegang, pernahkah Anda mendengar orang berbicara padahal tidak ada orang di sekitar? Seberapa sering?

**Pasien (adaptasi ringkas):** Kadang waktu sendiri di rumah, seperti ada orang bicara padahal nggak ada orang. Bukan tiap hari, lebih terasa saat cemas atau ingat hal buruk. Kadang seolah dari ponsel dan saya merasa diawasi; saya sadar mungkin itu keliru, tapi susah mengabaikannya.

**Pertanyaan Mandarin asli:** 在你感觉紧张或者情绪起伏大的时候，有没有听到过一些别人听不到的声音，或者感觉有人在说话，但是周围其实没有人？这种情况如果有的话，出现得频繁吗？

**Respons Mandarin asli:** 幻听这事儿，有时候确实有。比如一个人在家时，会突然觉得有人在说话，但我知道周围其实没人。这种情况不是每天都有，偶尔会出现，尤其是在特别焦虑或者想起一些不好的事情的时候。有时候我还会觉得那些声音像是从手机里传出来的，好像有人在监控我一样。虽然意识到这只是我的错觉，但就是很难控制不去听那些声音。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-009 | patient_81 | dialogue 3 | turn 6

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bisa ceritakan perasaan Anda ketika merasa ponsel diawasi atau pikiran Anda diketahui orang lain?

**Pasien (adaptasi ringkas):** Saya merasa ada orang menyadap ponsel dan memperhatikan saya. Saya jadi terus mengecek layar, takut membocorkan sesuatu. Kadang juga terasa seperti pikiran orang lain masuk ke kepala saya, sampai susah konsentrasi.

**Pertanyaan Mandarin asli:** 有没有出现过感觉自己的手机被监控或者想法被听到的情况？这些时候你会有什么样的具体感受，或是脑海中会闪现出什么样的画面呢？

**Respons Mandarin asli:** 有时候我会觉得我的手机被监控，好像有人在监听我的对话或者看到我在干什么。这种感觉特别强烈的时候，我会开始紧张不安，总是盯着手机屏幕，担心自己无意中透露了什么。脑海里总是浮现出有人在暗中观察我的画面，这让我很难放松。有时甚至觉得别人的想法能直接进入我的脑子，让我无法专注做自己的事情。这种情况让我很困扰，我想要找到一个办法能让我安心。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Perasaan diawasi dan pikiran orang lain masuk ke kepala tidak otomatis merupakan pengalaman auditori.

### MDD-ID-010 | patient_81 | dialogue 4 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti orang berbicara ketika tidak ada orang di sekitar? Apa pengaruhnya bagi Anda?

**Pasien (adaptasi ringkas):** Iya, kadang seperti orang bicara dari ponsel atau alat lain, padahal nggak ada orang. Biasanya tengah malam atau saat sendiri. Saya merasa diawasi dan takut, walaupun tahu mungkin itu nggak benar.

**Pertanyaan Mandarin asli:** 半夜脑子里总是转个不停，这种情况确实让人很疲惫。有时候这种状况可能会伴随一些幻听的经历，比如你会听到一些声音或者说话声，其实周围并没有这些声音。你有没有注意到类似的事情发生过呢？如果有的话，我们可以进一步聊聊这种经历，看看它对你的影响。

**Respons Mandarin asli:** 我确实有时候会听到一些奇怪的声音，好像有人在说话，但我知道周围其实没有人。我常觉得那些声音是从手机或者别的设备传出来的，像是有人在监控我似的。这让我很不安，因为这些声音总是在半夜或者我一个人的时候出现，让我觉得特别紧张和害怕。我知道这可能不是真的，但就是没法控制这种感觉。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-011 | patient_81 | dialogue 4 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan suara itu biasanya muncul? Adakah waktu atau keadaan tertentu?

**Pasien (adaptasi ringkas):** Biasanya malam atau waktu sendiri, lebih terasa kalau sepi. Seperti dari ponsel atau alat lain, jadi saya merasa diawasi. Kadang muncul mendadak saat saya mulai santai; saya belum tahu cara mengatasinya.

**Pertanyaan Mandarin asli:** 听起来这些声音确实给你带来了不少困扰。尤其是当你一个人的时候，感觉有人在监控，这种感受很容易让人觉得紧张和害怕。我想了解一下，你平时有没有发现这些声音出现的频率有没有什么规律，比如说是在特定的环境或时间段更容易发生？如果能找到一些规律，也许我们能更好地理解这背后的原因，帮助你缓解这种不安的感觉。

**Respons Mandarin asli:** 嗯，有时候我确实会听到一些奇怪的声音，特别是在晚上或者一个人的时候。那些声音就像是从手机或者其他设备传出来的，让我觉得有人在监控我。尽管我知道这可能不是真的，但没法摆脱这种感觉，尤其是在安静的环境中更容易发生。这让我很紧张，因为这些声音总是在我精神比较放松的时候突然出现，让人措手不及。我觉得它们可能跟我的压力和紧张有关，但还没找到解决的方法。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-012 | patient_81 | dialogue 5 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti seseorang sedang berbicara saat tidak ada orang di sekitar?

**Pasien (adaptasi ringkas):** Kadang saya dengar suara seperti ada orang ngomong sama saya, padahal di sekitar nggak ada siapa-siapa.

**Pertanyaan Mandarin asli:** 平时有没有听到一些别人听不到的声音？比如说有人在和你说话或者其他奇怪的声音？

**Respons Mandarin asli:** 有时候会听到一些声音，就像有人在和我说话，但我知道周围没有人。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-013 | patient_81 | dialogue 5 | turn 15

Label sumber: `ambiguous`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah sulit berkonsentrasi memengaruhi percakapan atau hubungan Anda dengan orang lain?

**Pasien (adaptasi ringkas):** Waktu ngobrol saya sering melamun, jadi nggak menangkap ucapan orang. Rasanya seperti ada suara lain di kepala yang mengganggu, tapi saya sulit menjelaskannya. Saya jadi tegang dan capek kalau harus terus berusaha fokus.

**Pertanyaan Mandarin asli:** 最近有没有觉得注意力下降影响到你的人际关系，或者让你在一些社交场合中感到不自在？

**Respons Mandarin asli:** 注意力下降确实让我在人际关系上也变得有些不自在。有时候我会在聊天时走神，听不清楚别人说了什么，这让我感觉自己像个局外人。即使是在熟悉的朋友之间，我也常常觉得难以融入，总是害怕自己会漏掉什么重要的信息。尤其是在一些社交场合，我总觉得自己的反应慢半拍，担心别人注意到我走神，所以变得更加紧张。我很想专注地倾听，但脑子里好像总有其他的声音在打扰，让我无法集中精神。这种情况让我对与人交流有点抵触，因为每次都要努力保持注意力，让我感觉特别累。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Suara di kepala dapat berupa metafora distraksi; jangan pastikan sebagai halusinasi.

### MDD-ID-014 | patient_215 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan dan keadaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Agak cemas, tapi nggak ada tekanan besar. Suara itu masih kadang muncul, walaupun lebih baik dari sebelumnya. Tidur masih kurang baik dan berat badan naik sedikit; saya ingin tahu apakah ada pilihan perawatan lain.

**Pertanyaan Mandarin asli:** 今天感觉怎么样？最近有没有觉得情绪上有什么变化或者压力？

**Respons Mandarin asli:** 最近情绪上有点焦虑，不过没有什么特别大的压力。我还是有时候会感觉到一些幻听，但比之前好一些。睡眠还是不太好，体重也增加了一点。总体来说，我觉得情况还算稳定，就是想看看有没有新的治疗方式能帮助我更好地管理这些症状。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-015 | patient_215 | dialogue 1 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seberapa sering suara itu muncul, seperti apa isinya, dan kapan paling terasa?

**Pasien (adaptasi ringkas):** Nggak menentu, mungkin beberapa kali seminggu. Seperti orang bicara, tapi samar dan isinya nggak jelas. Biasanya lebih terasa malam saat sepi.

**Pertanyaan Mandarin asli:** 幻听现在大概多久出现一次？能具体说说它们的内容吗？这种现象什么时候最明显？

**Respons Mandarin asli:** 嗯，幻听的频率有点不规律，大概一周会出现几次吧。内容就是一些模糊的声音，像是在说话但听不清具体内容。有时候晚上比较安静的时候会更明显一些。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-016 | patient_215 | dialogue 2 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Apa yang Anda rasakan?

**Pasien (adaptasi ringkas):** Kadang iya, tapi suara itu nggak terlalu mengganggu saya dan saya juga nggak merasa takut.

**Pertanyaan Mandarin asli:** 你平时有没有听到一些别人听不到的声音？这些声音会不会让你觉得困扰或者害怕？

**Respons Mandarin asli:** 嗯，有时候会听到一些别人听不到的声音，不过这些声音倒不怎么困扰我，也不觉得害怕。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-017 | patient_215 | dialogue 3 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa perubahan perasaan yang Anda alami belakangan ini?

**Pasien (adaptasi ringkas):** Saya cemas dan susah tidur, seperti banyak suara bicara di kepala. Saya tahu itu nggak nyata, tapi susah santai. Setelah minum obat agak membaik, walaupun urusan kerja yang dulu masih bikin tegang.

**Pertanyaan Mandarin asli:** 你好，我是这儿的医生。我们先来聊聊最近你的一些感受吧。你有没有觉得情绪上有一些变化，或者说心情上有些不一样的地方？

**Respons Mandarin asli:** 最近感觉有些焦虑，尤其是在晚上很难入睡，常常觉得脑子里有很多声音在说话。我知道这些声音不是真的，但它们让我无法放松。之前工作上的一些事情还总会让我感到紧张，就像心里有根弦一直绷着似的。我没有特别担心有人要害我，但总是忍不住去想别人是不是对我有什么看法。这种状态其实已经持续了一段时间，虽然服用药物后有所改善，但偶尔还是会回想起过去那些令人不安的时刻。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-018 | patient_215 | dialogue 3 | turn 2

Label sumber: `ambiguous`; waktu: `mixed_or_unclear`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pada waktu apa suara itu paling sering muncul?

**Pasien (adaptasi ringkas):** Paling sering malam waktu saya berbaring. Seperti teringat kejadian tegang dulu, terutama pertengkaran dengan rekan kerja. Siang saat sibuk nggak terlalu terasa; kalau malam sepi, semuanya muncul lagi.

**Pertanyaan Mandarin asli:** 这些声音在一天中的什么时候最常出现呢？比如晚上特别多，还是任何时候都有？

**Respons Mandarin asli:** 晚上是最频繁的，我躺在床上时，脑子里那些声音会变得特别清晰。就像是在回忆那些紧张的时刻，尤其是当我想到以前工作上和小林那次冲突的时候。白天可能因为工作分散注意力，所以没那么明显，但一到晚上安静下来，它们就像是开了闸似的，涌出来。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Waktu sumber perlu review: mixed_or_unclear. Suara bercampur uraian mengingat konflik; perlu membedakan ingatan dan pengalaman auditori.

### MDD-ID-019 | patient_215 | dialogue 4 | turn 11

Label sumber: `ambiguous`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain, termasuk saat tidak ada orang yang berbicara?

**Pasien (adaptasi ringkas):** Kadang ada suara, terutama saat sepi, tapi bukan seperti orang ngomong sama saya. Lebih seperti keramaian dari jauh. Awalnya takut, sekarang lebih terbiasa; saya belum tahu sumbernya.

**Pertanyaan Mandarin asli:** 最近有没有感觉到一些别人听不到的声音，比如在周围没有人说话时却好像有人在说话？有时候压力大或者情绪波动的时候，会有幻听的情况出现，这可能也是焦虑的一种表现。

**Respons Mandarin asli:** 嗯，有时候我确实会听到一些声音，特别是在安静的时候。这种声音不像是有人在跟我说话，更像是远处的嘈杂声。刚开始觉得挺吓人的，但慢慢习惯后就没那么恐惧了。我觉得可能是压力大的时候比较明显，但它们不会一直持续。我尽量不去想这些声音，希望它们能消失。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Suara keramaian jauh belum jelas sumbernya; label ambiguous dipertahankan.

### MDD-ID-020 | patient_215 | dialogue 5 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Apa pengaruhnya pada kehidupan Anda?

**Pasien (adaptasi ringkas):** Kadang seperti ada orang bicara, tapi saya nggak melihat orangnya. Lebih sering saat tertekan, seperti kritik atasan dulu terngiang di telinga. Sekarang pekerjaan saya nggak seberat dulu, tapi kadang masih muncul dan bikin cemas.

**Pertanyaan Mandarin asli:** 你有没有经历过听到别人听不见的声音，可能是幻听？这种情况有时候会在我们压力大或者情绪不稳定的时候发生，想了解一下这对你的生活有没有造成困扰。

**Respons Mandarin asli:** 我有时候会听到一些不存在的声音，像是有人在说话，但我看不到他们在哪儿。这种情况在我压力特别大的时候更容易发生，可能和之前工作时的经历有关。当时经常能听到领导的批评声在耳边回荡，这种幻听让人很焦虑。虽然现在不再从事高压工作，但偶尔还是会出现这种情况。不过，我努力调整自己，不让它影响生活。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-021 | patient_246 | dialogue 1 | turn 3

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Adakah kejadian belakangan ini yang membuat Anda merasa diperlakukan buruk atau tidak aman?

**Pasien (adaptasi ringkas):** Nggak ada kejadian khusus. Tapi saya terus merasa ada yang mengawasi atau diam-diam membicarakan saya. Saya tahu mungkin itu nggak benar, tapi tetap susah berhenti memikirkannya.

**Pertanyaan Mandarin asli:** 最近有没有什么特别的事情发生，让你觉得被针对或者不安？

**Respons Mandarin asli:** 最近好像没有特别的事情发生让我觉得被针对，但这种感觉一直在我脑子里挥之不去。有时候会突然觉得有人在监视我，或者偷偷讨论什么关于我的事情，虽然知道这可能不是真的，但就是忍不住去想。每次有这样的想法，我都会很紧张和不安，总是怀疑身边的人是不是有什么隐瞒着我。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer.

### MDD-ID-022 | patient_246 | dialogue 1 | turn 8

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara saat tidak ada orang di sekitar? Bisa ceritakan?

**Pasien (adaptasi ringkas):** Kadang seperti ada bisikan di telinga, tapi saat menoleh nggak ada orang. Biasanya waktu sendiri dan malam sepi. Kadang seperti nenek dari pihak ayah yang bicara, tapi saya nggak yakin dan nggak jelas dengar isinya.

**Pertanyaan Mandarin asli:** 有没有听到过一些声音？比如，没人在的时候听见有人说话，或者有其他奇怪的声音？

**Respons Mandarin asli:** 有时候会听到一些奇怪的声音，像是有人在耳边低声说话，可当我转头看时，周围什么人都没有。这种情况大多发生在我一个人的时候，特别是在夜深人静的时候。我不确定那些声音是什么，有时候感觉像是奶奶在跟我说话，但又听不清她到底说了什么。有时这些声音让我觉得心慌意乱，好像他们在讨论着什么和我有关的事情。虽然知道可能不是真的，但还是忍不住去想。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-023 | patient_246 | dialogue 1 | turn 17

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah belakangan ini Anda lebih sulit berkonsentrasi atau mudah melamun?

**Pasien (adaptasi ringkas):** Iya, terutama waktu belajar. Saat teman bicara pun pikiran saya sering melayang, seolah ucapan mereka nggak masuk. Rasanya seperti bermimpi dan suara sekitar jadi samar; dulu saya nggak begini.

**Pertanyaan Mandarin asli:** 最近有没有发现自己注意力下降了，或者容易走神？比如说看书、学习的时候总是不能集中注意力，或者聊着天的时候经常神游。

**Respons Mandarin asli:** 是的，我确实发现自己注意力下降了。尤其是在学习的时候，总是不能集中注意力，脑子很容易就飘走。有时候朋友跟我说话，我也会不自觉地神游，好像他们说的话没进到我脑子里一样。感觉有点像在做梦，周围的声音都变得模糊了。我以前不是这样的，能很快集中精神去做事，但现在就像心里有个开关，一下子被关掉了。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Distraksi dan suara sekitar menjadi samar bukan otomatis halusinasi.

### MDD-ID-024 | patient_246 | dialogue 2 | turn 24

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Bisa ceritakan pengalaman itu?

**Pasien (adaptasi ringkas):** Pernah. Kalau kamar sepi, seperti ada orang bicara padahal nggak ada orang. Kadang seperti mengomentari saya atau hidup saya. Nggak terus-menerus, biasanya saat emosi saya sedang naik turun.

**Pertanyaan Mandarin asli:** 在我们探讨你所经历的这些情绪和身体反应时，有没有过听到一些别人似乎没有听到的声音，或者是在安静的时候，好像有人在跟你说话？幻听有时候会出现在我们感到极度压力或者情绪波动很大的情况下，但不管怎样，这都是可以一起去理解和面对的。请你放心，你不是一个人，我们会尽力找出最合适的方法来帮助你。

**Respons Mandarin asli:** 幻听的话，我确实有过。有时候在房间里，特别安静的时候，我会听到像有人在说话，但周围并没有人。有时候这些声音就像是在评论我或者我的生活，让我感到很不安。不过这种情况不是一直都有，通常在我情绪波动比较大的时候才会出现。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-025 | patient_246 | dialogue 2 | turn 25

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Dalam keadaan seperti apa suara yang Anda ceritakan tadi lebih terasa?

**Pasien (adaptasi ringkas):** Biasanya saat di rumah sepi dan emosi saya sedang nggak stabil. Seperti ada orang mengomentari saya, padahal nggak ada orang. Setiap muncul saya merasa gelisah dan terganggu.

**Pertanyaan Mandarin asli:** 听到你提到那些偶尔出现的声音，我能感受到那种不安和困扰。在情绪波动特别大的时候，幻听的确是可能出现的一种现象。像这样的情况，有时候可能会让人觉得心里特别没有底。不过，不用担心，我们可以一起慢慢来看看这些声音是如何影响你的日常生活的。你有没有注意过，在什么样的情况下，这些声音会更明显？比如说，是在情绪低落的时候，还是在经历了一天特别累或者压力大的时候呢？了解这些细节，可以帮助我们找到一些方法来减轻你的不适感。

**Respons Mandarin asli:** 有时候在家里特别安静的时候，我会听到一些声音，好像有人在说话，但其实周围并没有人。感觉那些声音就像是在评论我或者我的生活，尤其是在我情绪波动大的时候。虽然这种情况不是一直都有，但每次出现的时候都会让我感到很不安和困扰。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-026 | patient_246 | dialogue 3 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Bagaimana Anda menghadapinya?

**Pasien (adaptasi ringkas):** Kadang ada bisikan putus-putus, terutama malam saat sendiri. Lebih terasa kalau tertekan atau suasana hati lagi buruk. Saya coba dengar musik atau melakukan hal lain supaya perhatian saya teralihkan.

**Pertanyaan Mandarin asli:** 我了解在有压力的情况下，你的身体会有一些反应。我想问问你，平时有没有听到一些别人听不到的声音？这些声音可能会让人感到困扰，尤其是在精神紧张的时候。咱们可以聊聊这个情况，看看怎么能帮助你更好地面对。

**Respons Mandarin asli:** 有时候我确实会听到一些别人听不到的声音，特别是在晚上一个人的时候。这些声音不像是有人在跟我说话，而更像是一种低语，时断时续，有时候让我觉得很不安。这种情况在我压力大或者情绪不好的时候比较明显，让我感觉周围的一切都变得很陌生。我试着分散注意力，比如听音乐或者做点其他事情来缓解这种情况。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-027 | patient_246 | dialogue 3 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bisa ceritakan lagi pengalaman suara itu dan apa yang sudah Anda coba untuk menghadapinya?

**Pasien (adaptasi ringkas):** Bisikannya nggak jelas dan putus-putus, biasanya malam saat sendiri. Kalau lagi banyak tekanan atau perasaan nggak enak, jadi lebih terasa. Musik atau kegiatan lain kadang sedikit membantu.

**Pertanyaan Mandarin asli:** 听起来你在晚上的时候会有一些幻听，特别是在情绪不佳或者压力大的时候，这样的体验确实让人感到很不安。为了缓解这种情况，你已经尝试了一些方法，比如听音乐或者转移注意力，这很好。我们可以继续探讨这个话题，看看是否还有其他方法能帮你更有效地处理这些声音。你的感受是很重要的，我想和你一起找到一个让你更舒服的方式来面对这些情况。

**Respons Mandarin asli:** 有时候我会听到一些低语声，特别是在晚上一个人的时候。这些声音断断续续的，不是很清晰，但确实让我感到不安。通常在我情绪不佳或者压力大的时候比较明显，感觉周围的一切都变得陌生。为此，我常常会听音乐或者做点其他事情来分散注意力，这样能稍微缓解一下。

**Catatan review:** Sumber berupa pernyataan dukungan; diadaptasi menjadi undangan menjelaskan pengalaman yang sudah dibahas.

### MDD-ID-028 | patient_246 | dialogue 4 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti orang berbicara ketika tidak ada orang di sekitar?

**Pasien (adaptasi ringkas):** Kadang iya, terutama saat sedih atau tegang. Seperti mempertanyakan pikiran atau tindakan saya, sampai saya merasa terus dinilai. Saya kadang bingung mana yang benar-benar ada dan mana yang nggak.

**Pertanyaan Mandarin asli:** 听你说到有时心情低落的时候会吃不下饭，这种状况也让我感到关心。为了更全面地了解你的情况，我想问一下平时有没有经历过一些可能会让你觉得困扰的事情，比如说有时候会不会听到一些声音，感觉像是有人在跟你说话，但当时周围并没有人呢？我只是想确认有没有这种情况，因为在处理情绪低落的时候，了解所有的方面都很重要。如果有这样的经历，请告诉我，我会尽力帮你。

**Respons Mandarin asli:** 有时候我会听到一些声音，感觉就像有人在跟我说话，但其实周围没有人。尤其是在情绪低落或者紧张的时候，这种感觉会更明显。有时候这些声音会说一些让我感到不安的事情，比如质疑我的想法或者行动，让我觉得好像一直有人在观察和评判我。这种情况让我很困惑，有时候真的不知道该怎么分辨这些声音是真是假。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-029 | patient_246 | dialogue 4 | turn 15

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan suara itu lebih terasa, dan apa pengaruhnya pada kegiatan sehari-hari?

**Pasien (adaptasi ringkas):** Biasanya malam atau saat sendiri, terutama kalau tegang atau sedih. Saya jadi susah tidur dan takut mengambil keputusan karena merasa akan dikritik. Siang nggak terlalu jelas, tapi rasa tertekannya masih ada.

**Pertanyaan Mandarin asli:** 听到你提到有时候会听到一些不存在的声音，这可能让人感到非常不安和困惑。我能体会你这种感觉，像是在对自己怀疑的声音中摸索，这种情况我们通常称为幻听。很多时候，尤其在情绪低落或紧张的时候，它们可能会变得更加明显。现在，我想了解一下这些声音是否有特别固定的时间出现，比如晚上或者某些特定场合？它们对你的日常生活有没有造成什么影响呢？这样我们可以更好地了解这些情况，并找到帮助你的方法。

**Respons Mandarin asli:** 有时候幻听会在晚上或者我一个人待着的时候变得明显。这些声音通常会在我感到紧张或者情绪低落时出现，有时候影响到我的睡眠，感觉自己很难放松下来。它们让我觉得好像有人在监视我，有时甚至质疑我的想法和行为，弄得我不敢做出一些决定，因为害怕被批评。虽然白天的时候这些声音不那么明显，但心里总有种压抑感，像是一直被什么东西困住了。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-030 | patient_246 | dialogue 4 | turn 20

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana rasa sesak di dada itu memengaruhi kegiatan atau kemampuan Anda untuk santai?

**Pasien (adaptasi ringkas):** Kalau dengar orang tua bertengkar, dada saya makin terasa sesak dan jantung berdebar. Saya coba tarik napas dalam, tapi nggak banyak membantu. Jadi susah santai dan fokus melakukan hal lain.

**Pertanyaan Mandarin asli:** 我能感觉到这些时候的胸闷让你非常不舒服。面对压力，比如在学校的作业或者在家里的紧张氛围中，我们身体可能会有这样的反应。我想了解一下，这种胸闷影响你的生活吗？例如，可能会让你无法专心做事或难以放松。如果是这样，我们可以试着找些方法来帮你更好地缓解这些感受。

**Respons Mandarin asli:** 是的，胸闷的时候我确实感觉很难受，特别是在家里听到父母争吵时，那种感觉就更强烈了。好像每次他们声音一大，我的胸口就变得特别紧，心跳也加速。有时候真的不知道该怎么面对，只能深呼吸，但效果不是很好。我会尽量让自己冷静下来，但这些情况确实影响我放松和专心做其他事情。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Suara pertengkaran orang tua merupakan konteks lingkungan; bukan otomatis halusinasi.

### MDD-ID-031 | patient_246 | dialogue 5 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain ketika merasa tegang atau tidak tenang?

**Pasien (adaptasi ringkas):** Pernah beberapa kali, seperti nama saya dipanggil atau ada bisikan di telinga, padahal nggak ada orang. Nggak sering, tapi bikin gelisah. Walaupun tahu suaranya nggak ada sumbernya, saya tetap mencari asalnya.

**Pertanyaan Mandarin asli:** 有没有过在感到特别紧张或不安时出现幻听的情况？就是说，听到一些别人听不到的声音，或者像有人在说话但实际上没人说话的时候。这个信息能帮助我们更好地理解你正在经历的状况。

**Respons Mandarin asli:** 幻听的话，确实有过几次。有时候会在安静的地方突然听到有人喊我名字，或者好像有人在耳边低语，但四周明明一个人都没有。这种情况不是特别频繁，但是每次出现的时候都让我觉得很不安，有点像是在梦里突然被叫醒的那种感觉。我知道这些声音是不存在的，可当时就会忍不住去找声源。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-032 | patient_275 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang sedang Anda alami belakangan ini dalam kehidupan, pekerjaan, atau belajar?

**Pasien (adaptasi ringkas):** Saya merasa ada yang mau mencelakai saya, kadang seperti kepala saya berlubang ditusuk sumpit. Setelah dirawat dan minum obat agak membaik, tapi masih sering bicara sendiri dan marah. Kadang saya dengar suara kakek; saya merasa sedih dan nggak berdaya, tapi nggak punya pikiran bunuh diri.

**Pertanyaan Mandarin asli:** 嗨，很高兴见到你。你最近在工作或学习上有什么让你觉得比较有压力的事情吗？想了解一下你的日常情况。

**Respons Mandarin asli:** 我最近的精神状况不太好，总是觉得有人在害我，这种感觉特别强烈。有时候，我甚至觉得脑子里有个洞，像是被人用筷子戳的。这让我非常不安，也很难专心做事情。虽然在医院住过一段时间，吃药后情况稍微好了一些，但还是会自言自语，性格也变得古怪，经常发脾气。每次想起爷爷，我就觉得心里特别沉重，好像他还在某个地方看着我，有时候还能听到他的声音。这个想法让我很困扰，不知道怎么才能摆脱掉。我也没有自杀的念头，只是感觉很沮丧和无助，不知道该如何面对现在的生活。

**Catatan review:** Memuat keluhan somatik yang tidak biasa dan penyangkalan bunuh diri; keduanya tidak menjadi diagnosis atau kesimpulan risiko.

### MDD-ID-033 | patient_275 | dialogue 1 | turn 6

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda makan lebih banyak dari biasanya dan sulit menghentikannya? Bagaimana perasaan Anda sesudahnya?

**Pasien (adaptasi ringkas):** Kalau sedih atau cemas, saya kadang makan lebih banyak dan susah berhenti, seolah ada dorongan di kepala bilang tambah lagi. Sesudahnya nggak nyaman dan merasa bersalah. Jalan atau musik belum selalu membantu.

**Pertanyaan Mandarin asli:** 在饮食方面，你有没有注意到自己有时会吃得过多，或者有一种难以控制的冲动去吃东西？这种情况会让你感到不舒服或内疚吗？

**Respons Mandarin asli:** 有时候我确实会吃得比平时多，尤其是在情绪特别低落或者感到焦虑的时候。那种冲动很难控制，就像脑子里有个声音在不停地说“再多吃一点吧”。不过每次这样之后，我都会觉得很不舒服，甚至有点内疚，因为知道这并不是正常的饮食习惯。我尝试过用其他方法转移注意力，比如散步或听音乐，但这种冲动还是时不时冒出来。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Ungkapan seolah suara menyuruh makan adalah metafora/dorongan pada kurasi, bukan perintah halusinasi yang telah dipastikan.

### MDD-ID-034 | patient_275 | dialogue 1 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara saat sendiri atau suasana sepi? Bisa ceritakan?

**Pasien (adaptasi ringkas):** Kadang ada suara samar seperti orang berbisik. Awalnya saya pikir kakek memanggil, walaupun beliau sudah meninggal. Rasanya nyata tapi nggak jelas asalnya; membaca atau musik juga belum banyak membantu.

**Pertanyaan Mandarin asli:** 有没有过一些时候，像在情绪不稳定或压力大的情况下，会听到一些声音，其实这些声音可能并没有真实存在呢？比如在安静的环境中或者是自己一个人时会出现这种情况。

**Respons Mandarin asli:** 有时候，我确实会听到一些声音，尤其是在安静的时候或者我一个人的时候。这些声音总是模糊不清，有时候像是有人在低声说话，但又听不清楚具体内容。起初，我会觉得那些声音可能是爷爷在叫我，虽然知道他已经不在了，但这种感觉很真实，像是他一直在身边。这让我有点困惑，因为这些声音似乎没有实际来源。我试过分散注意力，比如看书或者听音乐，但是效果并不好。有时候甚至怀疑自己是不是出问题了，不过我也尽量不去多想。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-035 | patient_275 | dialogue 2 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara tanpa sumber yang jelas? Kapan biasanya muncul?

**Pasien (adaptasi ringkas):** Ada, tapi nggak sering. Biasanya malam saat sendiri, seperti bisikan yang nggak jelas isinya. Walaupun tahu nggak nyata, tetap bikin tegang dan kadang muncul meski saya berusaha santai.

**Pertanyaan Mandarin asli:** 在你感到孤独或者焦虑的时候，有没有听到过一些并不存在的声音呢？这些声音是偶尔出现，还是在特定情况下会更频繁地出现，比如晚上一个人的时候？

**Respons Mandarin asli:** 幻听的情况确实有，不过不是特别频繁。通常在晚上一个人待着的时候会更容易出现，可能是因为那时候思绪比较活跃，总想着很多事情。有时候听到一些模糊的声音，像有人在低声说话，但仔细听又分辨不出是什么内容。虽然知道这些声音并不是真的，但它们还是让我感到有些紧张和不安。这种情况对我来说挺困扰的，因为即便是在尝试放松或者转移注意力时，这些声音还是偶尔会冒出来，影响我的情绪和心情。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-036 | patient_275 | dialogue 3 | turn 4

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Keadaan apa yang membuat rasa curiga dan tidak nyaman Anda bertambah atau berkurang?

**Pasien (adaptasi ringkas):** Kalau di rumah bersama ibu tiri, terutama saat dikritik atau diabaikan, perasaan itu makin kuat. Di sekolah, mendengar orang berbisik juga bikin saya curiga. Kalau sendiri sambil dengar musik atau jalan, kadang agak ringan.

**Pertanyaan Mandarin asli:** 能不能讲讲，有没有哪些特定的情境或事件会让你那些不安和怀疑的想法加重或者稍微减轻？比如说，跟人交流的时候或者是在某些特定的地方待着时？

**Respons Mandarin asli:** 我发现当我在家里，特别是继母在家的时候，那些不安和怀疑的想法会加重。她的一些举动，比如挑剔或冷落，会让我重新回到以前的那种孤立感中。另外，有时候在学校，当听到有人窃窃私语，我就会开始怀疑他们是不是在谈论我，脑子里就会冒出那些消极的想法。反而有时候，一个人安静待着，听音乐或散步时，那些想法会稍微减轻，因为至少那时没人直接给我压力。我觉得，这种环境的变化对我的情绪波动影响挺大的。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Bisikan orang lain di sekolah tidak otomatis suara tanpa sumber.

### MDD-ID-037 | patient_275 | dialogue 3 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar seperti nama dipanggil atau suara berbisik? Kapan lebih sering terjadi?

**Pasien (adaptasi ringkas):** Kadang saya dengar nama dipanggil atau bisikan. Lebih sering saat sedih atau tertekan, terutama malam sepi. Kadang terasa nyata sekali sampai saya susah membedakannya.

**Pertanyaan Mandarin asli:** 平时有没有听到过一些实际上不存在的声音，比如有人叫你的名字或者耳边有低语声？这种情况会不会在你心情低落或者压力大的时候更频繁出现？

**Respons Mandarin asli:** 有时候我会听到一些不存在的声音，像有人在叫我的名字或者耳边有低语声。这种情况常常在我心情低落或者压力大的时候更频繁出现。尤其是在夜深人静的时候，仿佛整个世界都在窃窃私语，让我感觉自己被包围了一样。有时甚至会觉得这些声音很真实，让我分不清到底是不是幻觉。这种经历真的很让人困扰，因为它们总是在最不适合的时候打扰到我。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-038 | patient_275 | dialogue 4 | turn 18

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Apa pengaruhnya pada Anda?

**Pasien (adaptasi ringkas):** Kadang, terutama saat sendiri. Suaranya mengkritik atau mengatakan hal yang bikin gelisah. Saya jadi makin tegang dan curiga; sudah coba mengabaikan, tapi tetap muncul.

**Pertanyaan Mandarin asli:** 平时你有没有听到过一些其他人听不到的声音，比如说有人在说话或者其他声音？这种情况会不会让你感到困扰或者担心？如果有，这些声音通常是在什么情况下出现的呢？

**Respons Mandarin asli:** 有时候我确实会听到一些别人听不到的声音，特别是在我一个人待着的时候。这种情况让我感到很困扰，尤其是当那些声音开始批评我或者说一些让我不安的话时。我常常分不清这些声音是真的还是我的幻觉，有时候就像有人在我耳边低声细语。出现这种情况时，我会变得更加紧张和多疑，总觉得自己被监视或者议论。我试过努力忽略这些声音，但它们总是不请自来，让人很难安心。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-039 | patient_275 | dialogue 5 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara tetapi tidak menemukan sumbernya? Apa yang Anda rasakan?

**Pasien (adaptasi ringkas):** Kadang seperti ada orang ngomong sama saya, padahal nggak ada orang. Kadang membicarakan saya, jadi saya bingung dan takut. Saya tahu itu nggak nyata, tapi tetap sulit mengabaikannya dan kadang mengganggu keseharian.

**Pertanyaan Mandarin asli:** 最近有没有感觉到周围好像有人在说话，但其实没人？有时会不会听到一些声音，像是有人在和你讲话或者发出什么声响，却又找不到来源？这种情况会不会让你感到困惑或者害怕呢？

**Respons Mandarin asli:** 我平时偶尔会听到一些声音，像是有人在对我说话，但实际上周围根本没有人。有时候这些声音还会讨论我的事情，弄得我特别不安和困惑。我知道它们不是真实的，但那种感觉还是挺吓人的。即使明白这些声音没法伤害我，我还是很难完全忽略掉，有时甚至会影响到我的日常生活。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-040 | patient_328 | dialogue 1 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti seseorang sedang berbicara kepada Anda, saat tidak ada orang di sekitar?

**Pasien (adaptasi ringkas):** Iya, kadang seperti ada orang ngomong sama saya, padahal di sekitar nggak ada siapa-siapa.

**Pertanyaan Mandarin asli:** 有没有平时听到一些不存在的声音，或者感觉有人在对你说话的时候？

**Respons Mandarin asli:** 嗯，有时候会听到一些声音，像是有人在和我说话，但四周没人。

**Catatan review:** Redaksi pertanyaan, respons dan ringkasan minimal sebelumnya diterima pemilik proyek; izin dan approval SFT belum diberikan.

### MDD-ID-041 | patient_328 | dialogue 2 | turn 15

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Bisa ceritakan perasaan Anda?

**Pasien (adaptasi ringkas):** Kadang seperti ada bisikan yang nggak jelas isinya, terutama saat banyak tekanan atau malam sendiri. Saya tahu nggak nyata, tapi tetap bingung dan gelisah. Rasanya seperti diawasi atau dibicarakan diam-diam.

**Pertanyaan Mandarin asli:** 最近有没有听到过一些别人听不到的声音呢？有时候，特别是在压力大的情况下，有些人会有这样的经历。就像脑海里有个声音在说话，但你知道那并不是别人说的。这种情况可能会让人感到困惑和不安。如果你愿意，可以跟我分享一下你的感受，我们一起来看看怎么更好地应对。

**Respons Mandarin asli:** 有时候会听到一些声音，特别是在我感到压力很大的时候。那些声音有时候像是在说话，但又听不清具体内容，就好像有人在耳边低语。我知道这些声音不是真实的，但它们还是让我感到困惑和不安。尤其是晚上，一个人的时候，这种情况更明显。这些幻听常常让我觉得有人在监视我，或者背后议论我，让我更加紧张和焦虑。我总担心是不是哪里出了问题，有没有人在暗中对付我。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-042 | patient_328 | dialogue 3 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan suara itu paling terasa? Apakah memengaruhi konsentrasi Anda?

**Pasien (adaptasi ringkas):** Paling terasa saat sepi, terutama malam sendiri. Saya dengar suara nenek dari pihak ibu berbicara lembut, kadang bikin tenang. Tapi juga mengalihkan perhatian dan bikin pikiran saya makin kacau.

**Pertanyaan Mandarin asli:** 有没有发现幻听在什么时候特别明显？比如安静的时候，还是当你感到压力大的时候出现得更多？这些幻听会让你分心吗，感觉它们影响了你的专注和思维吗？

**Respons Mandarin asli:** 幻听主要在安静的时候特别明显，尤其是晚上一个人呆着的时候。我能听到外婆的声音，她轻声对我说话，就像以前那样让我觉得安心。不过这些声音有时候也让我分心，尤其是在我试图专注做某件事情的时候。虽然有时它们会让我觉得外婆还在身边，但也让我的思维变得更加混乱。

**Catatan review:** Suara nenek dari pihak ibu dinilai menenangkan sekaligus mengganggu konsentrasi. Tidak semua suara menimbulkan takut.

### MDD-ID-043 | patient_328 | dialogue 4 | turn 17

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana tidur Anda belakangan ini? Apakah sulit mulai tidur atau terbangun malam hari?

**Pasien (adaptasi ringkas):** Susah mulai tidur karena pikiran kacau. Bisikan kadang muncul tengah malam sampai saya terbangun ketakutan lalu nggak bisa tidur lagi. Siang capek sekali, tapi malam tetap tegang.

**Pertanyaan Mandarin asli:** 最近心情不好，可能也会影响到你的睡眠。想了解一下你最近的睡眠情况，入睡有没有困难？或者你是不是会半夜醒来，再也睡不着呢？这些都是我们需要留意的小细节，因为它们可以告诉我们很多关于你现在状态的信息。如果你的睡眠问题有点严重，那我们可以看看有哪些方式能帮你改善，让你休息得更好。在心情不好的时候，好好休息真的很重要。

**Respons Mandarin asli:** 最近入睡确实有些困难，晚上躺下后总是脑子里很乱，那些低语声也会在半夜响起，有时吓得直接醒过来，然后再也睡不着。白天特别累，但一到晚上就精神紧绷，这种状态挺难受的。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-044 | patient_328 | dialogue 5 | turn 1

Label sumber: `ambiguous`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana keadaan Anda belakangan ini? Adakah masalah dalam pekerjaan atau belajar?

**Pasien (adaptasi ringkas):** Nggak ada masalah khusus. Tapi kadang saya gelisah, seperti ada orang memperhatikan saya. Malam susah tidur dan kepala saya terasa penuh suara.

**Pertanyaan Mandarin asli:** 最近学习或者工作上有没有什么让你烦心的事情？感觉怎么样？

**Respons Mandarin asli:** 最近没啥烦心的事，但有时候会觉得特别不安，像是周围有人盯着我看。我晚上老是睡不着，脑子里总有很多声音。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Kepala penuh suara belum membedakan pikiran, ingatan, dan pengalaman auditori.

### MDD-ID-045 | patient_328 | dialogue 5 | turn 3

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seberapa sering perasaan Anda berubah, dan apa yang membuatnya lebih berat?

**Pasien (adaptasi ringkas):** Kadang beberapa kali sehari, terutama saat sendiri. Lihat lampu berkedip bisa mengingatkan saya pada nenek dan bikin sedih. Suara yang familiar kadang bikin kesal; malam kepala saya terasa ramai sekali.

**Pertanyaan Mandarin asli:** 最近情绪波动大概有多频繁？比如说，一天几次或者一周几次？有什么特别的情况让这些情绪加重吗？

**Respons Mandarin asli:** 最近情绪波动挺频繁的，有时候一天好几次，尤其是在我独处的时候。有时会因为一些小事情就突然心情不好，比如看到某个地方的灯光忽闪忽闪，我就会想起奶奶，然后整个人就特别低落。有时候听到一些熟悉的声音，也会觉得特别烦躁。晚上更严重，总是感觉脑子里吵得厉害，怎么也安静不下来。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Suara familiar dan kepala ramai tidak cukup untuk memastikan suara tanpa sumber.

### MDD-ID-046 | patient_328 | dialogue 5 | turn 4

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang Anda lakukan ketika pikiran terasa ramai pada malam hari? Adakah yang membantu?

**Pasien (adaptasi ringkas):** Perasaan saya sering berubah, terutama saat sendiri, kadang beberapa kali sehari. Lampu berkedip mengingatkan saya pada nenek, dan suara familiar bisa bikin kesal. Kalau malam kepala ramai sekali dan saya susah tenang.

**Pertanyaan Mandarin asli:** 晚上脑子吵得厉害的时候，你会怎么应对呢？有没有什么事情或者活动能稍微缓解这种状况？

**Respons Mandarin asli:** 最近情绪波动很频繁，尤其是独处的时候，有时一天好几次。比如，晚上一个人待着时，会因为一些小事情突然心情不好，比如看到灯光忽闪忽闪，就想起奶奶，心情特别低落。有时候听到熟悉的声音，也会觉得烦躁。晚上脑子里吵得厉害，总是无法安静下来。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Pertanyaan tentang coping belum dijawab; respons mengulang keluhan. Jangan mengarang strategi coping untuk memperbaikinya.

### MDD-ID-047 | patient_328 | dialogue 5 | turn 19

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain saat gelisah atau sulit tidur? Apa pengaruhnya?

**Pasien (adaptasi ringkas):** Sering, terutama malam atau saat gelisah. Kadang bisikan nggak jelas, kadang suara nenek dari pihak ayah. Walaupun tahu nggak mungkin, terasa beliau dekat; saya makin tegang dan susah tidur.

**Pertanyaan Mandarin asli:** 在你晚上翻来覆去的时候，或者心跳加快、感觉特别不安的时候，会不会有听到一些别人听不到的声音呢？像是有人说话、响声或者音乐之类的声音？这些声音让你更难放松吗？

**Respons Mandarin asli:** 嗯，我确实经常会听到一些声音，尤其是在晚上或者特别不安的时候。有时候感觉就像有人在低声说话，但我听不清楚具体在说什么。还有的时候，我能听到奶奶的声音，虽然知道这不可能是真的，但总感觉她就在附近，这让我很难放松下来。每当这些声音出现时，我会变得更加紧张和焦虑，让我更加难以入睡。

**Catatan review:** Nenek dari pihak ayah pada cabang ini; jangan digabung dengan nenek dari pihak ibu pada dialogue 3.

### MDD-ID-048 | patient_328 | dialogue 5 | turn 20

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah belakangan ini Anda merasa sangat sedih, putus asa, atau menangis?

**Pasien (adaptasi ringkas):** Kadang saya pesimis dan putus asa, terutama waktu dengar suara itu. Kalau teringat nenek saya bisa menangis. Rasanya sedih sekali dan nggak berdaya.

**Pertanyaan Mandarin asli:** 这些晚上听到的声音和焦虑感可能让你觉得很压抑，有没有感觉到情绪上更加悲观或绝望？会不会因为这种情绪流泪或者哭泣？

**Respons Mandarin asli:** 是的，我有时会感到悲观和绝望，尤其是在听到那些声音的时候。我会流泪，想起奶奶的时候特别难过，那种感觉总是让我无能为力。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-049 | patient_422 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Apa yang paling mengganggu?

**Pasien (adaptasi ringkas):** Saya merasa terus diperhatikan dan dengar suara yang mengkritik saya. Saya juga curiga ponsel disadap, jadi tegang dan susah tidur. Keadaan ini sekitar dua bulan, mulai setelah masa hamil dan melahirkan.

**Pertanyaan Mandarin asli:** 你好，我是这里的心理医生。我们今天先聊聊你的精神状态吧。最近你的心情怎么样？有没有遇到什么特别让你困扰的事情？

**Respons Mandarin asli:** 最近，我总是觉得有人在盯着我，好像无论我做什么都有双眼睛在背后看着。这种感觉让我很不安，尤其是当我一个人在家的时候。我还会听到一些声音，这些声音不停地批评我，就像以前大学时那些冲突的回声又回来了。我也一直怀疑我的手机被监听，觉得周围的人都在谈论我。每天晚上都很难入睡，脑子里一直有这些念头打转，让我无法平静下来。这种状态持续了两个月了，从怀孕生育后就开始了。我总是感到紧张，好像任何事情都会让我变得不安。

**Catatan review:** Ada konteks hamil/melahirkan. Pertahankan konteks sumber tanpa menyimpulkan diagnosis atau memakai profil Ardi.

### MDD-ID-050 | patient_422 | dialogue 1 | turn 15

Label sumber: `present`; waktu: `sleep_or_dream`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana tidur Anda dan pengaruhnya pada keadaan Anda siang hari?

**Pasien (adaptasi ringkas):** Saya bisa berjam-jam baru tidur, lalu terbangun dan susah tidur lagi. Menjelang tidur kadang seperti ada orang berbisik membicarakan saya. Siangnya lelah sekali dan lebih gampang cemas.

**Pertanyaan Mandarin asli:** 说到这些，能聊聊你的睡眠情况吗？比如晚上入睡有没有困难，或者容易醒来？如果有影响的话，这种情况会不会让你白天觉得更疲惫或者情绪更糟呢？

**Respons Mandarin asli:** 最近我的睡眠很不好，入睡特别困难，经常躺在床上翻来覆去几个小时才勉强睡着。就算好不容易入睡了，也会半夜突然醒来，然后再也无法入眠。我想这和我时不时听到那些不存在的声音有关，这些声音总是在我快要入睡的时候出现，让我感觉有人在耳边窃窃私语或议论我。这种情况让我白天特别疲惫，整个人像被掏空了一样，有时候觉得连睁开眼睛的力气都没有。也因为没休息好，我白天的情绪也更加不稳定，容易焦虑和紧张，稍微有点风吹草动就觉得心慌。对于这种反复无常的情况，我真是感到束手无策。

**Catatan review:** Waktu sumber perlu review: sleep_or_dream. Suara muncul dekat onset tidur. Perlu membedakan pengalaman saat terjaga, transisi tidur, dan mimpi.

### MDD-ID-051 | patient_422 | dialogue 1 | turn 19

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda merasa pusing atau sakit kepala? Kapan biasanya terjadi?

**Pasien (adaptasi ringkas):** Kadang pusing seperti mau kehilangan keseimbangan, terutama saat tertekan atau dengar suara itu. Nggak sering. Sakit kepala biasanya kalau kurang tidur atau capek, lalu membaik setelah istirahat.

**Pertanyaan Mandarin asli:** 那平时你有没有经常觉得头晕或者头痛呢？这种情况通常是在什么情况下出现的？会不会有影响到你日常的生活和工作？

**Respons Mandarin asli:** 嗯，我有时候会感到头晕，特别是在压力大的时候或者听到那些声音的时候。那种感觉就像是突然站不稳，有点晃，不过不会太频繁。倒是不怎么头痛，除非晚上睡不好或者特别累才会有些胀痛，但一般不会持续太久，休息一下就好了。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-052 | patient_422 | dialogue 2 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang paling mengganggu perasaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya merasa diawasi dan ponsel disadap. Dulu setelah kakek dari pihak ibu meninggal, saya sering dengar suara beliau; sekarang lebih seperti bisikan orang membicarakan saya. Itu bikin tegang dan mengganggu tidur serta kegiatan saya.

**Pertanyaan Mandarin asli:** 你好，我是这里的心理医生。咱们聊聊你的精神状况吧。最近有没有什么让你觉得心里不太舒服或者困扰的事情呢？

**Respons Mandarin asli:** 是啊，我一直感觉被人监视，手机也像是被监听了。总有一种被跟踪的感觉，有时候还能听到不该有的声音。我不知道为什么会这样，但这种紧张和焦虑感挥之不去。我想可能跟我以前经历的事情有关吧。大学时我最亲近的外公去世后，那种失落和孤独感至今都让我难以摆脱。当时我经常听到外公的声音，那种幻觉让我感到他一直在身边，现在这些声音变得更加扰人，像是周围的人在窃窃私语或者议论着我。这让我每天都很紧张，也影响了我的睡眠和日常生活。我只是希望能找到一些方法来帮助我平静下来。

**Catatan review:** Suara kakek dari pihak ibu dan konteks kehilangan; jangan digeneralisasi sebagai diagnosis tertentu.

### MDD-ID-053 | patient_422 | dialogue 3 | turn 1

Label sumber: `ambiguous`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Apa yang membuat Anda tidak nyaman?

**Pasien (adaptasi ringkas):** Saya merasa diawasi dan diikuti, ponsel seperti disadap, dan seperti mendengar orang membicarakan saya. Malam susah tidur; kadang saya sulit membedakan kenyataan dan perasaan seperti mimpi. Sejak kehilangan persahabatan yang penting, keadaan saya belum membaik.

**Pertanyaan Mandarin asli:** 你好，很高兴见到你。咱们先聊聊你最近的精神状态吧。平常的时候，情绪怎么样？有没有什么特别让你感到困扰的事情？

**Respons Mandarin asli:** 最近我的精神状态很不稳定。我总觉得有人在盯着我，好像被人监视和跟踪了。手机也像是被监听了，我能听到一些人在议论我。这种感觉让我特别紧张，尤其是晚上，入睡很困难，睡得也不深。我常常感觉自己和现实分不清楚，就像活在梦里一样。虽然我意识是清醒的，但总是感到不安全。这些情况可能和我之前的一些经历有关，比如失去了一段非常重要的友谊，那让我感到非常孤独无助。从那之后，我就开始出现这些幻觉和妄想，这种状态一直没有好转。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Merasa dibicarakan belum jelas sumber auditori; label ambiguous tidak diubah.

### MDD-ID-054 | patient_422 | dialogue 3 | turn 18

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak jelas sumbernya? Dalam keadaan apa?

**Pasien (adaptasi ringkas):** Pernah, terutama saat sepi atau sangat cemas. Seperti ada orang bicara padahal saya tahu nggak ada orang, tapi terdengar nyata. Bisa di rumah atau di luar, dan bikin saya merasa diperhatikan.

**Pertanyaan Mandarin asli:** 在感受到焦虑和紧张的时候，有时候我们的大脑可能会制造出一些声音或者话语，让我们感觉像是有人在和我们说话。你有没有过这种经历，听到一些不属于这个环境的声音呢？有些人可能会在很安静的时候，或者特别焦虑的情况下听到。想了解一下你有没有类似的情况，这样我可以更好地帮助你。

**Respons Mandarin asli:** 是的，我有过这种经历。在特别安静的时候或者当我感到非常焦虑时，会听到一些不属于环境的声音，就像有人在说话。虽然我知道周围没人，但那些声音会让我觉得很真实。有时候是在家里，有时候是在外面，这种感觉很强烈，就像有人在暗中讨论我一样。这让我感到非常不安，仿佛所有人都在盯着我。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-055 | patient_422 | dialogue 4 | turn 8

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Seberapa sering?

**Pasien (adaptasi ringkas):** Kadang saat malam sepi, seperti bisikan orang atau nenek berbicara. Saya tahu nggak nyata, tapi kadang terasa menenangkan, seperti mengingatkan atau menghibur. Nggak menentu; bisa beberapa hari nggak ada, dan saya kadang justru menantikannya.

**Pertanyaan Mandarin asli:** 有没有出现过幻听？比如听到一些别人听不到的声音或者对话？这些声音频率如何？

**Respons Mandarin asli:** 嗯，我确实会听到一些别人听不到的声音，特别是在夜深人静的时候。这些声音有时像是有人在低声议论，有时候又像是奶奶在跟我说话。我知道这不是真实的，但每次听到这些声音，总觉得它们是来提醒我或者安慰我的。频率不是很固定，有时候几天都不会有，但一旦出现，会让我感到既安心又困惑。我有时甚至期待这种声音，因为觉得它能带给我一点安全感，尤其是在我感到孤独的时候。

**Catatan review:** Suara bisa menenangkan dan kadang dinantikan; jangan otomatis mengubah emosi menjadi takut.

### MDD-ID-056 | patient_422 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang mengganggu perasaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya merasa diperhatikan, terutama waktu pakai ponsel, seperti disadap. Belakangan sering dengar suara seperti orang membicarakan saya. Saya jadi tegang, susah konsentrasi dan susah tidur, seperti akan terjadi sesuatu yang buruk.

**Pertanyaan Mandarin asli:** 最近情绪上有什么让你困扰的事情吗？比如经常感到焦虑、低落，或者其他不舒服的情绪？

**Respons Mandarin asli:** 是，我总觉得有人在盯着我，尤其是当我用手机的时候，总觉得被监听了。最近，我常常听到一些声音，好像有人在议论我。整个人有点紧张，脑子里都是这些事情，让我有些难以集中注意力。我也不太好入睡，总觉得会有什么不好的事情发生。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-057 | patient_675 | dialogue 1 | turn 12

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara atau percakapan yang tidak ada sumbernya?

**Pasien (adaptasi ringkas):** Nggak pernah. Saya nggak mengalami suara atau percakapan seperti itu.

**Pertanyaan Mandarin asli:** 有些人可能会在情绪不稳定或压力大的时候体验到幻听的现象，通常是指听到不存在的声音或对话。我想了解一下，你有没有过这种经历？如果有的话，这种声音是在什么时候出现的呢？这种情况可能和我们的心理状态有一定关系，如果你愿意分享，我会尽力帮助你理解和处理这些感受。虽然面对这样的事情不容易，但知道你并不孤单，我们可以一起找到应对的方法。

**Respons Mandarin asli:** 我没有经历过幻听，没有听到不存在的声音或者对话。这种现象在我身上没有发生过。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer.

### MDD-ID-058 | patient_675 | dialogue 2 | turn 6

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Saat merasa tertekan, pernahkah Anda mendengar suara aneh atau suara yang tidak didengar orang lain?

**Pasien (adaptasi ringkas):** Nggak, saya nggak pernah dengar suara aneh seperti itu.

**Pertanyaan Mandarin asli:** 在经历这些紧张和压力时，你有没有注意到一些奇怪的声音，或者听到别人没听到的声音？有时候，当人们感觉特别焦虑时，可能会出现这种现象。如果有的话，我们可以一起探讨下看看这方面的情况。

**Respons Mandarin asli:** 没有，我平时没有听到过奇怪的声音。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer.

### MDD-ID-059 | patient_675 | dialogue 3 | turn 3

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain, misalnya suara yang mengomentari atau meminta Anda melakukan sesuatu?

**Pasien (adaptasi ringkas):** Nggak, saya nggak dengar suara seperti itu, termasuk yang orang lain nggak dengar.

**Pertanyaan Mandarin asli:** 有没有听到一些别人听不见的声音？比如说，评论你的声音或者指使你去做某些事的声音？

**Respons Mandarin asli:** 没有听到过那些声音，我也没有出现别人听不见的声音。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer.

### MDD-ID-060 | patient_675 | dialogue 4 | turn 14

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Kapan biasanya muncul?

**Pasien (adaptasi ringkas):** Nggak pernah, bahkan saat saya sangat cemas.

**Pertanyaan Mandarin asli:** 有没有平时听到一些别人听不到的声音？这些声音一般什么时候出现，有没有特别的情况会让它们更明显？

**Respons Mandarin asli:** 没有，我平时没听到过别人听不到的声音。即便是很焦虑的时候，也没有这种情况发生。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer.

### MDD-ID-061 | patient_675 | dialogue 4 | turn 19

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana keadaan pekerjaan Anda? Apa yang membuat Anda tertekan?

**Pasien (adaptasi ringkas):** Saya punya tanggung jawab manajemen dan sering harus mengambil keputusan mendadak. Saya mulai sering lupa kata atau salah menilai saat rapat, lalu merasa rekan membicarakan saya kalau mereka berbisik. Saya mengandalkan kopi, tapi malam malah susah tidur dan makin kelelahan.

**Pertanyaan Mandarin asli:** 能说说你工作上的情况吗？比如压力大吗，或者工作环境有什么影响你的情绪和精神状态？

**Respons Mandarin asli:** 工作上的压力确实很大，我是管理人员，经常要面对各种突发情况和高强度的决策。有时候觉得自己的记忆力和精力跟不上了，尤其在开会时容易忘词或者做出错误判断。这让我感到特别沮丧，好像再努力也无法控制这些状况。周围同事似乎总在背后议论我，让我更敏感，每次听到低声说话都觉得是在讨论我的问题。为了应对这种紧张，我依赖咖啡来保持清醒，但晚上却常失眠，身心疲惫不堪。我现在有些无助，不知道如何改善这种状态。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Bisikan rekan dan interpretasi sedang dibicarakan dipisahkan; bukan otomatis halusinasi.

### MDD-ID-062 | patient_675 | dialogue 5 | turn 8

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara atau suara lain tanpa menemukan sumbernya? Seberapa sering?

**Pasien (adaptasi ringkas):** Nggak pernah, baik waktu sendiri di rumah maupun di luar. Kalau sepi juga nggak tiba-tiba dengar suara aneh. Jadi hal itu nggak mengganggu saya.

**Pertanyaan Mandarin asli:** 有没有过听到一些实际上不存在的声音？比如在安静的时候听到有人说话、音乐声或者其他噪音，但周围的人却没有注意到。这种情况是否频繁，通常发生在什么情况下呢？

**Respons Mandarin asli:** 没有听到过那些不存在的声音，也没有在安静的时候听见什么奇怪的噪音，周围的人也没提到过类似的事情。即便我一个人在家或者在外面，也不会出现这种幻听的情况。我想这方面倒是还算正常，没有太大困扰。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer.

### MDD-ID-063 | patient_757 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bisa ceritakan keadaan hidup Anda belakangan ini, termasuk pekerjaan atau keluarga?

**Pasien (adaptasi ringkas):** Saya takut kena PHK, investasi rugi dan juga tertipu uang. Saya sedih, susah tidur, sakit kepala, dan sering menyalahkan diri. Saat sendiri kadang ada suara seperti menuduh saya; telepon keluarga sedikit membantu, tapi saya masih merasa nggak berdaya.

**Pertanyaan Mandarin asli:** 你好，我是这边的心理医生。咱们今天就轻松聊聊吧，不用太紧张。我想先了解一下你最近的生活状况，譬如工作、家庭或者是其他让你觉得有压力的事情。你觉得可以从哪方面开始分享呢？

**Respons Mandarin asli:** 最近我的精神状况不太好，总觉得生活很压抑。因为工作压力大，感觉随时可能被裁员，加上投资失利，也被骗了些钱，情绪一直很低落。我睡眠不好，经常醒来就再也睡不着，头痛也挺厉害的。有时候会有些消极的念头，甚至自责自己没做好事情。特别是在独处的时候，会听到一些奇怪的声音，好像在指责我，我知道这不正常。虽然有时候和家人通电话能让我稍微放松，但总体还是感觉无力，有点困在一个无形的牢笼里似的。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-064 | patient_757 | dialogue 2 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana keadaan kehidupan sehari-hari Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya cemas karena mungkin kena PHK dan habis rugi investasi. Tidur cuma empat sampai lima jam, sering terbangun, kadang dengar suara dan punya pikiran yang sulit saya jelaskan. Saya merasa nggak berdaya dan makin jarang bicara dengan orang selain keluarga.

**Pertanyaan Mandarin asli:** 你好，感谢你过来和我聊聊。能不能先简单说说你最近生活里的大致情况呢？比如工作、家庭，或者有什么特别让你开心或者不开心的事情发生？我想了解一下你的日常状况。

**Respons Mandarin asli:** 最近生活挺有压力的，工作上可能会被裁员，这让我很焦虑。晚上睡不好觉，经常醒来，只能睡四五个小时。心情一直低落，偶尔还会有些幻听和妄想。我觉得自己不太能应对这些事情，有时候真的感觉很无助，特别是在投资失利之后。和家人以外的人交流也少了很多，只想安静地待着。有时我甚至感到身体上的疼痛，不知道该怎么改善这种状况。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-065 | patient_757 | dialogue 2 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang Anda alami saat mencoba tidur, dan apa yang sudah dicoba agar lebih mudah tidur?

**Pasien (adaptasi ringkas):** Pikiran saya terus ke pekerjaan dan keluarga, terutama keadaan anak saya, kadang juga muncul suara. Musik lembut dan mengatur jam tidur belum banyak membantu. Tidur saya dangkal dan sering terbangun, jadi besoknya lemas.

**Pertanyaan Mandarin asli:** 最近你提到晚上睡不好觉，还经常醒来，似乎只能够睡四五个小时。想了解一下，你是不是入睡困难，还是容易早醒呢？有没有试过什么方法帮助自己更好地入眠，比如说调整作息、听一些轻音乐之类的？另外，我想知道你醒来的时候，是因为心里在想事情，还是身体有不舒服的感觉呢？这些细节可能帮我们更清楚地了解你的睡眠状况。失眠或者短时间的休息不足也会对情绪有很大影响，我们可以一起看看怎样能逐步改善这个问题。

**Respons Mandarin asli:** 入睡的时候，我感觉脑子里总是有很多事情在转，不停地想着工作上的事和家庭的压力，尤其是担心儿子的状态，有时还会莫名其妙地听到一些声音，这些让我很难放松下来。试过躺在床上听轻音乐，但好像效果不太明显，还是会一直醒来，睡得特别浅。我也尝试过调整作息，可是不知道为什么，总觉得身体紧绷着，就算累得要命，也很难进入深度睡眠。这种情况让我第二天整个人都没有精神，只能勉强撑着。

**Catatan review:** Keluhan dekat onset tidur; tidak menetapkan semua suara terjadi saat sadar penuh.

### MDD-ID-066 | patient_757 | dialogue 2 | turn 4

Label sumber: `present`; waktu: `sleep_or_dream`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Saat mencoba tidur, apa yang paling memenuhi pikiran Anda? Seperti apa suara yang Anda sebut tadi?

**Pasien (adaptasi ringkas):** Saya terus memikirkan anak saya, terutama waktu dia bolos sekolah, lalu merasa bersalah. Kadang terdengar seperti anak menangis. Saya tahu nggak nyata, tapi tetap mengganggu dan bikin saya susah tenang.

**Pertanyaan Mandarin asli:** 我明白，这些想法和担忧可能让你在入睡时很难放松下来。为了更深入地了解你的情况，我想问一下，当你躺在床上试图入睡时，头脑中有没有一些特别突出的想法反复出现？比如关于工作的某个具体问题或者家庭中的某件事情？这些可能是导致你无法安静下来的原因，我们可以一起看看有没有办法去缓解这种情绪，让大脑慢慢平静下来。另外，你提到晚上会莫名其妙地听到一些声音，能不能稍微说一下这些声音是什么样的？理解它们的性质也许对我们找出如何帮助你有所帮助。无论是什么声音，我都希望能找到一个让你更轻松入眠的方法。

**Respons Mandarin asli:** 晚上躺下的时候，我的脑子里总是会浮现出儿子的问题，尤其是那天他逃学后的情景，让我感到无比自责。除此之外，时不时地听到一些像孩子哭泣的声音，这让我非常困扰，即使我知道这不是真的，但还是挥之不去。我觉得这些都是我无法安静下来的原因。

**Catatan review:** Waktu sumber perlu review: sleep_or_dream. Tangisan anak dan rasa bersalah dipertahankan sebagai laporan; belum membuktikan perintah atau sebab klinis.

### MDD-ID-067 | patient_757 | dialogue 2 | turn 5

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Dalam keadaan apa suara itu muncul atau lebih terasa?

**Pasien (adaptasi ringkas):** Biasanya saat sangat capek atau banyak tekanan, terutama malam sepi. Seperti tangisan anak yang terus muncul meskipun saya tahu nggak nyata. Itu mengingatkan saya pada masalah anak dan rasa bersalah saya.

**Pertanyaan Mandarin asli:** 听到这些声音一定让你感到不安，特别是当你知道它们并不是真实存在的。我想更了解一下这种体验。当这些声音出现时，是在你特别疲惫的时候，还是在特定环境中，比如说周围比较安静的时候呢？此外，你有注意到这些声音在什么时候会变得更明显吗，比如说是在压力比较大的时候？弄清楚这些细节可能帮助我们找出有效的缓解办法，让你的内心变得更安静、平和。你的经历很重要，我们一起慢慢地找到能够让你放松的方法。

**Respons Mandarin asli:** 幻听主要出现在我特别疲惫或压力大的时候，尤其是在夜深人静的时候更明显。声音通常像孩子的哭泣声，虽然知道不是真的，但它们会不断地出现，让我很困扰。这些声音总让我想起儿子的问题和我的自责感。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-068 | patient_757 | dialogue 3 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya sedih dan cemas, tidur cuma empat sampai lima jam karena sering terbangun. Kadang seperti ada bisikan di telinga, sampai susah konsentrasi, termasuk saat menyetir. Setelah rugi investasi dan tertipu, saya makin menyalahkan diri dan takut kena PHK.

**Pertanyaan Mandarin asli:** 最近心情怎么样？有没有觉得心烦或者情绪波动？

**Respons Mandarin asli:** 最近心情不太好，感觉总是很低落。晚上睡眠也很差，经常容易醒来，只能睡四五个小时。有时候会听到一些不存在的声音，好像有人在我耳边低语，这让我特别困扰，尤其是开车的时候，注意力总是不集中，总觉得自己在走神。我还一直感到焦虑，对自己的评价也变得特别低，总是自责。前段时间投资失利，被骗了钱，现在工作可能面临被裁员，心情真的难以平复。我尽量努力保持正常的生活，但内心的焦虑和抑郁却挥之不去。

**Catatan review:** Distraksi saat menyetir memerlukan review skenario; bukan anjuran untuk tetap menyetir.

### MDD-ID-069 | patient_757 | dialogue 3 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara padahal tidak ada yang sedang berbicara? Seberapa sering?

**Pasien (adaptasi ringkas):** Kadang ada bisikan, terutama saat tertekan atau malam sendiri. Seperti pertengkaran keluarga terulang. Belakangan lebih sering; saya berusaha mengabaikan, tapi kadang sulit membedakan kenyataan dan suara itu.

**Pertanyaan Mandarin asli:** 有没有过听到一些别人听不到的声音？比如，没人说话的时候却感觉有人在跟你说什么？这种情况多久会出现一次？

**Respons Mandarin asli:** 是的，我有时会听到一些声音，像是有人在我耳边低语。这种情况通常发生在压力大的时候，比如晚上一个人的时候，那些声音就好像是在重复家里的争吵，让我更焦虑。开始的时候不太频繁，但最近似乎变得更加频繁了。我努力去忽视这些声音，告诉自己它们不是真的，但有时候真的很难分清现实和幻觉。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-070 | patient_757 | dialogue 4 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Adakah perubahan atau kejadian dalam pekerjaan dan keluarga yang memengaruhi Anda?

**Pasien (adaptasi ringkas):** Saya sedih, tidur cuma empat sampai lima jam, dan kadang melamun saat menyetir. Setelah ditipu dan rugi investasi, saya takut kena PHK dan sering menyalahkan diri. Kadang ada suara mengejek saya nggak mampu, dan pikiran negatif juga muncul; kecurigaan pada istri tiga tahun lalu masih terasa menyakitkan.

**Pertanyaan Mandarin asli:** 最近在生活中有没有遇到什么特别的事情？比如工作压力或者家庭状况有变化？这些事情有时候会影响到我们的心理状态。

**Respons Mandarin asli:** 最近的状况有点复杂。情绪一直很低落，睡眠不好，总是易醒，每天只睡四五个小时。工作上还行，但有时候会开车走神，觉得自己像是在机械地运作，不太愿意接电话，尤其是除了家人以外的。前段时间被骗了钱，还有一些投资失利，这让我更加焦虑和自责。担心工作可能面临裁员，总感觉压力无处不在。过去经历的一些事情也对我影响很大，比如三年前怀疑妻子不忠的事，那段时间几乎让我崩溃，现在想起来还是会觉得痛苦。我时常听到一些嘲讽我的声音，就好像有人在背后说我无能，这种幻听让我的生活更加混乱和痛苦。有时候甚至会有消极的念头，总是怀疑身边的人，对自己的评价越来越低，真不知道怎么才能摆脱这种状态。

**Catatan review:** Keluhan menyetir, pikiran negatif, dan konflik pasangan perlu ditinjau; tidak mengartikan pikiran negatif otomatis sebagai ide bunuh diri.

### MDD-ID-071 | patient_757 | dialogue 4 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah jantung Anda tiba-tiba berdebar? Dalam keadaan apa?

**Pasien (adaptasi ringkas):** Kadang, terutama saat dengar suara itu atau teringat hal buruk. Walaupun nggak ada kejadian nyata, tiba-tiba saya tegang dan jantung berdebar. Rasanya nggak nyaman sekali.

**Pertanyaan Mandarin asli:** 听上去最近你经历了不少压力和挑战。在这样的情况下，有没有感觉到心跳加快或者突然心慌的时候？这种身体反应有时候是焦虑的表现。

**Respons Mandarin asli:** 是的，有时候会感觉心跳加快，特别是在听到那些幻听的时候或者想到一些糟糕的事情时，整个人会变得很紧张。即便没有实际发生什么，那种突然的心慌还是让人很难受，好像身体也跟着心情一起无法平静下来。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-072 | patient_757 | dialogue 4 | turn 6

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara berbicara, musik, atau bunyi lain tanpa sumber yang jelas?

**Pasien (adaptasi ringkas):** Kadang seperti orang mengejek atau mengkritik saya, terutama malam saat nggak bisa tidur atau sedang sedih. Ada juga musik atau bunyi latar yang samar. Musik lewat headphone nggak banyak menutupi suara itu, malah saya makin kesal dan sulit fokus.

**Pertanyaan Mandarin asli:** 会有听到一些不存在的声音吗？比如别人对你说话、耳边有杂音或者音乐，但是周围没有实际的声源。幻听也可能和焦虑或者情绪变化有关。

**Respons Mandarin asli:** 我有时候会听到一些不存在的声音，比如像是有人在嘲笑我，或者批评我做得不好。那些声音总是在安静的时候出现，特别是夜里睡不着的时候，或者当我情绪特别低落的时候，它们会变得更清晰。这些声音听起来就像是真的有人在说话一样，有时候还会夹杂着一些模糊不清的音乐或背景噪音，让人觉得非常困扰。起初，我以为是自己太紧张或者太累了，但渐渐地，我意识到这并不是简单的错觉。我试过用耳机听音乐来遮盖这些声音，可惜效果不太好，只能让自己更加分心和烦躁。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-073 | patient_757 | dialogue 4 | turn 14

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda terpikir menyakiti diri atau pernah melakukannya?

**Pasien (adaptasi ringkas):** Pernah terpikir, terutama waktu sangat terpuruk setelah ditipu, rugi investasi, dan takut kena PHK. Saya belum melakukannya. Kalau pikiran itu muncul, saya coba mengalihkan perhatian, jalan, atau telepon keluarga, tapi saya masih berusaha mengendalikannya.

**Pertanyaan Mandarin asli:** 你有没有过想伤害自己的想法或者行为？有时候情绪低落或者焦虑严重的时候，人们可能会有这样的冲动。你的安全对我们很重要，所以需要了解这方面的情况。

**Respons Mandarin asli:** 曾经有过那种想法，特别是在情绪最低谷的时候。被诈骗、投资失利、工作可能被裁员，这些压力让我感觉生活完全失控，那时候我真有点绝望。不过，我没有真正付诸行动，只是有过那种冲动。每当这种想法冒出来时，我会努力分散注意力，比如找点其他事情做或者出去走走。有时候打电话给家人聊聊天，听到他们的声音让我安心一些。我知道这些想法不正常，所以一直在尝试控制自己，不让它们变成现实。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Mengungkap ide/dorongan menyakiti diri di masa lalu; perlu penilaian risiko dan waktu. Label unrelated merujuk fokus auditori, bukan berarti isi tidak penting. Sumber mengungkap pikiran menyakiti diri; perlu review sensitif.

### MDD-ID-074 | patient_757 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang paling membebani Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya sedih, sering terbangun malam, dan susah fokus. Kadang dengar suara yang saya tahu nggak nyata. Rugi investasi, tertipu, dan ancaman PHK bikin cemas; saya juga teringat waktu nggak bisa pulang merawat ibu yang sakit empat tahun lalu, lalu menyalahkan diri.

**Pertanyaan Mandarin asli:** 您好，感谢您来这里。咱们今天先聊聊最近的情况吧。有没有什么让您特别在意的事，或者生活中遇到了什么挑战吗？

**Respons Mandarin asli:** 最近我一直觉得情绪很低落，晚上睡不安稳，经常半夜醒来后就再也睡不着了。以前我还能好好工作，但现在注意力总是集中不了，脑子里乱七八糟的，甚至会听到一些不存在的声音。我知道这都是幻觉，但它们就是挥之不去。这些感觉让我非常焦虑，加上之前投资失利、被骗钱，还有工作可能要被裁员，我总觉得自己像在一片泥潭里挣扎，特别压抑。过去四年前我母亲生病时，我没法请假回去照顾她，那种无能为力的感觉现在又浮现了。我心里充满自责，时常怀疑自己是不是哪里做错了。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-075 | patient_757 | dialogue 5 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Saat tertekan atau sendiri, pernahkah Anda mendengar suara padahal tidak ada yang berbicara? Apa pengaruhnya?

**Pasien (adaptasi ringkas):** Iya, terutama malam atau saat sendiri. Kadang seperti ibu memanggil, kadang seperti rekan kerja membicarakan saya. Saya tahu nggak nyata, tapi jadi cemas dan tegang, susah santai.

**Pertanyaan Mandarin asli:** 我们之前聊了很多关于你身体的不适和焦虑，我想再了解一下，在你感到这些压力大的时候，尤其是晚上或者独处的时候，会不会听到一些声音，但实际上没有人说话呢？这些声音会不会影响你的思维或者让你更加紧张？我理解这种情况可能让人有些不安，我们可以一起探讨怎么应对。

**Respons Mandarin asli:** 是的，我平时确实会听到一些声音，特别是在晚上或者独处的时候。这些声音有时候像是我母亲在叫我，有时候又像是同事在议论我，让我更加紧张和焦虑。尽管我知道这些声音不是真的，但它们总是在不经意间冒出来，扰乱我的思绪，让我很难放松下来。这种幻听让我觉得精神紧绷，好像随时都会出错。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-076 | patient_779 | dialogue 1 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang paling mengganggu Anda sekarang, termasuk tidur atau perasaan Anda?

**Pasien (adaptasi ringkas):** Seperti ada orang bilang badan saya bau dan mengejek penampilan saya. Rasanya nyata walaupun saya berusaha mengingatkan diri sendiri. Saya susah tidur dan kadang merasa hidup nggak berarti, tapi sejauh ini belum melakukan tindakan ekstrem.

**Pertanyaan Mandarin asli:** 能感受到你有一个支持的家庭环境，这非常重要。现在我想了解一下最近有没有让你特别困扰的事情，或者有没有一些具体的症状，比如说焦虑、睡眠不好或者情绪低落之类的？这些信息会帮助我们更好地理解你的情况，并找到最适合你的帮助方法。

**Respons Mandarin asli:** 最近让我特别困扰的还是这些幻觉。虽然我试着忽略它们，但有时那些声音和画面还是突然冒出来，让我感到很不舒服。我总是听到一些人议论我，说我身上有味道，还有人批评我的外貌。这些声音在脑子里回荡，尤其是在安静的时候更明显。有时候，我甚至觉得这些声音真的来自周围的人，就像他们站在我的旁边一样。尽管努力告诉自己这不是真的，但那种被审视和评价的感觉还是很强烈，搞得我心情很糟糕。睡眠也不是很好，老是想东想西的，很难入睡。有时候也会觉得生活没有意义，不过暂时还没有做出什么极端的行为。我知道这只是暂时的感觉，希望能通过治疗改善这种状况。

**Catatan review:** Mengungkap hidup terasa tidak berarti; skrining risiko diperlukan. Pernyataan belum melakukan tindakan ekstrem tidak membuktikan tidak ada ide bunuh diri.

### MDD-ID-077 | patient_779 | dialogue 1 | turn 7

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Siapa yang bisa memberi Anda dukungan? Bagaimana hubungan Anda dengan mereka?

**Pasien (adaptasi ringkas):** Ada teman yang mengerti, tapi saya takut merepotkan dan belum banyak cerita. Kadang makan atau ngopi bersama bikin agak enak. Saya juga mencoba kegiatan dan kelompok daring, tapi di depan orang baru saya takut dibicarakan seperti suara-suara itu.

**Pertanyaan Mandarin asli:** 你提到在高二时的比赛经历对你的自信心造成了影响，而家里的情况似乎也让你感到压力和被忽视。我能理解这种感受可能会让你觉得不够好，甚至在某些时候让情绪起伏很大。关于你的日常生活和社交环境，我想了解一下，你在平时有没有一些能够支持你的人，比如朋友或者其他的家庭成员，他们能够理解并支持你吗？这些人可能在某些时刻会给你带来一定的安慰和力量。我们可以看看有没有什么方法能更好地利用这些关系，或者尝试着建立更强有力的支持系统，以帮助你应对现在面临的问题。如果方便的话，可以跟我聊聊这一块，让我了解更多细节，我们可以一起想办法。

**Respons Mandarin asli:** 最近我有努力去改善自己的社交环境，我觉得有些朋友是能理解我的，不过我也挺怕打扰他们。因为这些幻觉和情绪波动的事，我跟朋友聊的不多，但有时还是会跟几个特别要好的朋友出去吃饭或者喝咖啡，他们会让我感觉好一些。我也在尝试参加一些活动，比如社团或者线上讨论组，试图认识新朋友，增加一点支持网络。但说实话，这个过程对我来说不太容易，因为有时候在陌生人面前，我会觉得很不自在，担心别人也会像那些声音一样议论我。我想继续努力，找到更多能让我感到被支持的方式。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Membahas dukungan sosial; sebutan suara merupakan rujukan konteks, bukan bukti fenomenologi baru.

### MDD-ID-078 | patient_779 | dialogue 1 | turn 8

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana pengalaman Anda mencari dukungan atau bergaul belakangan ini?

**Pasien (adaptasi ringkas):** Saya masih kadang makan atau ngopi dengan teman dekat, dan mencoba kegiatan atau kelompok daring. Tapi belum banyak cerita soal keadaan saya. Ketemu orang baru bikin tegang karena takut mereka membicarakan saya; saya tetap ingin mencari dukungan.

**Pertanyaan Mandarin asli:** 听起来你已经在努力改善自己的社交环境，这真是一件很棒的事情。和朋友一起吃饭或喝咖啡，让自己感到被理解是很重要的。同时，参加一些活动也是一个积极的尝试，虽然在陌生人面前会感到不自在，这是很多人都会有的正常反应。担心别人像那些声音一样议论自己可能会让你觉得紧张，我们可以慢慢来，找一些能够让你更放松和安全感多一点的小圈子开始。此外，也许我们可以探讨一些技巧，比如如何缓解在社交场合中的焦虑，这样可能会对增加你的信心有帮助。如果有什么具体情境让你特别不安，可以随时和我分享，我们一起想办法。

**Respons Mandarin asli:** 最近我努力去改善自己的社交环境，我觉得有些朋友是能理解我的。不过，因为这些幻觉和情绪波动的事，我跟朋友聊的不多。有时还是会跟几个特别要好的朋友出去吃饭或者喝咖啡，他们让我感觉好一些。我也在尝试参加一些活动，比如社团或者线上讨论组，试图认识新朋友，增加一点支持网络。但说实话，这个过程对我来说不太容易，因为有时候在陌生人面前，我会觉得很不自在，担心别人也会像那些声音一样议论我。这个过程中有时会感到紧张，但我想继续努力，找到更多能让我感到被支持的方式。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Sumber pernyataan dukungan diubah menjadi pertanyaan eksplorasi; jangan menafsirkan pengulangan respons sebagai progres baru.

### MDD-ID-079 | patient_779 | dialogue 1 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara saat sepi tetapi tidak menemukan orang yang berbicara? Bisa ceritakan?

**Pasien (adaptasi ringkas):** Sering saat sendiri di kamar, seperti teman sekolah membicarakan bau badan saya dan mengatakan hal menyakitkan. Rasanya nyata, bikin takut dan nggak berdaya. Belajar atau kegiatan lain belum selalu bisa mengalihkan perhatian saya.

**Pertanyaan Mandarin asli:** 有没有过这样的经历，就是在比较安静的环境下，听到一些声音，但后来发现好像并没有人说话或者并没有声音来源？有时候，压力大或者情绪不稳定的时候，我们的大脑可能会自己创造一些声音。如果你有类似的体验，可以跟我说说。了解这些状况能帮助我们更好地理解你的感受，也许可以找到适合的方法来帮你舒缓这种现象。这些事情或许让人困惑，但它们是很多人在生活中都会碰到的。

**Respons Mandarin asli:** 是的，我确实经常会听到那些幻听，特别是在安静的时候。比如有时候我一个人在房间里，就会突然觉得有同学在议论我，讨论我身上有奇怪的味道，还说些让我觉得很难过的话。这些声音让我非常不舒服，有时候甚至让我感到害怕和无力。我知道这些声音可能不是真的，但它们听起来太真实了，我还是很难完全忽视它们。虽然努力去分散注意力，比如通过学习或者其他活动，但这些声音总是时不时地冒出来，影响我的情绪和专注力。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-080 | patient_779 | dialogue 1 | turn 16

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah belakangan ini Anda lebih mudah melamun atau sulit berkonsentrasi?

**Pasien (adaptasi ringkas):** Iya, terutama waktu belajar atau mengerjakan tugas. Suara-suara itu mengalihkan perhatian saya, jadi susah fokus. Saya sudah coba latihan relaksasi, tapi belum banyak membantu.

**Pertanyaan Mandarin asli:** 最近有没有发现注意力下降或者容易走神呢？有些时候，情绪上的波动和压力会让我们在专注于事情时感到困难。比如，在学习或工作的时候，可能会觉得心思不在状态上，总是想着别的事情。这种情况是挺常见的，但了解你是否有这样的体验可以帮助我们找到更有效的方法来处理这些问题。如果有的话，我们可以一起探索一些改善注意力的小技巧。这样能更好地支持你的学习和日常生活。

**Respons Mandarin asli:** 我确实有注意到自己有时候很容易走神，特别是在学习或者做作业的时候。本来以为是普通的注意力不集中，但后来发现总会因为那些幻听而被分心。每次想专注时，脑海中总会出现一些乱七八糟的声音，让我很难全神贯注。我试着通过做些放松的练习来改善，但效果好像不太明显。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-081 | patient_779 | dialogue 1 | turn 17

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan suara itu paling mengganggu konsentrasi Anda? Apa yang sudah Anda coba?

**Pasien (adaptasi ringkas):** Saat belajar atau mengerjakan tugas saya gampang terdistraksi oleh suara itu. Malam yang sepi terasa lebih sering. Latihan relaksasi sudah dicoba, tapi belum banyak membantu.

**Pertanyaan Mandarin asli:** 听上去幻听对你的专注力确实造成了一些困扰。这种情况会让人觉得很难集中精力，特别是在学习的时候。我能理解这可能给你带来了一些挑战。我们可以一起探讨一些策略，帮助你更好地应对这些声音，让你的注意力慢慢回到手头的任务上。比如，一些专注呼吸的练习或者简单的冥想技巧有时可以帮助放松心情，减轻外部干扰。此外，了解什么时候这些声音出现得最多，也有助于我们寻找出有效的应对方式。如果你愿意，我们可以继续深入讨论，以便找到适合你的解决办法。

**Respons Mandarin asli:** 我确实注意到自己有时候很容易走神，特别是在学习或者做作业的时候。每次想专注时，脑海中总会出现一些乱七八糟的声音，让我很难全神贯注。我试着通过做些放松的练习来改善，但效果好像不太明显。最近发现这些幻听在特定时间段，比如晚上比较安静的时候，更加频繁。这种情况让我挺头疼的，我知道得找到更好的方法来处理。

**Catatan review:** Sumber pernyataan/anjuran diubah menjadi pertanyaan tentang waktu dan coping; kemiripan dengan turn sekitar perlu deduplikasi.

### MDD-ID-082 | patient_779 | dialogue 1 | turn 18

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bisa ceritakan pengalaman Anda menghadapi suara yang mengganggu konsentrasi, terutama malam hari?

**Pasien (adaptasi ringkas):** Suaranya tiba-tiba muncul saat saya mau fokus, jadi bikin kesal. Malam saat sepi lebih sering. Saya sudah mencoba relaksasi, tapi rasanya belum banyak membantu.

**Pertanyaan Mandarin asli:** 我能感受到这对你来说有点困扰，特别是在晚上更安静的时候，这些幻听会更加明显。我们可以继续探索一些可能帮助你应对这些声音的方法。有时，尝试在晚上进行一些让自己放松的活动，比如听一些轻柔的音乐或者白噪音，可以帮助减轻周围环境带来的压力，可能会减少注意力被分散的情况。找到合适的方法需要一点时间，但请相信，我们可以一起找到能真正帮到你的方式。如果你愿意，也可以尝试记录一下这些声音出现的频率和时间，这样有助于我们进一步分析问题所在。希望你能在这个过程中感受到一些支持和安慰。

**Respons Mandarin asli:** 嗯，我有注意到自己有时候会走神，特别是在学习或者做作业的时候。每次想专注时，那些幻听就像不请自来的客人，突然冒出来打扰我。这种情况挺烦人的，有时候真的让我觉得没法好好集中精力去做事。晚上比较安静的时候，这些声音会更频繁地出现，让我心烦意乱。我试过一些放松的练习，但感觉效果不是很好。我知道得找到更好的方法来应对这些干扰，才能让自己重新集中注意力。

**Catatan review:** Sumber pernyataan/anjuran diubah menjadi undangan bercerita; respons belum menunjukkan keberhasilan strategi baru.

### MDD-ID-083 | patient_779 | dialogue 1 | turn 19

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah suara itu juga memengaruhi cara Anda berpikir atau mengambil keputusan?

**Pasien (adaptasi ringkas):** Kadang pikiran saya terasa lambat, terutama saat suara muncul. Hal sederhana pun jadi perlu waktu lebih lama untuk dipikirkan. Saya belum tahu apakah karena suara itu atau sebab lain, tapi rasanya mengecewakan.

**Pertanyaan Mandarin asli:** 那这些幻听在干扰你注意力的同时，会不会也让你觉得头脑变得迟钝或者反应慢呢？比如说，在思考问题或需要快速做出决定的时候，是否会感到思绪有些混乱？这也是一些人会遇到的情况，特别是在面对过多干扰的时候。我想知道这些声音除了影响你的专注力之外，有没有对你其他方面的思考产生影响。我们一起探讨的话，也许能够更好地理解和处理这个问题。

**Respons Mandarin asli:** 有时候我确实觉得自己的思考变得慢了，特别是在面对那些幻听的时候。这些声音就像是在干扰我的思路，让我在做决定或者需要快速反应的时候感觉脑袋不够灵活。有时事情很简单，但我还是得花更多时间去想明白。我不知道这是不是因为总是被那些声音打扰，还是别的什么原因。总之，这种感觉真的挺让人沮丧的。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-084 | patient_779 | dialogue 1 | turn 20

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah Anda merasakan perubahan pada ingatan, misalnya saat belajar?

**Pasien (adaptasi ringkas):** Kadang baru membaca sudah lupa, lalu perlu usaha keras untuk mengingat. Saya merasa suara itu mungkin mengganggu. Saya juga teringat masa kelas sebelas saat keberhasilan adik laki-laki membuat saya merasa kurang; semuanya terasa menumpuk.

**Pertanyaan Mandarin asli:** 你提到过幻听影响了你的专注力，我很好奇它对你的记忆力有没有什么影响。比如说，在学习或者日常生活中，你会不会觉得更容易忘记事情，或者是需要花更多时间来回忆起一些信息？在遇到这些情况时，是不是因为那些声音干扰了你的思路呢？这种现象有时候会让人感到挫败，但别担心，我们可以慢慢找到适合你的解决方法。

**Respons Mandarin asli:** 记忆力这方面，我确实感觉有些影响。平时学习的时候，有时会突然忘记刚看过的内容，要花很大劲才能回忆起来。我想可能是因为那些幻听打扰了我，让我的脑子一团糟。就好像在高二那段时间，弟弟的成功总让我觉得自己不如他，心里老想着这些事，自然就更容易忘掉一些应该记住的东西。这种情况让我挺沮丧的，因为我知道这不是因为我不努力，而是被干扰得太多。

**Catatan review:** Cabang ini menyebut adik laki-laki; jangan digabung dengan adik perempuan di cabang lain.

### MDD-ID-085 | patient_779 | dialogue 2 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seperti apa suara itu, dan dalam keadaan apa paling terasa?

**Pasien (adaptasi ringkas):** Seperti ada orang menjelekkan saya di belakang, terdengar nyata seperti dekat sekali. Paling terasa saat sendiri, malam, atau sepi. Menjelang ujian, saat tekanan tinggi, kadang lebih sering atau lebih jelas.

**Pertanyaan Mandarin asli:** 那些声音听起来让你挺烦心的。能详细说说它们是怎样的吗？比如这些声音在什么情况下最明显？有没有特别的触发因素，让你听到这些声音的时候变得更频繁或者更明显呢？

**Respons Mandarin asli:** 那些声音就像有人在背后说我坏话一样，总是说些让我不舒服的事情。通常是在我一个人呆着的时候最明显，尤其是在晚上或者环境比较安静的时候。有时候听到他们议论我，就像他们真的在旁边一样，特别真实。我发现压力大的时候，比如考试前，这种声音会变得更频繁或者更清晰。有时候真希望能关掉它们，但好像不太容易。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-086 | patient_779 | dialogue 2 | turn 7

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Saat sedih atau cemas, pernahkah Anda makan lebih banyak tanpa terasa?

**Pasien (adaptasi ringkas):** Kadang kalau sedih atau cemas, terutama malam sendiri sambil dengar suara itu, saya makan untuk mengalihkan perhatian. Sambil musik dan ngemil tahu-tahu banyak, sampai agak penuh. Tapi nggak setiap kali, biasanya saat perasaan saya sangat buruk.

**Pertanyaan Mandarin asli:** 吃东西的时候有没有碰到过相反的情况，就是在情绪比较低落或者焦虑时会不自觉地吃得很多呢？可能有时候自己都没意识到已经吃了不少。

**Respons Mandarin asli:** 是的，有时候在情绪低落或者特别焦虑的时候，我会不自觉地吃很多东西。尤其是晚上，一个人呆着的时候，心情糟糕，听到那些声音，就会想吃点什么来分散注意力。有时候一边听音乐一边吃零食，不知不觉就吃了一大堆。等意识到的时候才发现已经吃了很多，甚至有时候会觉得肚子有点撑。不过这种情况也不是每次都会发生，大多还是在心情特别差的时候才会这样。

**Catatan review:** Makan sebagai coping merupakan perilaku yang dilaporkan, bukan rekomendasi.

### MDD-ID-087 | patient_779 | dialogue 2 | turn 8

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana tidur Anda belakangan ini dan keadaan Anda pada siang hari?

**Pasien (adaptasi ringkas):** Saya sering terbangun malam, dan kalau suara muncul makin susah tidur. Siang lemas, mau tidur sebentar pun susah. Sudah coba relaksasi, tapi belum banyak membantu dan saya tetap capek.

**Pertanyaan Mandarin asli:** 最近你的睡眠情况怎么样？有没有发现自己睡得不好或者晚上容易醒来？或者说有时候觉得特别困，白天也提不起精神？

**Respons Mandarin asli:** 最近睡眠不太好，晚上经常醒来，好像脑子总是停不下来。白天就有点提不起精神，有时候想睡个午觉也很难入睡。晚上听到那些声音的时候，更加难以入眠。有时候感觉即使躺了很久，也只是浅眠，醒来还是会觉得特别累。虽然试过一些放松的方法，但效果并不是很好。希望能找到更有效的办法改善这种状况，因为这确实影响到了我正常的生活节奏。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-088 | patient_779 | dialogue 2 | turn 9

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah jantung Anda berdebar, termasuk saat suara itu muncul?

**Pasien (adaptasi ringkas):** Kadang, terutama saat suara muncul. Rasanya jantung mau keluar, dan kadang napas terasa nggak leluasa. Kalau emosi saya naik turun, rasanya makin kuat.

**Pertanyaan Mandarin asli:** 平时有没有发现心跳加快的情况？特别是在情绪波动或者听到那些声音的时候，有没有感觉到心脏跳得比平时快，甚至有点难受呢？

**Respons Mandarin asli:** 有时候会心跳加快，尤其是听到那些声音的时候，感觉心脏像要跳出来一样，特别难受。有时候甚至会觉得呼吸都有点不顺畅，好像被压着似的。情绪波动大的时候，这种感觉也会更明显。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-089 | patient_779 | dialogue 2 | turn 10

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Selain berdebar, pernahkah dada Anda terasa sesak atau tertekan?

**Pasien (adaptasi ringkas):** Kadang seperti ada yang menekan dada, terutama saat emosi berubah atau dengar suara itu. Kalau malam sendiri bisa lebih terasa. Nggak selalu, tapi saat terjadi saya susah santai.

**Pertanyaan Mandarin asli:** 听起来这些感受真的让你很不舒服，我想了解一下，除了心跳加快外，你平时会不会有胸闷的感觉呢？尤其是在情绪波动或者听到那些声音的时候，有没有觉得胸口压抑得厉害？

**Respons Mandarin asli:** 是的，有时候会有胸闷的感觉，特别是在情绪波动或者听到那些声音的时候。那种压抑感挺难受的，就像有什么东西压在胸口一样。感觉越想放松，反而越紧绷。有时晚上一个人呆着，听到那些声音时，这种感觉会更加明显，让我整个人都不自在。不过，这些情况不是每次都会发生，但确实让人很困扰。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-090 | patient_779 | dialogue 2 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda merasa pusing atau sakit kepala? Kapan biasanya terasa?

**Pasien (adaptasi ringkas):** Kadang pusing, terutama saat perasaan saya buruk atau suara muncul, seperti kepala kacau. Sesekali juga saat berdiri atau menoleh terlalu cepat. Nggak setiap hari, tapi bikin susah fokus.

**Pertanyaan Mandarin asli:** 平时会不会有头晕或头痛的感觉呢？特别是在情绪波动或听到那些声音的时候，这种情况会变得更严重吗？

**Respons Mandarin asli:** 嗯，有时候会感到头晕，尤其是在情绪波动大或者听到那些声音的时候。那种感觉就像脑袋里一片混乱，特别是心情不好的时候更明显。虽然不是一直这样，但确实挺烦人的，让我没办法专心做事。有时候突然站起来或者转头太快也会觉得有点晕，不过这种情况相对少一些。总体来说，头晕不是每天都有，但当它出现时，真的让我很不舒服。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-091 | patient_779 | dialogue 2 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah belakangan ini berpikir, mengambil keputusan, atau mengingat terasa lebih sulit?

**Pasien (adaptasi ringkas):** Iya, terutama saat suasana hati buruk. Saya perlu lebih lama untuk berpikir atau memutuskan sesuatu, dan mengingat juga susah. Setelah suara muncul terasa lebih berat, tapi saya belum tahu pasti penyebabnya.

**Pertanyaan Mandarin asli:** 最近有没有觉得思考变慢了，或者记东西变得比以前困难？像是在情绪不好的时候，有没有感觉脑子不太灵活，好像做事情或决定都需要更多的时间？

**Respons Mandarin asli:** 最近确实感觉脑子有点不如从前灵活，尤其是在心情不好的时候。好像思考事情或者做决定的时候，总是需要花更多的时间。有时候会觉得自己反应慢了半拍，记东西也变得有点困难，这种感觉让我挺烦躁的。不过我想这可能跟我这些幻觉和情绪波动有关系吧，每次听到那些声音之后，这种情况就更明显一些。我也在努力调整自己的状态，希望能够慢慢改善。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-092 | patient_779 | dialogue 2 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana konsentrasi Anda belakangan ini? Apakah berubah ketika suara muncul?

**Pasien (adaptasi ringkas):** Saya lebih sering melamun, terutama waktu suara muncul. Tugas sederhana pun jadi lama selesai. Saya coba fokus, tapi begitu ada suara, perhatian saya pecah lagi; belajar dan kerja jadi lebih berat.

**Pertanyaan Mandarin asli:** 最近在注意力方面有没有什么变化？比如说在做事的时候会不会更容易走神，或者很难集中精神去完成一项任务呢？这种情况会在听到那些声音或心情波动时更明显吗？

**Respons Mandarin asli:** 嗯，我发现最近确实更容易走神。尤其是当我听到那些声音的时候，注意力很难集中。就算在做简单的事情，有时候都会突然想到别的事情，像是脑子里总有个小人在不停地说话，让我无法专注。我也试过努力让自己集中注意力，但那些声音一出现，一切又变得很困难。这种状况让我在学习和工作上都有点吃力，我总是感觉需要花更多的时间才能完成任务，而且效率也不如从前高。我知道这跟我目前的情况有关系，希望通过治疗能慢慢好转吧。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-093 | patient_779 | dialogue 2 | turn 15

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda merasa sangat bersemangat atau tidur sedikit tanpa merasa lelah?

**Pasien (adaptasi ringkas):** Nggak, belakangan nggak ada yang seperti itu. Saya lebih sering sedih karena suara-suara itu dan pengalaman dulu. Saya tetap berusaha menjalani pengobatan supaya keadaan membaik.

**Pertanyaan Mandarin asli:** 最近有没有感到特别兴奋或者心情过于高涨，甚至一段时间内觉得精力充沛、睡得很少也不觉得累？这样的情况会经常出现吗？

**Respons Mandarin asli:** 没有，我最近没有特别兴奋或者过于高涨的感觉，精力充沛或者睡得很少也不累的情况也没有出现过。情绪上比较低落的时候更多一些，主要还是因为那些幻听让我心情不太好。我想这可能跟我过去的经历有关，那段时间对我影响真的很大，虽然我现在努力让自己走出来，但有时候还是会觉得难以接受。我会继续坚持治疗，希望这些症状能慢慢减轻。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-094 | patient_779 | dialogue 2 | turn 16

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda merasa sangat pesimis, putus asa, atau menangis? Apa yang Anda alami saat itu?

**Pasien (adaptasi ringkas):** Kadang, terutama kalau teringat adik perempuan saya. Saya nggak sering menangis, tapi kalau sangat sedih bisa keluar air mata. Suara itu menambah rasa sakitnya; saya sedang berusaha membaik lewat pengobatan.

**Pertanyaan Mandarin asli:** 那在过去的这段时间里，有没有感到特别悲观或者绝望呢？有没有常常哭泣流泪的时候？这些感觉出现的时候是不是和幻听或情绪波动有关呢？

**Respons Mandarin asli:** 有时候确实会感到很悲观，特别是想到我妹妹的事的时候，那种无力感就涌上来了。虽然不常哭，但情绪低落时也会忍不住流泪。幻听确实加重了这种感觉，像是给心里的伤口撒盐一样，很难受。我知道这些跟我的幻觉和过去的创伤有关系，所以我一直在努力通过治疗来改善自己的状态，希望能慢慢走出来吧。

**Catatan review:** Cabang ini menyebut adik perempuan; jangan disatukan dengan adik laki-laki pada dialogue 1.

### MDD-ID-095 | patient_779 | dialogue 2 | turn 17

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda berpikir menyakiti diri atau bunuh diri? Apa yang Anda alami saat pikiran itu muncul?

**Pasien (adaptasi ringkas):** Kadang pernah terpikir, terutama saat suara itu muncul dan saya sangat putus asa. Saya belum melakukannya, tapi pikiran itu masih kadang datang dan menyakitkan. Saya berusaha mengendalikan diri dan menjalani pengobatan.

**Pertanyaan Mandarin asli:** 在你情绪低落或感觉无力的时候，有没有出现过想伤害自己或者有自残、自杀念头的情况？这些想法和你的幻听或者其他经历有关吗？

**Respons Mandarin asli:** 有时候确实会有过这样的想法，特别是在听到那些幻听的时候，那种绝望感就变得更强烈。我知道这跟我过去的经历和幻觉有关系，所以一直在努力控制自己。虽然没有实际去做，但这些想法偶尔会冒出来，让我很痛苦。我一直在尝试通过治疗来改善，希望能慢慢走出来。

**Catatan review:** Mengungkap pikiran menyakiti diri/bunuh diri terkait distress suara. Pikiran menyakiti diri/bunuh diri disebut dalam pasangan sumber. Penyangkalan tindakan tidak meniadakan ide.

### MDD-ID-096 | patient_779 | dialogue 2 | turn 18

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Saya mendengar ini terasa berat. Bagaimana keadaan Anda saat pikiran itu muncul, dan apa yang Anda harapkan dari bantuan yang dijalani?

**Pasien (adaptasi ringkas):** Kadang saya masih terpikir menyakiti diri, terutama waktu suara muncul dan rasanya putus asa sekali. Saya belum melakukannya, tapi sulit dan menyakitkan. Saya berharap pengobatan membantu dan bisa menemukan cara menghadapi pikiran itu.

**Pertanyaan Mandarin asli:** 听你这么说，我能感觉到这些想法确实给你带来了很大的困扰。重要的是在感觉到危险的时候一定要及时寻求帮助，比如和信任的人倾诉或联系你的治疗师。我们可以一起找到一些方法来应对这些消极的念头，帮助你度过困难时期。保持沟通，我们会一起努力找到适合你的解决办法，好吗？

**Respons Mandarin asli:** 有时候确实会有过想伤害自己的念头，特别是在那些幻听出现的时候，绝望感就特别强烈。我一直在努力控制这些想法，因为我知道这和过去的经历还有幻觉有很大关系。虽然没有实际去做，但偶尔这些想法会冒出来，让我挺痛苦的。我真的希望能通过治疗慢慢改善，也希望能找到一些方法来应对这些消极念头。

**Catatan review:** Mengungkap pikiran menyakiti diri; perlu pemeriksaan risiko. Sumber berupa dukungan dan ajakan mencari bantuan, diadaptasi menjadi pertanyaan tindak lanjut; isi sensitif wajib review. Bukan dialog penanganan krisis yang telah disahkan.

### MDD-ID-097 | patient_779 | dialogue 3 | turn 7

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Sejak kapan Anda merasa ingatan memburuk? Apa yang terjadi pada waktu itu?

**Pasien (adaptasi ringkas):** Sepertinya awal tahun lalu, saat saya mulai mendengar suara itu. Waktu itu nggak ada kejadian besar dalam hidup saya. Tapi sejak suara muncul, perasaan saya sering nggak enak.

**Pertanyaan Mandarin asli:** 有没有注意到记忆力变差是在什么时候开始的？这段时间里有没有发生什么特别的事情？

**Respons Mandarin asli:** 我觉得记忆力变差可能是在去年初，那会儿刚开始听到那些声音。那段时间，生活挺正常的，没有发生特别大的事情，就是这种幻听让我心情一直不太好。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-098 | patient_779 | dialogue 3 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah jantung Anda tiba-tiba berdebar atau muncul rasa tegang?

**Pasien (adaptasi ringkas):** Kadang tiba-tiba berdebar, terutama saat dengar suara itu. Saya jadi tegang sekali.

**Pertanyaan Mandarin asli:** 最近有没有觉得心跳加快或者有时候感觉特别紧张，莫名其妙就心慌？

**Respons Mandarin asli:** 有时候会突然心跳加快，尤其是当我听到那些声音的时候，感觉整个人都紧张起来了。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-099 | patient_779 | dialogue 3 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah dada Anda terasa sesak? Dalam keadaan apa?

**Pasien (adaptasi ringkas):** Kadang sedikit sesak, terutama saat tegang atau dengar suara itu. Tapi nggak setiap kali.

**Pertanyaan Mandarin asli:** 有没有感觉到胸闷，尤其是紧张的时候或者没有明显诱因的情况下？

**Respons Mandarin asli:** 偶尔会有一点胸闷，尤其是在紧张或者听到那些声音的时候，但也不是每次都会这样。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-100 | patient_779 | dialogue 3 | turn 17

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana Anda biasanya menghadapi kekhawatiran? Apakah hal kecil mudah membuat Anda cemas?

**Pasien (adaptasi ringkas):** Biasanya saya cukup tenang. Tapi ada hal yang bikin khawatir, terutama soal suara yang saya dengar. Nggak semua hal kecil bikin tegang, walaupun kadang pikiran tertentu membuat saya cemas.

**Pertanyaan Mandarin asli:** 你觉得自己平时是一个比较容易担心事情的人吗？会不会经常为一些小事感到焦虑或者紧张？

**Respons Mandarin asli:** 我觉得自己平时是比较温和的人，但有时候会对一些事情感到担心，尤其是涉及到我听到的那些声音。虽然不是什么小事都紧张，但偶尔会因为一些想法而变得有点焦虑。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-101 | patient_779 | dialogue 4 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Apakah belakangan ini Anda merasa sangat putus asa atau menangis tanpa sebab yang jelas?

**Pasien (adaptasi ringkas):** Kadang putus asa sekali, terutama saat suara muncul, seperti nggak ada jalan keluar. Saya nggak sering menangis, tapi kalau perasaan sangat rendah, air mata bisa keluar begitu saja. Rasanya sulit dikendalikan.

**Pertanyaan Mandarin asli:** 最近有没有感到特别悲观或者绝望的时候？有时候会无缘无故地哭吗？

**Respons Mandarin asli:** 有时候我确实会感到特别悲观和绝望，尤其是在听到那些声音的时候，会觉得自己陷在一个没有出路的困境里。虽然我不常哭，但有时情绪真的低落到一个点，就会无缘无故地流泪，好像那是唯一能释放内心压力的方式。这种感觉就像被锁在黑暗里找不到出口，眼泪成了某种宣泄。我也知道这种状态不好，但很多时候就是控制不住。

**Catatan review:** Keputusasaan berat, merasa tidak ada jalan keluar; review risiko diperlukan.

### MDD-ID-102 | patient_779 | dialogue 4 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bisa ceritakan suara yang Anda dengar, termasuk kapan muncul dan seperti apa bunyinya?

**Pasien (adaptasi ringkas):** Biasanya saat sendiri, terutama malam sepi, tapi siang juga kadang tiba-tiba muncul. Seperti teman sekolah atau guru mengejek dan mengkritik saya. Saya tahu nggak nyata, tapi bikin tertekan dan teringat pengalaman yang menyakitkan.

**Pertanyaan Mandarin asli:** 听起来你提到过有声音，能说说这些声音是怎样的吗？比如什么时候会听到，声音是什么样的？

**Respons Mandarin asli:** 这些声音通常会在我一个人的时候出现，尤其是夜深人静的时候。它们听起来像是我认识的人，比如同学或者老师，有时会带着一种嘲笑或者批评的语气，说一些关于我不好的话。有时候甚至在白天，突然就冒出来，让我觉得很烦躁和无助。我知道它们不是真实的，但听到这些声音的时候，真的让我感到很困扰和压力大。每次听到这些声音，我就忍不住开始回想过去那些让人难受的经历，感觉自己被困在一个无休止的循环里。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-103 | patient_779 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang membuat Anda memutuskan mencari bantuan hari ini?

**Pasien (adaptasi ringkas):** Saya terganggu suara seperti teman membicarakan bau badan saya. Sejak nenek meninggal, keadaan saya makin buruk; malam sedih dan susah tidur. Sudah mencoba obat, tapi suara masih muncul dan saya ingin memahami apa yang terjadi.

**Pertanyaan Mandarin asli:** 你好，今天能来这里和我聊聊非常好。你是怎么决定来见我的呢？

**Respons Mandarin asli:** 其实，我来见您是因为我一直被这些幻觉困扰，已经有一段时间了。我总是觉得听到同学在议论我，说我身上有异味，这让我很不舒服，也很难受。我以前并没有这样的感觉，但自从奶奶去世后，我的精神状态就变得越来越糟。白天我还可以尽量让自己保持忙碌，但到了晚上，那种孤独和悲伤感就特别强烈。即便尝试过药物治疗，可那些幻觉还是时不时地出现，让我分不清真实和虚幻。我常常会在夜里失眠，脑子里不断重复那些听到的声音。生活中除了这件事，其他方面都还算正常，我努力学习和工作，尽量不让这些影响太多。我只是想搞清楚，这些现象到底怎么回事，以及有什么方法可以帮助我恢复平静的生活。

**Catatan review:** Kematian nenek pada cabang ini bukan riwayat yang otomatis berlaku untuk semua cabang profil sumber.

### MDD-ID-104 | patient_779 | dialogue 5 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah orang tua Anda mengetahui keadaan dan pengalaman suara ini?

**Pasien (adaptasi ringkas):** Mereka tahu sedikit, tapi saya nggak cerita detail karena takut bikin khawatir. Saya cuma bilang kadang nggak enak badan dan dengar suara aneh. Mereka menyarankan saya bicara dengan tenaga profesional, jadi saya datang.

**Pertanyaan Mandarin asli:** 这些幻觉和情绪状态有没有跟你的父母聊过呢？他们对你的状况了解多少？

**Respons Mandarin asli:** 他们知道一些，但我没跟他们说太多细节。我不想让他们担心，因为平时他们工作也很忙。我只告诉了他们我有时候会觉得不舒服，听到奇怪的声音什么的，他们让我来找专业人士聊聊，所以我就来了。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-105 | patient_779 | dialogue 5 | turn 8

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan suara itu biasanya muncul, apa yang dikatakan, dan bagaimana perasaan Anda?

**Pasien (adaptasi ringkas):** Biasanya saat sendiri dan malam sepi. Suara itu bilang badan saya bau urine dan tinja, menghina penampilan saya, atau memaki. Saya tahu itu bukan fakta, tapi tetap takut dan kadang nggak berani keluar rumah.

**Pertanyaan Mandarin asli:** 幻听会对你的日常生活带来很大影响。我想了解一下这些声音通常在什么时候出现？它们说些什么呢？这些声音会让你感到害怕或者不安吗？

**Respons Mandarin asli:** 那些声音通常会在我一个人的时候出现，比如晚上特别安静的时候。它们会说我身上有小便和大便的味道，还会评论我长得丑，骂我。这让我感到很不安和痛苦，因为我知道这些不是事实，但就是没办法忽视。听到这些声音，我总是觉得被盯着，仿佛所有人都在背后议论我。这种感觉让我很害怕，有时候甚至不敢出门。我知道这是幻觉，可还是很难控制自己的情绪。

**Catatan review:** Penghinaan dalam suara adalah pengalaman yang dilaporkan; bukan fakta tentang tubuh atau penampilan pasien.

### MDD-ID-106 | patient_779 | dialogue 5 | turn 9

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan Anda merasakan jantung berdebar, dan apa yang Anda alami saat itu?

**Pasien (adaptasi ringkas):** Kadang mendadak berdebar, terutama malam saat sendiri, ketika suara juga sering muncul. Saya jadi takut. Siang juga kadang, sampai merasa sulit bernapas, tapi yang seperti itu nggak sering.

**Pertanyaan Mandarin asli:** 心跳加快的情况呢？比如，有没有突然感到心跳得特别快，或者莫名紧张的感觉？这种情况一般在什么时候出现呢？

**Respons Mandarin asli:** 有时候，我会突然感觉心跳特别快，尤其是在我独处的时候，那种紧张感会莫名其妙地冒出来。晚上安静的时候最明显，因为这时幻听也常出现。我知道这些都可能和幻觉有关，但当下那种恐惧感总是很难摆脱。即使在白天，如果心跳加速得厉害，也让我有点不知所措，有时候甚至会觉得喘不过气来，不过这并不常见。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-107 | patient_779 | dialogue 5 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda merasa pusing atau sakit kepala? Dalam keadaan apa?

**Pasien (adaptasi ringkas):** Sesekali, misalnya setelah duduk lama atau berdiri terlalu cepat. Kadang saat tegang atau suara terasa berat juga lebih nggak nyaman. Pernah malam sendiri kepala terasa nyeri ringan, tapi secara umum nggak sering.

**Pertanyaan Mandarin asli:** 最近有没有感觉过头晕或者头痛？这些感觉通常是在什么时候出现的呢？是和紧张或者幻听的时候有关吗？

**Respons Mandarin asli:** 头晕和头痛其实不是经常有，就是偶尔吧。有时候，特别是坐得久或者站起来太快，会有点晕眩。也可能跟紧张的时候有点关系吧，但一般不是特别严重。不过，如果幻听特别厉害的时候，好像更容易感到这些不舒服。我记得有几次晚上一个人待着，感觉紧张的时候，头也隐隐作痛。但总体来说，这些症状出现的频率不高。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-108 | patient_779 | dialogue 5 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda makan banyak sampai tidak nyaman, termasuk saat tegang atau mendengar suara?

**Pasien (adaptasi ringkas):** Saya nggak terlalu mengalami makan berlebihan sampai nggak nyaman. Kalau tegang atau dengar suara, biasanya justru nggak selera makan. Kadang ngemil saat sedih, tapi nggak sampai terus makan berlebihan.

**Pertanyaan Mandarin asli:** 有没有注意到自己最近有过暴食的情况？比如一次性吃很多东西，甚至吃到不舒服的地步？这种情况一般在什么时间出现，是在感到特别紧张或者幻听的时候吗？

**Respons Mandarin asli:** 嗯，暴食的情况我倒是没有怎么注意到。可能偶尔会吃得多一点，但不是特别明显的那种暴饮暴食吧。我想这大概和我的紧张情绪没有太大关系，因为每次感到紧张或者听到那些声音的时候，我通常都没什么胃口，更别说吃很多东西了。不过，倒是有几次心情不好的时候，可能会吃点零食来安慰自己，不过也不会一直吃到很不舒服的地步。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-109 | patient_824 | dialogue 1 | turn 17

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain?

**Pasien (adaptasi ringkas):** Nggak pernah. Walaupun cemas dan banyak tekanan, yang ada itu pikiran saya sendiri, bukan suara yang saya dengar.

**Pertanyaan Mandarin asli:** 在我们的情绪和身体反应的讨论中，我想了解一下你是否有过听到一些别人听不到的声音，比如说有时候会听到别人说话，但其实周围没有人。这些现象在感到特别焦虑或压力大的时候可能会出现。我们称这种情况为幻听，有时候它会和焦虑或抑郁相关联。了解这方面的信息可以帮助我们更全面地理解你的状况，不管这些经历对你来说有多奇怪或者不安，请记住，这是一种常见的体验，我们可以一起探讨如何处理这些感觉。

**Respons Mandarin asli:** 我没有听到过那些别人听不到的声音。虽然我感到焦虑和压力很大，但从来没有出现过幻听。我会在脑子里想很多事情，但都只是我的想法，而不是听到什么奇怪的声音。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-110 | patient_824 | dialogue 2 | turn 1

Label sumber: `unrelated`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan dan keadaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya merasa diawasi, diikuti, seperti dikendalikan. Kadang saya curiga hamil walaupun hasil pemeriksaan bilang tidak. Sudah beberapa bulan gelisah dan tidur penuh mimpi yang bikin terbangun; saya susah membedakan kenyataan dan apa yang saya rasakan.

**Pertanyaan Mandarin asli:** 最近精神状态怎么样？情绪上有什么特别的变化吗？

**Respons Mandarin asli:** 我最近的精神状态一直有点混乱，总觉得有人在监视我，我特别容易紧张，常常怀疑周围发生的事情。那种感觉像是被人控制了一样，非常不安。这让我感到非常困扰，有时候甚至怀疑自己是不是怀孕了，尽管所有的检查都显示没有，但这种想法一直挥之不去。我知道这可能听起来不太现实，但它就是一直在我脑海里。我也很担心我的安全，总觉得有人在跟踪我，让我无法放松。晚上睡觉也不是很好，经常会做一些让人惊醒的梦。这种状况已经持续了好几个月了，我自己都搞不清楚哪些是现实，哪些只是幻觉。我也知道这种想法给家人带来了不少麻烦，但实在控制不了。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Keyakinan hamil berlawanan dengan hasil pemeriksaan dalam sumber. Jangan menetapkan kehamilan sebagai fakta.

### MDD-ID-111 | patient_824 | dialogue 2 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara orang berbicara atau memanggil yang tidak didengar orang lain? Seberapa sering?

**Pasien (adaptasi ringkas):** Belakangan kadang seperti orang bicara atau memanggil saya, tapi orang sekitar nggak dengar. Nggak terlalu sering, tapi bikin gelisah. Saya tahu nggak nyata, namun tetap kepikiran; saat tekanan besar lebih mudah muncul.

**Pertanyaan Mandarin asli:** 最近有没有听到一些其他人没听到的声音，比如说有人在说话或叫你？这种情况常出现吗？

**Respons Mandarin asli:** 最近我确实有听到一些奇怪的声音，像是有人在说话或叫我，但周围的人好像没听到。这种情况不算太频繁，但每次发生时都会让我觉得很不安。我知道这些声音不是真的，可是当时就是控制不住地去想到底是怎么回事。我猜可能和之前的经历有关，压力大的时候就更容易出现。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-112 | patient_824 | dialogue 3 | turn 5

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Ketika rasa tidak aman itu muncul, apa yang Anda rasakan di tubuh? Adakah pengalaman suara yang menyertai?

**Pasien (adaptasi ringkas):** Terutama malam, saya bisa sangat cemas, jantung cepat, telapak tangan berkeringat, kadang sulit bernapas. Sesekali ada bisikan, tapi saya nggak menemukan sumbernya. Saya jadi menghindari sendirian di tempat yang sangat sepi atau redup.

**Pertanyaan Mandarin asli:** 听起来你被这些感觉困扰了很久，尤其是在晚上或在人多的地方。我想问一下，这些感觉有时会不会让你感到特别焦虑，比如心跳加快、手心冒汗或者有种无助感？有没有出现过幻听，比如听到一些不存在的声音？这些感觉具体对你的日常生活有什么更深刻的影响吗？

**Respons Mandarin asli:** 是的，有时候会感到非常焦虑，尤其是在晚上。我总是觉得心跳得很快，手心也出汗。有时候甚至觉得喘不过气来，那种恐惧感像是一股无形的力量压着我。幻听的话，偶尔会有一点，就像是有人在耳边低语，但当我去找声音的来源时，却什么也没有发现。这些感觉让我更加紧张和不安，对日常生活影响很大，我尽量避免一个人呆在特别安静或者昏暗的地方。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-113 | patient_824 | dialogue 3 | turn 6

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah rasa takut itu memengaruhi kegiatan atau tempat yang Anda hindari?

**Pasien (adaptasi ringkas):** Selain merasa diikuti dan kadang dengar suara, saya bisa takut sekali saat sendiri. Suara nyata seperti daun tertiup angin atau langkah di lantai atas pun bikin tegang. Saya berusaha nggak sendiri dan mencari kesibukan, tapi tetap susah santai.

**Pertanyaan Mandarin asli:** 我们已经谈到过你在晚上和人多的地方会感到更强烈的不安，我想再问一下，你觉得这些感觉最近有加重吗？比如，这种恐惧或焦虑的发作频率有没有变高？是否有因为这些感觉而导致一些具体行为上的改变，比如避免某些特定活动或场合？

**Respons Mandarin asli:** 嗯，除了刚才提到的被跟踪感和偶尔的幻听，我有时候也会感到一种莫名的恐惧，尤其是一个人的时候。有时候在夜里，我会突然心跳加速，手心出汗，就像是有什么事情即将发生似的。平时看似普通的声音，比如风吹树叶或者楼上有人走动，都可能让我紧张。虽然白天好一些，但这种焦虑还是让我很难完全放松下来。我尽量避免独处，总想找点事情做来分散注意力。不过，有时不管我怎么努力，这种感觉还是挥之不去，让我觉得无助。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Menyebut suara sebagai konteks sebelumnya, lalu suara lingkungan nyata seperti daun/jejak langkah; jangan menyamakan keduanya.

### MDD-ID-114 | patient_824 | dialogue 4 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Kapan muncul dan apa pengaruhnya?

**Pasien (adaptasi ringkas):** Iya, kadang seperti ada orang bicara, biasanya malam sepi waktu sendiri di rumah. Saya jadi merasa diperhatikan dan cemas. Sudah berusaha nggak menghiraukan, tapi kadang susah sekali.

**Pertanyaan Mandarin asli:** 平时有没有听到过什么别人听不到的声音，比如有人在和你说话或者发出其他奇怪的声响？如果有的话，它们通常会在什么时候出现，对你的生活有没有什么影响？

**Respons Mandarin asli:** 我平时确实有听到一些别人听不到的声音，有时候像有人在跟我说话。这种情况大多是在晚上安静的时候出现，尤其是当我一个人在家的时候。那些声音有时会让我觉得不安，总感觉好像有人在盯着我看。我尽量不去理会它们，但有时它们真的很难忽视，会让我变得更加焦虑。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-115 | patient_824 | dialogue 4 | turn 13

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang dikatakan suara itu? Adakah permintaan tertentu, dan bagaimana Anda menghadapinya?

**Pasien (adaptasi ringkas):** Seperti bisikan, tapi isinya sering nggak jelas. Biasanya malam sendiri dan saya merasa seperti diawasi. Saya coba mencari tahu asalnya dan menarik napas dalam untuk menenangkan diri.

**Pertanyaan Mandarin asli:** 嗯，了解了这些声音对你带来的不安。平时这些声音都在说些什么呢？有没有特别的内容或者它们让你做什么事情？这种时候，你会怎么应对它们呢？

**Respons Mandarin asli:** 我平时有听到一些奇怪的声音，尤其是在晚上一个人的时候。有时候就像有人在低声跟我说话，内容常常不太清晰，但让我感觉好像有人在监视着我。我努力去分辨这些声音是不是来自外界，不过通常还是会让我变得很焦虑。我会尝试深呼吸来平复自己的情绪，希望能把注意力从这些声音上转移开。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Pertanyaan sumber menanyakan perintah, tetapi respons tidak memastikan ada atau tidaknya perintah. Status tetap belum jelas.

### MDD-ID-116 | patient_824 | dialogue 5 | turn 12

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Bisa ceritakan?

**Pasien (adaptasi ringkas):** Kalau suara seperti itu, rasanya belum pernah. Saya lebih sering merasa diawasi, terutama malam. Kadang saya kira ada langkah pelan di kamar, tapi setelah dicek nggak ada apa-apa; saya sendiri masih menganggapnya rasa curiga.

**Pertanyaan Mandarin asli:** 头晕和头痛伴随着紧张或焦虑的感觉，确实让人不太舒服。你的身体似乎在用这样的方式提醒你需要一些放松的时间。为了更好地理解你的状况，我想了解一下你平时有没有经历过幻听，就是听到一些别人听不到的声音或者说话声。这种现象有时候也会出现在长期压力下的人身上，它可能在安静的时候发生，也可能是在特别紧张的时候出现。如果有类似的经历，或者任何相关的情况，你可以告诉我，我们可以一起看看是否有什么规律或背景。放心，这只是我们诊断过程中一个常规的了解步骤。

**Respons Mandarin asli:** 幻听倒是没有过，我一般只会觉得有人在看着我，像是在监视我那种感觉。其实也不是什么时候都有，主要还是晚上比较明显，尤其是睡觉的时候，总觉得房间里有动静。有时候我甚至以为能听到轻微的脚步声，但后来都发现没什么。我想可能是因为之前工作压力大，现在总有些紧张和多疑吧。不过真说幻听的话，好像还没有。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Penyangkalan disertai dugaan langkah kaki; perlu review ketidakpastian tanpa otomatis mengganti label denied.

### MDD-ID-117 | patient_830 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang paling membebani perasaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya merasa diawasi dan kadang dengar bisikan yang orang lain nggak dengar, sampai susah fokus. Ayah dulu juga merasa diawasi; mengingatnya bikin saya tertekan. Obat membantu sedikit, tapi saya masih susah merasa aman dan santai.

**Pertanyaan Mandarin asli:** 你好，我是这里的心理医生。最近你的心情怎么样？有没有什么特别让你烦恼或者感觉压抑的事情？我们可以一起聊聊你的感受。

**Respons Mandarin asli:** 最近，我总是感觉有人在暗中监视我，虽然我知道这不是真的，但这种感觉让我很不安。有时候，我会听到一些别人听不到的声音，这让我更加焦虑。我努力尝试控制自己的情绪，可每当耳边传来那些低语时，我就无法专心做其他事情。我记得以前我的父亲也经历过类似的情况，他总觉得有人在监视他，那段时间对我来说真的很困难。自从经历了那些事，我一直感到压抑，情绪低落，不知道怎么摆脱这些负面的感觉。即使现在用药有些好转，但这些声音和那种被观察的感觉还是让我很难放松下来。我只想找到一种方法，让自己能够感到安全和稳定。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-118 | patient_830 | dialogue 1 | turn 3

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Keadaan atau kejadian apa yang membuat perasaan sedih itu lebih berat?

**Pasien (adaptasi ringkas):** Saat mendengar sesuatu yang mengingatkan pada pertengkaran orang tua, atau melihat hal yang terkait masa lalu, rasa tertekannya muncul lagi. Malam sepi, mengingat ayah kehilangan kendali bikin takut sampai terasa sulit bernapas.

**Pertanyaan Mandarin asli:** 情绪低落的时候，有没有什么特别的情况会让这种感觉更糟？比如说特定的环境或者是某些事件？

**Respons Mandarin asli:** 嗯，我发现情绪低落特别在一些特定情况下会变得更严重，比如当我听到父母曾经争吵的那些声音或者看到跟我过去有关的景象时，那些压抑和无助感就会迅速涌上心头。尤其是在夜深人静的时候，回忆起父亲失控的情景，那种恐惧感还是很强烈，有时候甚至让我觉得喘不过气来。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Dapat merujuk pemicu ingatan pertengkaran; bukan bukti halusinasi baru.

### MDD-ID-119 | patient_830 | dialogue 1 | turn 4

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa persamaan dan perbedaan pengalaman Anda dengan yang dialami ayah Anda?

**Pasien (adaptasi ringkas):** Ayah juga merasa diawasi dan mengalami hal yang saya sebut halusinasi serta kecurigaan. Beliau menolak berobat, sedangkan saya sedang menjalani pengobatan dan agak membaik walaupun suara masih ada. Ayah bisa meledak marah; saya lebih sering tertekan dan takut kejadian dulu terulang.

**Pertanyaan Mandarin asli:** 听起来你父亲的经历对你影响很深。我想了解一下，你父亲的症状和你的相比，有哪些相似或者不同的地方呢？他当时是怎么应对这些情况的？

**Respons Mandarin asli:** 我父亲的症状和我的有一些相似之处，比如他也曾觉得被监视，有幻觉和妄想。我在经历这些事情时，总是感到焦虑不安，尤其是听到那些不存在的声音时。他当时对这些症状非常抗拒，不愿意去看医生，这让我和母亲都很无奈。不同的是，我现在已经在接受治疗，用药后有所改善，虽然还会听到那些声音，但没有像他那样完全拒绝帮助。我们的情况有很多重叠的地方，特别是在情绪波动上，他会突然大发雷霆，而我更多的是感到压抑低落。有时候，我还会感受到一种挥之不去的恐惧，好像所有过去发生的事随时可能重演。

**Catatan review:** Pengalaman ayah adalah laporan pasien dalam dialog sintetis, bukan verifikasi klinis atau bukti pewarisan diagnosis.

### MDD-ID-120 | patient_830 | dialogue 1 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara ketika tidak ada orang di sekitar? Kapan lebih terasa?

**Pasien (adaptasi ringkas):** Saat sangat cemas kadang seperti ada orang bicara padahal nggak ada orang. Malam lebih terasa, seperti bentakan ayah dulu atau orang asing berbisik. Siang juga kadang muncul kalau tertekan; mengabaikan atau mengalihkan perhatian belum banyak membantu.

**Pertanyaan Mandarin asli:** 最近有没有过听到一些不存在的声音的情况？比如说，没有人说话的时候却能听到有人在讲话，或者有其他奇怪的声音呢？这种情况可能会在你感到紧张或焦虑的时候更容易出现吗？

**Respons Mandarin asli:** 有时候在特别焦虑的时候，我会听到一些不存在的声音，就像有人在跟我说话似的，但四周根本没人。我知道这些声音不是真实的，可是它们总是在我脑子里挥之不去。晚上这种情况更明显，有时就像是父亲过去的咆哮声，或者是不认识的人低声议论，这让我感到很不安。即使白天也偶尔会出现，尤其是当我心情不好或压力大的时候，那些声音就会更加频繁。我已经试着忽视它们或者通过其他方式分散注意力，但效果并不好，总是让人很烦躁。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-121 | patient_830 | dialogue 2 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang paling mengganggu Anda belakangan ini?

**Pasien (adaptasi ringkas):** Malam saya sering dengar orang bicara walaupun tahu nggak nyata. Saya cemas, sedih, dan susah tidur; membaca atau musik belum banyak membantu. Setelah obat agak membaik, tapi masih merasa orang memperhatikan saya dan teringat pengalaman dikucilkan dulu.

**Pertanyaan Mandarin asli:** 最近你的精神状态怎么样？有没有什么让你特别烦恼或者不安的事情？

**Respons Mandarin asli:** 最近我的精神状态还是不太好，尤其是晚上总会听到一些人在说话，但其实我知道那声音不是真的。我有时候也会感到很焦虑和压抑，这种情绪让我很难入睡。我试过让自己分心，比如看书或者听音乐，但效果并不理想。尽管服药后情况有所好转，可我还是经常觉得周围的人在看着我，尤其是在外面的时候。我对这些幻觉和妄想感到困惑，不太确定它们什么时候会消失。至于过去的事情，我还是常常想到那时候的孤立和传言，它们对我的影响一直都在。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-122 | patient_830 | dialogue 2 | turn 4

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana Anda menghadapi suara itu? Apa pengaruhnya pada kegiatan atau ketika keluar rumah?

**Pasien (adaptasi ringkas):** Musik atau TV kadang sedikit menutupi suara, tapi nggak selalu. Keluar rumah bikin tegang karena merasa diperhatikan, jadi saya menghindari keramaian atau pakai headphone. Meditasi dan napas dalam efeknya terbatas, kadang malah bikin lebih cemas.

**Pertanyaan Mandarin asli:** 你提到幻听和焦虑对你的生活影响不小。我想了解一下，平时你是怎么应对这些声音的？它们会不会干扰到你做一些日常事情，比如出门或者和人交流？

**Respons Mandarin asli:** 其实，幻听和焦虑确实对我日常生活影响很大。有时候这些声音会让我很难集中注意力，尤其是在需要专注的时候，比如做家务或者试图阅读。为了应对，我尽量用一些其他的声音来掩盖它们，比如播放背景音乐或者打开电视。虽然有时候这些方法不一定管用，但至少能稍微减轻我的焦虑感。至于外出，我总是觉得周围的人在看我，这让我特别紧张，所以很多时候我会避免去人多的地方。如果必须要出去，我会戴上耳机听音乐，这样感觉安全一点。我也尝试过冥想和深呼吸练习，希望能够缓解心中的不安，不过效果有限，有时反而更焦虑。我知道这不是长久之计，但目前只能这样慢慢调整自己。

**Catatan review:** Meditasi/napas dalam dilaporkan kadang menambah cemas; jangan mengubahnya menjadi strategi yang pasti efektif.

### MDD-ID-123 | patient_830 | dialogue 2 | turn 5

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang membantu menghadapi suara itu? Pernahkah Anda mencatat kapan suara muncul?

**Pasien (adaptasi ringkas):** Musik atau TV kadang membantu, kadang nggak. Saya sesekali mencatat kapan suara lebih sering, misalnya malam atau saat sendiri. Di luar saya pakai headphone supaya agak merasa terlindungi, tapi masih takut keramaian dan kadang memilih di rumah saja.

**Pertanyaan Mandarin asli:** 听上去你现在很难从幻听和焦虑中解脱出来，这肯定很让人头疼。音乐、冥想这些方式能稍微缓解一点吗？有没有尝试过记录一下这些声音出现的频率和场合，可能会帮助我们更好地分析和应对。

**Respons Mandarin asli:** 这些声音和焦虑确实让我的生活变得很困难。我尝试用背景音乐或者电视的声音来掩盖幻听，但效果时好时坏。有时候，我会写下什么时候这些声音更频繁出现，比如在晚上或者一个人的时候，这样我能稍微了解一些规律。出门的时候，我总是尽量戴上耳机听音乐，这让我感觉不那么暴露，好像和外界隔开了一层保护膜。虽然这样的方法不完美，但它们能帮我暂时应对。不过，那种被观察的感觉真的让我很难放松，尤其在人多的地方，总觉得别人在注意我。这个状况让我特别害怕去人多的地方，有时候就干脆呆在家里不出去。我知道这不是长久之计，但目前只能这样慢慢调整自己。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-124 | patient_830 | dialogue 2 | turn 7

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Dukungan atau perubahan seperti apa yang Anda harapkan dari keluarga?

**Pasien (adaptasi ringkas):** Saya ingin suasana bicara lebih santai, mungkin pertemuan keluarga atau bantuan tenaga profesional. Kalau sulit mengungkapkan perasaan, saya ingin ada yang membantu menjembatani. Saat keadaan berat, saya butuh ruang tapi tetap tahu keluarga ada mendukung.

**Pertanyaan Mandarin asli:** 家庭这边，有没有可能通过沟通让他们多理解你的处境？有时候家人的支持和理解能提供很大的帮助。你觉得有没有什么具体的改变会让你更舒服一些？需要额外的支持吗，比如说定期的家庭会议或者请专业人士介入？

**Respons Mandarin asli:** 我觉得和家人沟通的时候，如果能有一个更轻松的环境会更好。也许定期的家庭会议能让我们彼此理解得更深，减少误解。有时候，我觉得请专业人士来帮助我们交流可能会有效，尤其是在我不太知道怎么表达自己感受的时候。我希望他们能理解我的困难，但又不想让他们过于担心。可能如果有人能够在中间调节，让大家都听到彼此的声音，会让我感觉安心一些。在某些情况下，特别是当幻觉和焦虑加重时，我希望他们能给我一些空间，同时又知道他们就在身边支持我，这种平衡对我来说很重要。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Ungkapan saling mendengar suara berarti komunikasi keluarga, bukan suara halusinasi.

### MDD-ID-125 | patient_830 | dialogue 2 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana tidur Anda belakangan ini? Apa yang sudah Anda coba?

**Pasien (adaptasi ringkas):** Susah mulai tidur dan sering terbangun. Kalau teringat kejadian di sekolah dan muncul bisikan, saya makin tegang; kadang baru bisa tidur lagi menjelang pagi. Musik lembut atau meditasi sesekali membantu sedikit, tapi siang tetap lemas.

**Pertanyaan Mandarin asli:** 最近睡眠怎么样？有没有失眠或者是觉得怎么睡都睡不够的情况？有时候情绪波动也可能影响到这方面。如果你有这些问题，我们可以一起看看有没有什么好办法改善一下。

**Respons Mandarin asli:** 最近睡眠还是不太好，经常难以入睡或者是睡不踏实，总觉得脑子里一直在转。我会想起很多事情，特别是之前在学校发生的那些事情，有时候感觉耳边又开始有窃窃私语的声音，心里就更紧张了。半夜醒过来后再也睡不着，只能翻来覆去地躺着，天快亮的时候才会迷迷糊糊地再睡一会儿。这样的状态让我白天精神很差，也影响食欲和情绪。不过我试过一些放松的方法，比如听点舒缓的音乐或者做做简单的冥想，偶尔能帮助我放松一点，希望慢慢找到更有效的办法改善这个状况。

**Catatan review:** Bisikan dan gangguan tidur perlu dibaca bersama konteks waktu; tidak menetapkan sebab tunggal insomnia.

### MDD-ID-126 | patient_830 | dialogue 2 | turn 20

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara padahal tidak ada orang di sekitar? Kapan lebih terasa?

**Pasien (adaptasi ringkas):** Iya, seperti ada orang bicara padahal nggak ada orang. Lebih terasa saat sedih atau cemas. Kadang seperti mereka membicarakan saya; walaupun tahu itu suara yang nggak nyata, susah diabaikan.

**Pertanyaan Mandarin asli:** 有没有过听到别人听不到的声音，比如有人在说话但其实没有人在场？这种情况有没有在焦虑或者情绪低落的时候更明显？

**Respons Mandarin asli:** 是的，我确实会听到一些别人听不到的声音，像有人在说话，但周围其实没有人在场。特别是在我情绪低落或焦虑的时候，这种情况会更明显。有时候这些声音让我觉得他们在讨论我，尽管知道这是幻听，但依然难以忽视。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-127 | patient_830 | dialogue 3 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda hari ini? Apa yang paling mengganggu?

**Pasien (adaptasi ringkas):** Suara itu masih sering muncul, bikin cemas, sedih, dan sulit tidur. Obat sedikit membantu, tapi saya masih merasa sendirian dan nggak berdaya. Kalau makin berat, pengalaman dikucilkan dan diejek terasa datang lagi, jadi saya makin enggan bertemu orang.

**Pertanyaan Mandarin asli:** 你好，今天感觉怎么样？有没有什么特别困扰你的事情，或者让你觉得心里不太舒服的？咱们先聊聊精神上的感觉。

**Respons Mandarin asli:** 最近还是感觉不太好，经常会听到一些不存在的声音，这让我很焦虑，情绪总是压抑。我睡得也不好，总是辗转反侧，很难入睡。虽然吃了药有些好转，但那些声音还是挥之不去，我经常感到无能为力和孤独。每当这种情况加重，我就更容易想起之前的事情，那种被孤立和嘲笑的感觉依然像梦魇一样困扰着我。似乎所有的一切都在不断加深我的抑郁，我变得越来越不愿与人接触，也没有动力去改变这种状态。这种无止境的循环让我感到非常疲惫。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-128 | patient_830 | dialogue 3 | turn 4

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana pola kegiatan dan waktu tidur Anda sehari-hari?

**Pasien (adaptasi ringkas):** Saya biasanya baru bangun siang. Malam susah tidur, sering baru bisa sekitar jam dua atau tiga, apalagi kalau suara muncul. Kadang tidur sebentar sore, tapi jadwal saya tetap berantakan dan badan nggak segar.

**Pertanyaan Mandarin asli:** 能理解这些声音和情绪确实让人挺难受的，我们一步步来吧。现在想了解下你的日常作息是怎样的？比如说你一般什么时候起床，什么时候入睡呢？

**Respons Mandarin asli:** 最近我一般都是中午才起床，因为晚上总是很难入睡，通常要到凌晨两三点才能勉强睡着。即便上了床也常常翻来覆去，听到那些声音后更是如此。我每天的作息都很不规律，这让我觉得整个人都没有精神。下午的时候，有时候会小憩一下，但也不长久。我知道这样不好，可就是很难调整过来。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-129 | patient_830 | dialogue 3 | turn 5

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah suara itu lebih mengganggu menjelang tidur? Bagaimana pola tidur Anda sekarang?

**Pasien (adaptasi ringkas):** Iya, kalau suara muncul makin susah tidur. Biasanya baru tertidur jam dua atau tiga pagi lalu bangun siang. Kadang tidur sebentar sore, tapi saya masih susah mengatur jadwal.

**Pertanyaan Mandarin asli:** 听起来作息有点乱，主要因为晚上入睡困难导致的。你觉得这些声音在入睡前更明显吗？晚上通常会做些什么来帮助自己入睡呢？

**Respons Mandarin asli:** 最近我一般是中午起床，因为晚上常常失眠，通常要到凌晨两三点才能勉强入睡。即便上了床，也经常辗转反侧，总感觉脑子里很乱，尤其是那些声音出现的时候就更难以入睡了。下午有时候会小憩一下，但也不太长久。我知道这样不好，可就是很难调整过来。

**Catatan review:** Sumber tidak menjelaskan aktivitas persiapan tidur secara memadai; adaptasi memfokuskan pola tidur tanpa mengarang kegiatan.

### MDD-ID-130 | patient_830 | dialogue 3 | turn 8

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang dikatakan suara itu? Bagian mana yang paling membuat Anda tidak nyaman?

**Pasien (adaptasi ringkas):** Kadang menyalahkan saya, seperti saya kurang baik atau semua orang sedang memperhatikan saya. Kadang seperti membicarakan atau menyebut saya orang aneh. Saya jadi takut dan teringat pengalaman dulu.

**Pertanyaan Mandarin asli:** 那些声音在说些什么呢？有没有内容让你特别焦虑或者害怕？

**Respons Mandarin asli:** 我听到的声音有时候会说一些责备我的话，比如“你做得不够好”或者“大家都在看着你”，这些让我特别焦虑和害怕。有时候感觉这些声音是在讨论我，像是有人在背后窃窃私语，让我感到被孤立和不安。尤其是当他们提到“怪人”或者用一种讽刺的语气，我会想到过去的经历，那种无力和恐惧感又会浮上心头。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-131 | patient_830 | dialogue 4 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan dan keadaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Masih ada suara orang bicara, walaupun setelah obat agak berkurang. Saya sering cemas dan sedih, terutama kalau sepi. Tidur sedikit membaik tapi tetap nggak nyenyak, jadi bangun masih capek.

**Pertanyaan Mandarin asli:** 你好啊，我们今天的会面开始啦。首先，我想了解一下你最近的精神状况怎么样。比如，你的情绪起伏大吗？或者你有没有觉得心里很烦躁或者总是很低落？这些感受都能帮我更好地了解你的情况。

**Respons Mandarin asli:** 最近我还是会耳闻一些人说话的声音，虽然在服药后有所改善，但这种幻听依然困扰着我。我时常感到焦虑和压抑，尤其是在安静的时候，这种感觉更明显。虽然睡眠比之前好一点，但质量依然不高，经常醒来后觉得很疲惫。我尽量让自己保持平静，可内心的低落情绪有时候让我难以控制，我也很想摆脱这些负面情绪。总是感到一种无形的压力，好像有东西一直笼罩着我，挥之不去。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-132 | patient_830 | dialogue 4 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Berapa lama suara itu berlangsung? Bagaimana pengaruhnya dan apa yang Anda lakukan?

**Pasien (adaptasi ringkas):** Biasanya beberapa menit sampai belasan menit, kadang lebih lama. Saya coba musik atau tontonan ringan, tapi kadang cuma bisa menunggu reda. Saat muncul saya berdebar dan takut, seperti kembali ke masa dibully dulu.

**Pertanyaan Mandarin asli:** 这样听来，独处和安静的环境似乎让你更容易感到不安。这些幻听让你联想起过去不愉快的经历，一定很辛苦。我们先来具体看看这些声音出现的频率和对你的影响，有时候一周会好几次，那每次持续多久呢？这种状况发生后，你是怎么应对它们的？我希望能帮助你找到一些方法，让这些声音不再影响你的日常生活。

**Respons Mandarin asli:** 那些声音每次大概会持续几分钟到十几分钟，有时候更长。我会尽量让自己分散注意力，比如听音乐或者看些轻松的节目，希望能淡化它们的影响。但有时候这些方法不太管用，我只能等它们自己消退。听到那些声音的时候，我总是心跳加速，觉得特别紧张，感觉像是回到了过去被霸凌的时候，虽然知道已经不是真的，但还是很难摆脱那种恐惧感。

**Catatan review:** Durasi beberapa hingga belasan menit adalah laporan cabang ini, bukan nilai default semua profil.

### MDD-ID-133 | patient_830 | dialogue 4 | turn 5

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Keadaan apa yang membuat Anda lebih nyaman atau justru teringat pengalaman buruk? Apa yang membantu?

**Pasien (adaptasi ringkas):** Kadang bersama banyak orang malah bikin aman karena perhatian teralihkan. Tapi ucapan atau candaan tertentu bisa mengingatkan pada bullying. Musik, jalan, atau kegiatan lain kadang sedikit membantu.

**Pertanyaan Mandarin asli:** 在你和别人一起时，虽然分心让情况稍微好些，但我们注意到，有些特定的情景，比如有人提及过去的事情或偶然听到类似于曾经霸凌者说过的话，会触发你的焦虑。这样看来，这些触发因素似乎与那些不愉快的记忆有很大的关联。想象一下，我们把这些焦虑看作是从过去带来的包袱，它们可能还伴随着身体上的反应，比如心跳加速、紧张感，这确实让人难受。当这种情况发生时，你是否有尝试过一些特别的方法来应对这些突如其来的感觉？或者有没有哪些活动或情境能有效地帮助你舒缓这类焦虑？我们的目标是找出那些更有效的策略，让你在面临触发因素时可以更自在一些。

**Respons Mandarin asli:** 我觉得有时候人多的时候反而让我觉得安全，能分散注意力。不过偶尔听到有人说的话或无意的玩笑会让我想起过去被霸凌的情景，这时我就会感到特别紧张。就像有些声音会突然触发我回忆起那些不愉快的事情，感觉像是把自己又拉回了那个时期。有时候看到一些和那段经历有关的东西，比如学校、课本或者某些特定地点，也会让我焦虑。我试着做些活动来分散注意力，比如听音乐或者出去走走，这样能稍微缓解一下心情。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Pemicu suara lingkungan dan ingatan bullying; jangan dipindahkan menjadi isi suara halusinasi.

### MDD-ID-134 | patient_830 | dialogue 4 | turn 6

Label sumber: `ordinary_sound`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Selain musik atau berjalan, adakah keadaan yang membantu Anda lebih tenang?

**Pasien (adaptasi ringkas):** Kalau sendiri, suara atau tempat tertentu kadang mengingatkan pada bullying dan bikin cemas. Saya biasanya mencoba musik atau jalan, tapi nggak selalu membantu. Rasa takut itu kadang tetap datang.

**Pertanyaan Mandarin asli:** 听起来，你对某些特定的声音和场景特别敏感，它们似乎会一下子把你拉回到以前那些让人难过的日子。我能想象到，当这些触发因素出现时，你可能会觉得有点无所适从。为了更好地帮助你，我想了解一下，除了音乐和散步这些分散注意力的方法外，还有没有其他事情或活动能帮你平静下来？比如说，有没有试过某种放松技巧，或者有没有发现哪些环境或者人群让你感觉更加放松和安心？我们可以一起看看这些，让你的每一天都变得更轻松一些。

**Respons Mandarin asli:** 有些时候，特别是在我独处的时候，听到某些声音或看到特定场景就会让我感到焦虑。比如，有时候在街上听到像过去霸凌者说的话，或者看到类似学校的环境，就会让我一下子紧张起来，好像又回到了那个让人难过的时期。我常常试着通过音乐或散步来转移注意力，但有时候效果并不明显，那种恐惧还是会悄悄渗入心里。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Pertanyaan mencari alternatif coping, tetapi respons kembali ke cara yang sama; gap tetap dicatat.

### MDD-ID-135 | patient_830 | dialogue 4 | turn 9

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana pengalaman Anda dalam pekerjaan atau belajar? Adakah keadaan yang membuat Anda tegang?

**Pasien (adaptasi ringkas):** Sekarang saya nggak bekerja. Pernah coba pekerjaan paruh waktu, tapi tekanan dan banyak interaksi bikin cemas, kadang suara muncul, jadi nggak bertahan. Pengalaman bullying juga membuat saya sulit fokus dan nggak melanjutkan sekolah; saya ingin belajar lagi tapi takut nggak sanggup.

**Pertanyaan Mandarin asli:** 听你说起这些情况，我很想知道在你的工作或学习中，会不会有一些事情让你感觉压力特别大，或者导致焦虑的呢？有些人发现，当他们的生活中有重大的压力源，比如学业或工作上的挑战时，这些因素也可能会加重我们其他方面的不适感。你是否觉得在日常学习或者工作环境中，有哪些特定的情境会让你特别紧张，还是说一切都比较顺利？如果愿意分享，我们可以一起来看看怎么缓解这些焦虑，让你的日常生活变得更轻松一些。

**Respons Mandarin asli:** 我现在没有工作，主要是因为过去的经历让我对社交和职场环境感到焦虑。我尝试过一些简单的兼职工作，但一旦遇到压力或需要与很多人互动时，我就会感到紧张，甚至可能出现幻听或者情绪波动，所以一直没能坚持下来。学习方面也是差不多的情况，之前在学校因为霸凌影响很大，导致无法集中精力，也就没有继续升学。虽然我有时候想去学点新东西，但总是担心自己能不能坚持下去。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-136 | patient_830 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Adakah yang membuat Anda khawatir?

**Pasien (adaptasi ringkas):** Kadang masih dengar suara dan merasa sedih serta cemas. Saya minum obat, tapi tidur tetap kurang baik. Keadaan yang naik turun bikin nggak berdaya, walaupun saya tetap berusaha mengikuti pengobatan.

**Pertanyaan Mandarin asli:** 你好，我是这里的医生。今天来跟我聊聊，有没有什么事情让你最近有点不安或者担心的？你的精神状态怎么样呢？

**Respons Mandarin asli:** 最近有时候还是会听到一些声音，感觉有点压抑和焦虑。虽然在吃药，但还是会不时地感到这些问题，特别是在睡眠方面，总是睡得不好。病情反复让我有些无力，不过我一直在努力配合治疗，希望能好转。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-137 | patient_830 | dialogue 5 | turn 15

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Bisa ceritakan?

**Pasien (adaptasi ringkas):** Sering seperti ada orang bicara di telinga, biasanya malam saat sendiri. Saya tahu nggak nyata, tapi terasa nyata dan membingungkan. Kadang seperti membicarakan saya, jadi cemas dan kegiatan sehari-hari terganggu.

**Pertanyaan Mandarin asli:** 最近提到的那些症状确实很让人困扰，我想了解一下，你有没有过听到一些别人听不到的声音，比如说耳边有人在讲话或者其他奇怪的声音？有时候，这些感觉也可能和我们当前的精神状态有关。我们只是在了解所有的可能性，以便更好地帮助你走出这些困扰。放松一点，我们慢慢来。

**Respons Mandarin asli:** 是的，我经常听到一些别人听不到的声音，像有人在我耳边讲话。通常是在我一个人的时候，尤其是在晚上。我知道这些声音不是真的，但它们听起来很真实，让我很困惑。有时候，那些声音好像是在说一些和我有关的事情，让我更加焦虑和不安。虽然尽量去忽略这些幻听，但它们还是会打扰我的日常生活。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-138 | patient_865 | dialogue 1 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara saat tidak ada orang di sekitar?

**Pasien (adaptasi ringkas):** Kadang, terutama malam sepi ketika teringat hal yang menekan. Seperti bisikan di telinga padahal nggak ada orang, jadi saya bingung dan gelisah. Saya mencoba mengalihkan perhatian atau menyalakan musik.

**Pertanyaan Mandarin asli:** 最近有没有听到一些不存在的声音？比如那些在你一个人的时候，可能从没来由地听见有人说话或者其他声音，但你身边其实没有人。这种情况可能会让你不安或困惑。

**Respons Mandarin asli:** 我有时候会听到一些奇怪的声音，就像有人在说话，但我知道附近没人。这种情况通常是在夜深人静的时候，特别是在回想那些让我压力很大的事情时。那个时候，我一个人在房间里，会突然感到有人在耳边低语，这让我感到不安和困惑。我尝试过分散注意力或者打开音乐，希望能摆脱这些声音的干扰。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-139 | patient_865 | dialogue 2 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Adakah perubahan perasaan, pikiran, atau konsentrasi belakangan ini?

**Pasien (adaptasi ringkas):** Sejak nenek dari pihak ayah meninggal, saya sering merasa kosong dan emosi nggak stabil. Setelah dirawat agak membaik, tapi masih suka melamun dan kadang dengar suara. Makan dan tidur juga belum teratur; saya sedang berusaha memperbaikinya.

**Pertanyaan Mandarin asli:** 你好，很高兴见到你。我们今天就聊聊你的精神状态吧。最近有没有觉得情绪上有些什么变化，或者在思考、专注上有什么不一样的感觉呢？

**Respons Mandarin asli:** 最近我的情绪有些不稳定，经常觉得心里空荡荡的，特别是在奶奶去世后，我一直难以摆脱那种失落感。上次住院治疗后感觉稍微好了一点，但现在有时还是会发呆，也不知道自己怎么了。有时候还会出现幻听，虽然不是很频繁。我试着去调整自己的生活作息，可是饮食和睡眠总是不太规律。我知道这些都可能和之前经历的事情有关，不过我正在努力改善。

**Catatan review:** Nenek dari pihak ayah disebut pada dialogue 2; bukan otomatis nenek dari pihak ibu pada dialogue 3.

### MDD-ID-140 | patient_865 | dialogue 2 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seperti apa suara itu? Apakah terasa familiar, dan seberapa sering muncul?

**Pasien (adaptasi ringkas):** Samar seperti orang bicara dari jauh, tapi bukan suara orang yang saya kenal. Kadang beberapa kali seminggu, nggak sering sekali. Saya jadi tegang dan bingung asalnya dari mana atau maksudnya apa.

**Pertanyaan Mandarin asli:** 听起来这些幻听让你有些困扰，我们可以深入了解一下吗？你还记得这些声音是怎样的？比如，它们是不是熟悉的人的声音，还是完全陌生的？这些声音出现的频率如何？我知道这个问题可能让人不安，不过了解更多细节可以帮助我们更好地支持和帮助你。

**Respons Mandarin asli:** 有时候我会听到一些模糊的声音，像是在说话，但又听不清具体内容。它们并不是熟悉的人的声音，有点像在远处传来的。出现的频率也不算很高，偶尔一周可能几次吧。这些声音让我有点紧张，因为总觉得自己是不是出现了什么问题。我努力去分辨，但常常搞不清楚它们究竟来自哪里或者有什么意义。

**Catatan review:** Identitas suara dilaporkan tidak familiar pada dialogue 2; jangan menerapkan ini ke dialogue 3 yang menyebut nenek.

### MDD-ID-141 | patient_865 | dialogue 3 | turn 9

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain, misalnya seperti seseorang sedang berbicara kepada Anda?

**Pasien (adaptasi ringkas):** Iya, kadang saya dengar suara yang orang lain nggak dengar, seperti ada orang ngomong sama saya.

**Pertanyaan Mandarin asli:** 在生活中，有没有过听到别人听不到的声音，比如说有人跟你讲话或者有其他声音呢？这种情况有时候可能会出现在我们感到压力大的时候。如果你经历过类似的情况，不用担心，我们可以一起探讨这个问题。

**Respons Mandarin asli:** 嗯，有时候会听到一些别人听不到的声音，像是有人在跟我说话。

**Catatan review:** Pasien menyebut orang lain tidak mendengar; tidak mengatakan tidak ada orang di sekitar.

### MDD-ID-142 | patient_865 | dialogue 3 | turn 10

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Dalam keadaan apa suara itu muncul, dan bagaimana perasaan Anda saat mendengarnya?

**Pasien (adaptasi ringkas):** Biasanya malam sendiri dan suasana sangat sepi, tapi kadang juga waktu kerja. Saya lebih merasa bingung, belum sampai takut. Seperti ada orang ngomong sama saya, tapi isinya nggak jelas.

**Pertanyaan Mandarin asli:** 听到有别人听不到的声音的时候，通常是在什么样的情境下呢？比如说是在安静的时候、工作时还是其他一些特定的环境里？这种声音对你有没有特别的影响，比如让你感到害怕或者困扰之类的？咱们一起聊聊这个，看看能找到些什么线索。

**Respons Mandarin asli:** 有时候会在晚上一个人的时候，特别安静的时候出现这些声音。偶尔也在工作的时候听到，主要是让我有点困惑，但还不至于害怕。感觉像有人在对我说话，但内容不是特别清楚，有点模糊不定。

**Catatan review:** Pasien bingung tetapi belum sampai takut. Pertahankan nuansa ini.

### MDD-ID-143 | patient_865 | dialogue 3 | turn 16

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan kesulitan berpikir atau mengingat itu paling terasa? Bisa ceritakan contohnya?

**Pasien (adaptasi ringkas):** Kalau tugas kerja banyak, hal yang dulu mudah sekarang butuh waktu lama. Pernah saat rapat tiba-tiba saya dengar suara nenek dari pihak ibu sampai harus mencari alasan untuk keluar. Saya jadi nggak berdaya dan kehilangan percaya diri.

**Pertanyaan Mandarin asli:** 我能理解你对这些记忆力问题感到困扰，尤其是在工作中。不过我们可以慢慢来，看看这些变化是不是和你的压力或者情绪有联系。你提到的大脑没法像以前那样高效运转的感觉，这种情况让人感觉很无力。有没有发现这些情况在某些时候特别明显，比如在任务比较多的时候或者面对具体的挑战时？也许我们可以找出一些规律来帮助你应对这种状况。

**Respons Mandarin asli:** 最近我真的觉得自己的脑子好像变笨了，特别是在工作任务多的时候。明明以前能轻松应对的事情，现在却总是要花更长的时间去理解和处理。我不知道是不是因为之前的事情让我变得更敏感和脆弱。就像那次在公司开会时，突然听到外婆的声音，我只能借故离开，那种无法承受的压力总是挥之不去。有时候我觉得自己就像是在用一台老旧电脑，它运行得很慢，还常常卡住。这让我非常无力，也让我对自己失去了信心。

**Catatan review:** Dialogue 3 menyebut suara nenek dari pihak ibu pada rapat. Jangan menandai identitas semua suara sebagai selalu tidak diketahui.

### MDD-ID-144 | patient_865 | dialogue 4 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Adakah perubahan perasaan, pikiran, atau kegiatan sehari-hari yang ingin Anda ceritakan?

**Pasien (adaptasi ringkas):** Kadang saya merasa bukan diri sendiri, dan ada suara di kepala seperti orang bicara. Saya juga pernah merasa ibu bukan ibu kandung saya, yang bikin bingung. Belakangan sering linglung dan sulit tidur; saya berusaha tenang tapi rasanya susah dikendalikan.

**Pertanyaan Mandarin asli:** 你好，很高兴见到你。我们今天就从聊聊你的精神状态开始吧。最近你有没有注意到自己的情绪、思维方式或者应对日常生活的方式有什么变化呢？比如说，你有没有感到特别的紧张、忧虑或者情绪低落？

**Respons Mandarin asli:** 嗯，最近我确实有些奇怪的感觉。有时候觉得自己不太像自己，脑子里总是有些奇怪的声音，好像有人在和我说话。我知道这听起来有点疯狂，但真的很难解释。有时，我会觉得妈妈不是我的亲生妈妈，这种想法让我很困惑。过去几天里，我常常感到恍惚，不知道该怎么做才好，也总是睡不好觉。特别是晚上，总是会被一些莫名其妙的想法困扰。其实，有时候我也不知道为什么会这样，就像那种感觉突然涌上来，让人猝不及防。我在努力让自己平静下来，可这些事情好像不是我能控制的。这种状况真的让我觉得无奈，不知道有没有什么办法可以改善。

**Catatan review:** Perasaan ibu bukan ibu kandung tidak berarti fakta hubungan biologis berubah.

### MDD-ID-145 | patient_865 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana keadaan Anda belakangan ini? Apa yang mengganggu?

**Pasien (adaptasi ringkas):** Sejak keluar dari rumah sakit saya masih merasa seperti berkabut, malam sulit tidur, ada suara di kepala, dan sering melamun. Ibu juga bilang saya berubah. Kadang emosi lepas kendali; pertengkaran dengan ayah masih terasa menumpuk di pikiran saya.

**Pertanyaan Mandarin asli:** 嗨，很高兴见到你。最近你的精神状态怎么样？有没有什么特别的事情让你觉得有点困扰或者感到不安？

**Respons Mandarin asli:** 最近我还是有些迷茫，特别是刚从医院出来后，感觉整个人像在云里雾里。我现在晚上睡觉不太好，总觉得脑子里有声音，有时候还会发呆。我妈最近总是担心我，说我好像跟以前不太一样，我自己也能感觉到。虽然之前在医院接受了治疗，但似乎还没完全恢复过来，有时候会情绪失控，比如突然想去一些奇怪的地方。我知道这可能和之前的压力有关，尤其是在家和爸爸那些争吵之后，我心里积压了太多的东西，现在很难一下子理清楚。

**Catatan review:** Konteks setelah keluar rumah sakit dan konflik keluarga tidak boleh direkayasa menjadi riwayat Ardi.

### MDD-ID-146 | patient_865 | dialogue 5 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Sejak kapan suara itu mulai muncul? Seperti apa bunyinya dan apa yang dikatakan?

**Pasien (adaptasi ringkas):** Sekitar dua atau tiga minggu lalu. Kadang seperti bisikan, kadang samar; saya nggak bisa membedakan suara laki-laki atau perempuan, dan nggak jelas katanya. Awalnya malam, kadang siang juga; pernah terasa lebih kuat waktu kumpul keluarga.

**Pertanyaan Mandarin asli:** 声音的出现大概是什么时候开始的？你能试着描述一下这些声音吗？比如，它们是男声还是女声，或者它们说些什么呢？我理解这可能有些让人不安，我们可以一起慢慢了解和处理这个问题。

**Respons Mandarin asli:** 大概是两三周前开始的，最初是在晚上睡觉的时候，感觉脑子里有些声音。它们有时候像是低语，有时候又很模糊，我也分不清是男声还是女声。那些声音似乎没有特别明确的话，只是一种存在感，让我觉得很不安。这种感觉偶尔白天也会出现，让我觉得整个人很恍惚。我记得第一次特别明显的时候，是在一次家庭聚会上，那天我情绪本来就有点波动，然后突然间那些声音变得更强烈了。

**Catatan review:** Gender dan kata-kata suara belum jelas. Onset dua–tiga minggu hanya berlaku untuk cabang ini; ada batas tidur yang perlu ditinjau.

### MDD-ID-147 | patient_865 | dialogue 5 | turn 4

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana kesulitan tidur itu Anda alami? Apa yang terasa menghalangi Anda untuk santai?

**Pasien (adaptasi ringkas):** Hampir tiap malam susah mulai tidur. Suara di kepala dan pikiran tentang pertengkaran dengan ayah bikin saya susah santai. Rasanya seperti ada beban berat yang nggak bisa dilepas.

**Pertanyaan Mandarin asli:** 听起来晚上确实挺不容易的，像是心里积压了好多事情，让你没法放松下来。有没有试过一些方法，比如白天多运动或者睡前喝点温牛奶，来看看能不能缓解一下这种感觉？我知道和父亲的争吵让你很烦恼，这种压力有时候真的会影响到我们的休息。我们可以一起想办法来缓解这种紧张感，好帮助你在晚上更容易入睡。

**Respons Mandarin asli:** 对我来说，几乎每晚都会有入睡困难。主要是那些脑子里的声音和之前的事情让我很难放松。我常常在想与父亲的争吵，那种情绪和压力一直困扰着我，让我没法安静下来休息。就像心里有块大石头压着，怎么也甩不掉。

**Catatan review:** Sumber mengusulkan kegiatan untuk tidur, tetapi respons tidak menjawab apakah pernah mencoba. Adaptasi bertanya tentang hambatan, tanpa membuat klaim efektivitas kegiatan.

### MDD-ID-148 | patient_922 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan dan keadaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Malam sepi sering muncul suara yang bikin kesal dan gelisah, kadang seperti dikendalikan. Saya lelah dan nggak berminat melakukan hal yang dulu saya suka. Saya juga merasa obat membuat berat badan naik dan menstruasi terganggu; itu menambah kekesalan saya.

**Pertanyaan Mandarin asli:** 你最近精神上感觉怎么样？有没有特别烦躁或者情绪低落的时候？

**Respons Mandarin asli:** 最近我感觉精神状态不是很好，总觉得脑子里像有个开关似的，时不时就听到一些莫名其妙的声音，特别是夜深人静的时候更明显。这些声音会让我感到烦躁不安，有时候甚至觉得自己被什么东西控制了一样。我努力想集中精神，可就是做不到，常常感觉生活像是在梦里一样。每天都很累，但又没什么动力去做事，以前喜欢的事情也提不起兴趣了。对身边的人和事有点敏感，有时候怀疑别人是不是在议论我或者想害我，这种感觉挺折磨人的。还有，这些药物让我体重增加了不少，也影响到了我的月经，这让我更加烦躁。总之，就是觉得心情沉重、精力不足，每天过得都挺艰难的。

**Catatan review:** Berat badan dan menstruasi adalah keluhan pasien yang dikaitkannya dengan obat, bukan konfirmasi sebab obat.

### MDD-ID-149 | patient_922 | dialogue 1 | turn 6

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang sudah Anda coba untuk membantu konsentrasi, terutama sore dan malam hari?

**Pasien (adaptasi ringkas):** Saya coba pindah ke tempat tenang atau pakai headphone dengan white noise. Saya juga menambah istirahat singkat saat kerja. Tapi suara kadang tetap muncul dan mengganggu, jadi belum banyak membantu.

**Pertanyaan Mandarin asli:** 下午和晚上分心更严重，那这段时间你有没有尝试什么具体的方法来提高注意力？例如，调整工作环境或安排休息时间？

**Respons Mandarin asli:** 是的，我注意到自己在下午和晚上分心的问题比较严重。我试过调整一下工作环境，比如换个安静的地方，或者戴上耳机听点白噪音，让自己更专注。不过有时候即便这样，脑子里还是会突然冒出各种声音，挺烦人的。我也尝试过在工作间隙多安排几次短暂的休息，希望能让精神恢复一些，但效果不是特别明显。总感觉那些声音让我没法彻底放松下来。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-150 | patient_922 | dialogue 2 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa perubahan perasaan yang paling terasa belakangan ini?

**Pasien (adaptasi ringkas):** Saya sedih, nggak berminat apa-apa, dan seperti ada suara di kepala. Kadang curiga orang mau mencelakai saya. Sejak pernah ditipu, saya susah percaya orang maupun penilaian sendiri; rasanya capek dan nggak tahu harus bagaimana.

**Pertanyaan Mandarin asli:** 你好，我是这里的心理医生。我们聊聊你最近的精神状态吧。你最近情绪上有什么变化吗？或者说，有没有特别让你困扰的情绪？

**Respons Mandarin asli:** 最近，我的情绪一直有些低落，感觉什么都提不起兴趣。我总觉得脑子里有声音，有时候会怀疑周围的人是不是在害我。以前工作的时候，虽然忙但还能撑住，现在经常感到没力气、没动力去做事情。生活中发生的事情让我感到很累，曾经被骗的经历让我对很多事情失去了信任，对自己的判断也没了信心。我知道这些症状和我的精神状态有很大关系，但真的不知道该怎么走出这种困境。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-151 | patient_922 | dialogue 3 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Adakah perubahan emosi atau pikiran yang ingin Anda ceritakan?

**Pasien (adaptasi ringkas):** Perasaan saya naik turun, sering sedih dan nggak punya dorongan beraktivitas. Obat sedikit membantu, tapi suara masih kadang ada. Saya juga merasa orang bisa mendengar pikiran saya atau membicarakan saya; rasanya berat sekali menjalani kegiatan biasa.

**Pertanyaan Mandarin asli:** 您好，我是这儿的心理医生。先跟我聊聊您的精神状态吧，最近有觉得情绪或者心理上有什么特别不一样的吗？比如说特别紧张，难过，或者其他不舒服的感觉？

**Respons Mandarin asli:** 最近我的情绪波动比较大，时常感到低落和缺乏动力。有时候脑子里会听见一些声音，让我觉得不安。虽然服药后症状有所改善，但我还是觉得很难从过去的阴影中走出来，尤其是那次公司的变故让我一直很困扰。我觉得周围的人好像能听到我的想法，有时候还怀疑他们在背后说我坏话。我努力过得正常些，但总觉得生活中的每件事都比以前困难。兴趣减退了，对以前喜欢做的事情也提不起劲来，身体上的变化让我更烦躁。我很想摆脱这种状态，但有时候就是控制不住自己的情绪和思维。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-152 | patient_922 | dialogue 3 | turn 5

Label sumber: `present`; waktu: `mixed_or_unclear`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana pengalaman Anda dengan obat yang sedang digunakan, termasuk manfaat dan keluhan yang dirasakan?

**Pasien (adaptasi ringkas):** Saya merasa amisulpride membantu mengurangi suara dan sedikit menenangkan perasaan. Tapi berat badan naik dan menstruasi nggak teratur. Obat tidur membantu, walaupun pagi kadang masih mengantuk; saya ingin menemukan keseimbangan karena kadang terasa kebas dan minat berkurang.

**Pertanyaan Mandarin asli:** 您觉得现在的治疗或者用药效果怎么样？比如安眠药对您的睡眠帮助大吗？有没有副作用或者其他不舒服的感觉？

**Respons Mandarin asli:** 药物确实帮助我缓解了一些症状，比如说氨磺必利让我不再总是听见那些声音，心情稍微平稳了一些。不过它也带来了一些副作用，比如体重增加和月经不规律，这让我挺烦躁的。安眠药对睡眠有帮助，但我不太喜欢依赖它，因为早上起来时有时候还是感觉昏昏沉沉的。我真的希望能够通过调整生活习惯而不是靠药物来改善状况，但是这方面做起来还是挺难的。有时候这些药能让人感到有点麻木，兴趣也减退了很多，所以我在努力尝试找到一个平衡点。

**Catatan review:** Waktu sumber perlu review: mixed_or_unclear. Nama obat dan keluhan efek perlu verifikasi terminologi terpisah. Ini laporan pasien tentang amisulpride dan obat tidur, bukan rekomendasi obat atau bukti sebab-akibat.

### MDD-ID-153 | patient_922 | dialogue 3 | turn 19

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara bicara, musik, atau bunyi lain yang tidak didengar orang lain? Kapan lebih terasa?

**Pasien (adaptasi ringkas):** Kadang seperti orang bicara di telinga atau musik yang datang pergi. Lebih terasa saat sedih, capek, atau tertekan, terutama malam waktu nggak bisa tidur. Kalau siang sibuk agak berkurang, tapi kadang tetap tiba-tiba muncul.

**Pertanyaan Mandarin asli:** 最近有没有听到一些别人好像听不到的声音？比如有人说话、音乐声或者其他奇怪的声响？这些声音会在特定时间或情绪状态下变得更明显吗？

**Respons Mandarin asli:** 是的，有时候会听到一些奇怪的声音，好像有人在我耳边说话，或者像音乐声一样飘来飘去。这些声音不是一直都有，但当我情绪低落或者特别疲惫的时候，会变得更明显。我知道那些声音是不存在的，但就是挥之不去。有时候晚上睡不着觉，耳边就好像有人在窃窃私语，让我很难安静下来。白天忙起来的时候好一些，不过有时候还会突然冒出来，尤其是在压力大的时候。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-154 | patient_922 | dialogue 4 | turn 12

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Bisa ceritakan apa yang terdengar?

**Pasien (adaptasi ringkas):** Kadang ada bisikan yang nggak selalu jelas. Ada yang seperti menyalahkan atau meminta saya melakukan sesuatu, dan itu bikin gelisah. Musik atau jalan kadang sedikit mengurangi gangguannya.

**Pertanyaan Mandarin asli:** 最近有没有感觉到好像听到了别人没有听到的声音？比如有时候会感觉耳边有人在说话或者其他声音，但别人都没注意到。

**Respons Mandarin asli:** 幻听的情况时有发生，特别是在我感到紧张或者压力大的时候。那些声音有时候像是有人在低声说话，但内容不总是很清晰。有时也会觉得它们像在指责我或者让我去做一些事情，虽然我知道这些声音不是真实的，但还是会让我感到不安。有的时候这些声音会让我更加焦虑，不过当我集中注意力在其他事情上，比如听音乐或散步，它们会稍微减弱一些。

**Catatan review:** Menyebut suara terkadang seolah memerintah melakukan sesuatu; isi perintah belum jelas. Ada pengalaman seolah diminta melakukan sesuatu, tetapi isi perintah tidak ditentukan. Jangan menambah perintah berbahaya atau menganggap tidak berbahaya.

### MDD-ID-155 | patient_922 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Apa yang paling mengkhawatirkan?

**Pasien (adaptasi ringkas):** Saya masih sedih dan seperti ada orang bicara di kepala, kadang sulit membedakan mana yang nyata. Obat sempat membantu, tapi keadaannya berulang. Malam sepi kadang terasa seperti dirasuki atau dikendalikan; saya merasa nggak berdaya.

**Pertanyaan Mandarin asli:** 最近心情怎么样？有什么让你特别担心或者情绪低落的事情吗？

**Respons Mandarin asli:** 最近心情还是有些低落，总觉得脑子里有人在说话，有时候分不清是真实的还是幻觉。这种感觉让我很疲惫。虽然之前的药物治疗有一些改善，但总是反复，像是在和自己打持久战一样。我尽量正常地工作和生活，可每当夜深人静的时候，那种被附体、被控制的感觉又会涌上来。有时候甚至怀疑周围的人能看穿我的脆弱，我真的不知道如何完全摆脱这些想法。对我来说，这种内心的挣扎就像无休止的漩涡，让我感到特别无助。

**Catatan review:** Perasaan dirasuki/dikendalikan bukan fakta adanya kekuatan eksternal.

### MDD-ID-156 | patient_922 | dialogue 5 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Dalam keadaan apa suara atau perasaan itu menjadi lebih kuat?

**Pasien (adaptasi ringkas):** Kalau pekerjaan menumpuk atau saya menghadapi tugas yang sulit, suara lebih susah diabaikan. Bersama keluarga atau teman dekat pun kadang saya lebih peka, seperti mereka bisa membaca perasaan saya. Malam sendiri juga lebih berat.

**Pertanyaan Mandarin asli:** 有没有注意到在某些情况下这些声音或者感觉会变得更明显，比如在特定的时间、地点，或者和某些人相处时？

**Respons Mandarin asli:** 我注意到这些声音和感觉在压力大的时候会更明显，尤其是在工作上感到焦虑的时候，比如当任务堆积或者面对一些我不太擅长的项目时，这些声音似乎变得更加难以忽视。有时候，在和一些特别了解我的人，比如家人或很亲密的朋友在一起时，我也会更敏感，可能是因为他们能看穿我的情绪，所以让我觉得无所遁形。晚上独处的时候也会加重这种感觉，可能是因为那时更安静，更容易听见脑海里的声音。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-157 | patient_923 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Apa yang paling sering Anda alami?

**Pasien (adaptasi ringkas):** Saya sedih, mimpi buruk, dan sulit fokus di kelas. Kadang ada suara tajam seperti orang bicara yang bikin cemas, walaupun saya tahu nggak nyata. Pengalaman dikucilkan dulu masih membekas dan saya sering merasa kurang baik.

**Pertanyaan Mandarin asli:** 你好，感谢你来这里和我聊聊。我们先从整体的精神状态开始谈起吧。你最近在情绪上有些什么样的感受？有没有一些特定的情绪一直伴随着你呢？放轻松，我们慢慢聊。

**Respons Mandarin asli:** 最近情绪一直挺低落的，感觉做什么都没有动力。晚上经常做恶梦，睡眠质量很差。有时候上课的时候虽然能听，但就是注意力很难集中。脑子里总会出现一些尖锐的声音，好像有人在讲话。我知道这些声音不是真的，但它们让我更加焦虑。有时候也会觉得周围的人好像在谈论我，这种感觉让我特别不安和孤独。虽然努力去调整心态，但那些压抑感还是挥之不去。我过去在学校有过被孤立的经历，那段时间对我影响挺大的，总觉得自己不够好，做什么都徒劳无功。这种感觉好像从那时起就一直伴随着我，让我的世界变得灰暗了许多。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-158 | patient_923 | dialogue 1 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bersediakah Anda menceritakan pengalaman dikucilkan itu dan pengaruhnya pada Anda?

**Pasien (adaptasi ringkas):** Dulu kalau teman sebangku berbisik dengan orang lain, saya curiga mereka membicarakan saya. Saat istirahat juga merasa nggak ada yang mau duduk bersama. Saya berusaha bergaul dan menjaga nilai, tapi tetap sendirian; lama-lama ada bisikan yang terasa membuat saya makin ditolak.

**Pertanyaan Mandarin asli:** 我能理解这些经历可能给你带来了很大的压力，尤其是曾经在学校被孤立的感受。孤立的经历可能会对一个人的自我认同和信心产生持续的影响。你愿意跟我说说那段时间具体发生了什么吗？它是怎么让你感受到不安或者觉得自己不够好的呢？我们可以一起慢慢地看看这对你目前状态有什么影响。在这个过程中，我会陪着你，一起去梳理和理解这些感觉。

**Respons Mandarin asli:** 当时，我觉得自己被推到了一个无形的圈外。坐在教室里，看到同桌和其他人交头接耳，我总是怀疑他们在谈论我。那种孤立感让我特别不安，午休的时候也没有人愿意和我坐一起。这些经历让我觉得自己好像永远都不够好。为了融入，我试着变得开朗，努力保持成绩，但孤独感一直挥之不去。渐渐地，我开始听到一些不存在的声音，它们不断低语，让我更加感到被排斥。这些经历似乎让我的世界变得灰暗，也影响了我现在的情绪状态，总是压抑难受，很难振作起来。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-159 | patient_923 | dialogue 1 | turn 4

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana pengalaman dikucilkan itu memengaruhi cara Anda melihat diri sendiri dan menghadapi keadaan sekarang?

**Pasien (adaptasi ringkas):** Saya terus merasa kurang baik dan seperti orang luar. Kalau harus bergaul, perasaan dulu muncul lagi, jadi tegang dan nggak berdaya. Saya berusaha mengendalikan, tapi emosi dan suara itu masih sulit dihadapi.

**Pertanyaan Mandarin asli:** 你提到过去在学校被孤立的那段时间对你影响很大，我可以理解这种孤立感对自信心和情绪的打击。经历过这样的情况可能会让人觉得自己与周围格格不入，这种感觉有时会非常强烈。听到那些不存在的声音可能是因为内心积压了很多未处理好的情感，它们试图以某种方式表达出来。从你的描述来看，这些孤立和压抑似乎一直在影响着你的情绪和生活。如果你愿意，我们可以继续探讨这些经历如何改变了你看待自己的方式，以及它们如何让目前的状态变得更加难以应对。在这个过程中，你并不孤单，我会陪伴着你一起去理解这些复杂的情绪。

**Respons Mandarin asli:** 那些被孤立的经历确实影响了我。那段时间，我总感觉自己是局外人，尽管努力想要融入，但一直觉得自己不够好。这种不安感一直留在心里，让我对自己产生了很多怀疑。现在，每当面对人群或需要社交时，那些过去的感觉就会浮现出来，让我感到紧张和无力。我努力去控制，但有时候这些情绪和幻听仍然让我难以应对，仿佛过去的一切都还在纠缠着我，让我的生活变得更加困难。

**Catatan review:** Penjelasan spekulatif sumber bahwa suara berasal dari emosi terpendam dihapus dari pertanyaan adaptasi. Tidak dijadikan fakta klinis.

### MDD-ID-160 | patient_923 | dialogue 1 | turn 6

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Situasi apa yang mengingatkan Anda pada pengalaman dikucilkan? Bagaimana pengaruhnya pada pergaulan Anda?

**Pasien (adaptasi ringkas):** Melihat orang berbisik membuat saya curiga mereka membicarakan saya. Dulu saya sampai bersembunyi di toilet untuk menghindar. Sekarang di tempat baru pun takut ditolak lagi, sementara suara dan perasaan tertekan masih mengganggu.

**Pertanyaan Mandarin asli:** 经历了那段被孤立的时期，你提到每次需要和人群接触时，那些过去的不安和紧张感就会浮现出来。我能理解这些感觉一直伴随着你，让你在面对社交场合时感到很无力。或许我们可以一起来看看，这些过去的经历是如何影响你对自己的看法，尤其是在和别人交流或者参与社交活动的时候。这种反复浮现的感觉有没有具体的场景或者事情让它更加明显？我想了解更多细节，以便更好地帮助你一起处理这些困扰。

**Respons Mandarin asli:** 有时候我觉得那些孤立的经历就像阴影一样笼罩着我。尤其是那种被排斥的感觉，让我总觉得自己不属于任何地方。即使现在想起来，也会不自觉地紧张。我记得很清楚，每次看到同桌和其他同学低声说话，我就会开始怀疑他们在讨论我。这种怀疑慢慢地侵蚀了我的自信，让我开始逃避社交活动，甚至躲到洗手间里以避免面对那些眼神和对话。这些经历让我在需要与人交流时变得更加小心翼翼，总是害怕再被拒绝或忽视。现在，即使在新的环境中，这种不安感依然如影随形，有时候让我觉得无力去面对人群。我努力告诉自己这些都是过去，但幻听和压抑的情绪却总是在提醒着我，好像一切都还没有结束。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-161 | patient_923 | dialogue 2 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Apa yang mengganggu?

**Pasien (adaptasi ringkas):** Masih seperti ada orang bicara padahal nggak ada orang, kadang disertai bunyi tajam. Itu bikin sulit tidur dan fokus di kelas. Saya lemas dan sedih, walaupun sedang berusaha mengikuti saran pengobatan.

**Pertanyaan Mandarin asli:** 你好，我们开始聊聊吧。最近你的心情怎么样？有没有什么让你特别担心或者烦恼的事情呢？

**Respons Mandarin asli:** 最近感觉不太好，还是会听到一些声音，就像有人在讲话，但我知道其实没人。我总是很难入睡，因为那些声音和尖锐的噪音让我觉得心烦意乱。注意力也变得很差，上课的时候很难集中精神，虽然我尽量去听讲。之前提过的过去经历总是在脑子里回放，让我感到孤立无援。我没有对生活有太多的动力，每天都觉得无精打采。虽然有时候觉得情况在好转，但情绪总是不稳定，时不时会感到低落。我努力遵循治疗建议，但幻觉和抑郁依然困扰着我。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-162 | patient_923 | dialogue 2 | turn 14

Label sumber: `present`; waktu: `sleep_or_dream`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana tidur Anda, terutama saat suasana hati sedang buruk? Apa pengaruhnya pada siang hari?

**Pasien (adaptasi ringkas):** Saya sulit tidur, kadang saat memejamkan mata terdengar seperti orang bicara. Sering terbangun dan besoknya capek; dulu saat rumor di sekolah berat saya hampir tiap malam mimpi buruk. Pengalaman mimpi dan kejadian siang terasa bercampur, jadi makin susah fokus.

**Pertanyaan Mandarin asli:** 说到情绪波动，那你的睡眠情况怎么样呢？有没有在压力大或者心情不好的时候，发现自己很难入睡，或者半夜容易醒来？有些人会在这样的情况下失眠，也可能会因为整晚辗转反侧而影响第二天的精神状态。如果你有这种情况，我们可以一起看看有哪些方法能帮你改善。

**Respons Mandarin asli:** 我睡眠确实不太好，尤其是在心情低落的时候。晚上总是很难入睡，有时候刚闭上眼就能听到一些奇怪的声音，好像有人在说话，尽管知道那不是真实的，但还是让我特别紧张。有时半夜会突然惊醒，然后就再也睡不着了。早上起来总觉得特别累，感觉一整晚都没休息好。这种情况在学校谣言最严重的时候更明显，那段时间几乎每天晚上都被噩梦吓醒，梦里的情景和白天发生的事搅在一起，让我很困扰。这些反复的幻觉和缺乏睡眠，让我白天更难集中注意力，只想趴着休息一会儿。

**Catatan review:** Waktu sumber perlu review: sleep_or_dream. Memuat mimpi, suara saat memejamkan mata dan pengalaman siang. Perlu pemisahan terjaga/transisi tidur/mimpi.

### MDD-ID-163 | patient_923 | dialogue 3 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa perubahan perasaan atau tekanan yang Anda alami belakangan ini?

**Pasien (adaptasi ringkas):** Emosi saya masih naik turun dan badan lemas. Kadang malam ada suara tajam seperti orang bicara. Saya berusaha nggak memikirkan hal buruk, tapi tetap sulit; di kelas pun susah konsentrasi.

**Pertanyaan Mandarin asli:** 你好，我是你的心理医生。我们来聊聊你的精神状况吧。最近有没有感到特别的压力或者情绪上有什么明显变化？

**Respons Mandarin asli:** 最近我的情绪波动还是挺大的，经常感到无精打采。有时候，晚上还会听到奇怪的声音，特别尖锐，就像有人在跟我说话一样。我尽量不去想那些不愉快的事情，但它们总是在脑海里徘徊，尤其是夜深人静的时候。这让我觉得很累，每天都像在和自己做斗争似的。平时上课虽然能听，但注意力很难集中，我总感觉力不从心。即使想努力调整状态，也还是无力改变现在这种状况。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-164 | patient_923 | dialogue 3 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seberapa sering suara itu muncul, berapa lama, dan apa yang dikatakan?

**Pasien (adaptasi ringkas):** Beberapa kali seminggu, waktunya nggak tentu, bisa siang atau malam. Biasanya beberapa menit sampai belasan menit. Isinya menyalahkan atau mengkritik saya, terutama saat tertekan, sampai terasa seperti dulu dimarahi guru lagi.

**Pertanyaan Mandarin asli:** 那些奇怪的声音是经常听到吗？每次出现多久？有没有特别的话或者内容你记得比较清楚的？

**Respons Mandarin asli:** 我听到那些声音的时候不算特别频繁，但每周大概有几次。通常它们出现的时间很不固定，有时候晚上，有时候白天，每次持续几分钟到十多分钟。内容多是一些指责或者批评的声音，像是有人在说我做得不好，尤其是在我感到压力大的时候。这些声音让我很不安，就好像又回到了那段被老师训斥的时光，让我觉得无处可逃。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-165 | patient_923 | dialogue 4 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan dan keadaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya sedih, nggak punya semangat, dan sering menunda kegiatan. Tidur buruk dan banyak mimpi buruk; kadang ada suara tajam seperti orang bicara. Susah fokus di kelas dan rasanya seperti ada tekanan yang terus mengikuti saya.

**Pertanyaan Mandarin asli:** 你好，我是这儿的心理医生。我们今天主要聊聊你的精神状况。可以先简单说说你最近的感受和情绪吗？有没有哪些事情让你觉得特别开心或者不开心的？

**Respons Mandarin asli:** 最近，我的情绪一直很低落，常常觉得生活没有动力，做事情也总是拖拉。晚上睡得不好，还会做恶梦，脑子里不时会听到有人讲话的声音，那种尖锐的声音让我特别难受。我注意力也很难集中，上课的时候能听，但总感觉自己心不在焉。虽然我尽量表现得正常，但是这些幻觉和情绪上的波动让我真的感到无能为力。有时候，那些假性幻听和机械性幻听会让我怀疑身边的人是不是都在关注我，好像有一种无形的压力，一直压着我，让我喘不过气来。

**Catatan review:** Istilah pseudo/mechanical hallucination dalam sumber tidak dibawa menjadi jargon pasien; deskripsi pengalaman dipertahankan. Perlu review terminologi sumber.

### MDD-ID-166 | patient_923 | dialogue 4 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seberapa sering suara itu muncul dan seperti apa isinya?

**Pasien (adaptasi ringkas):** Cukup sering, biasanya tajam seperti orang bicara di telinga. Kadang mengulang kata yang nggak bermakna atau membuat saya merasa sedang diperhatikan. Saya jadi gelisah.

**Pertanyaan Mandarin asli:** 你提到会听到一些声音，那这些幻听出现得频繁吗？它们的内容大致是什么，能描述一下吗？

**Respons Mandarin asli:** 这些声音出现得挺频繁的，大多数时候是一种尖锐的声音，好像在我耳边说话。它们有时候会重复一些无意义的话，或者让我觉得有人在注视着我。这些幻听总是让我感觉很不安。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-167 | patient_923 | dialogue 4 | turn 3

Label sumber: `ambiguous`; waktu: `sleep_or_dream`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana tidur Anda dan pengaruhnya pada kegiatan siang hari?

**Pasien (adaptasi ringkas):** Saya sering terbangun dan lama baru bisa tidur lagi. Banyak mimpi menakutkan; kadang dalam mimpi pun ada suara tajam. Siang capek, sulit fokus di kelas, dan nggak berminat apa-apa.

**Pertanyaan Mandarin asli:** 最近的睡眠情况怎么样？有没有发现晚上入睡困难，或者说会经常醒过来呢？这些睡眠问题对你白天的状态有没有影响，比如上课注意力难以集中，或者总是感到疲惫之类的？

**Respons Mandarin asli:** 是的，最近晚上睡得很不好，经常醒来，有时候要很久才能再次入睡。这样让我白天特别累，上课的时候注意力也不集中，总觉得自己像个机器人一样机械地过完一天。我做梦也很多，常常是一些让我感到恐惧的场景。有时甚至在梦中我都能听到那些尖锐的声音，这种感觉真的很压抑。每天起床都觉得没有精神，情绪低落，对什么事情都提不起兴趣，这样持续了有一段时间了。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Waktu sumber perlu review: sleep_or_dream. Suara secara eksplisit disebut dalam mimpi. Label ambiguous dipertahankan; tidak langsung dijadikan halusinasi auditori saat terjaga.

### MDD-ID-168 | patient_923 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang paling membebani perasaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Seperti ada orang bicara di kepala, kadang tajam, sampai susah fokus di kelas. Saya juga mimpi buruk dan kurang tidur, jadi siang nggak bersemangat. Sudah sekitar setengah tahun begini; belum melakukan tindakan negatif, tapi perasaan saya sangat rendah.

**Pertanyaan Mandarin asli:** 你好，我们聊聊你的精神状况吧。最近有什么让你特别烦心或者感到压力大的事吗？

**Respons Mandarin asli:** 最近我感觉有点失控，我的脑子总是能听到一些声音，就像有人在旁边讲话，有时候还很尖锐，让我很难集中注意力。晚上经常做恶梦，睡不好觉，白天就没有动力去做事情，连上课都无法专心。虽然没有做出消极的行为，但总觉得情绪特别低落，一直想不明白自己为什么会这样。这种状态已经持续了半年左右。我觉得一切开始变得越来越灰暗，很难找到让自己开心或者感兴趣的事情。

**Catatan review:** Durasi setengah tahun merujuk keadaan secara umum, bukan onset setiap gejala. Belum melakukan tindakan negatif bukan penyangkalan ide yang spesifik.

### MDD-ID-169 | patient_923 | dialogue 5 | turn 16

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seperti apa suara itu, dan dalam keadaan apa lebih terasa?

**Pasien (adaptasi ringkas):** Kadang samar seperti bisikan, kadang tajam. Paling terasa malam sepi, tapi siang saat sedih atau tertekan juga muncul. Saya gelisah dan sulit memusatkan perhatian pada hal lain.

**Pertanyaan Mandarin asli:** 你提到过脑子里有些声音让你不安，这种情况是经常发生吗？这些声音有什么特点，比如说它们是清晰的对话，还是模糊的声音？有没有特别的情景或者时间段更容易出现这些情况？

**Respons Mandarin asli:** 这些声音有时候是模糊的，像是低语，偶尔也会变得很尖锐。通常在晚上安静的时候最明显，但白天如果我情绪特别低落或压力大时也会出现。它们让我很不安，总觉得有人在耳边说话，让我无法集中精神去做别的事情。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-170 | patient_961 | dialogue 1 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara atau ucapan yang tidak didengar orang lain?

**Pasien (adaptasi ringkas):** Sesekali seperti ada orang bicara padahal di sekitar nggak ada orang. Saya jadi bingung dan nggak tahu kenapa begitu.

**Pertanyaan Mandarin asli:** 我能理解在压力大的情况下，记忆力减退可能让你感到有些沮丧。在这些情况下，大脑有时会出现一些特殊的反应，我想了解一下，你有没有经历过一些不寻常的听觉体验，比如听到别人没有听到的声音或讲话？幻听在极度疲劳或者焦虑时偶尔可能发生，如果你遇到了这样的情况，我们可以进一步探讨，看这是否对你造成困扰。请放心，无论是什么情况，这里都是安全的空间，我们一起慢慢地寻找解决办法。

**Respons Mandarin asli:** 是，我偶尔会听到一些别人没有听到的声音，像是有人在说话，但其实周围没有人。这种情况让我有点困惑，不太确定为什么会这样发生。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-171 | patient_961 | dialogue 2 | turn 11

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain saat cemas? Apa pengaruhnya pada Anda?

**Pasien (adaptasi ringkas):** Kadang saat sangat cemas seperti ada bisikan di telinga atau bunyi latar yang nggak hilang. Pikiran jadi kacau dan sulit fokus. Nggak terus-menerus, tapi kalau muncul saya gelisah seperti akan terjadi hal buruk.

**Pertanyaan Mandarin asli:** 你平时有没有听到过一些别人听不到的声音，尤其是在你感到特别焦虑或者压力大的时候？这些声音会不会影响你的思维或者情绪？

**Respons Mandarin asli:** 是，我确实有过听到别人听不到的声音的情况，特别是在我感到特别焦虑的时候。那种声音就像有人在我耳边低声说话，或者像背景噪音一样挥之不去。这些声音让我的思维变得很混乱，也让我很难集中注意力。我会不停地想这是不是自己内心深处的一种反应，还是纯粹的幻觉。有时候这些声音会伴随着一种强烈的不安感，就像随时可能有什么坏事情发生一样。这种情况并不是一直都有，但一旦出现，会对我的情绪影响很大，让我更加不知所措。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-172 | patient_961 | dialogue 3 | turn 18

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar orang berbicara atau suara lain saat tidak ada sumber yang jelas? Apakah mengganggu?

**Pasien (adaptasi ringkas):** Nggak pernah. Kalau sepi juga nggak tiba-tiba ada suara atau terasa ada orang bicara dengan saya. Jadi nggak ada gangguan seperti itu.

**Pertanyaan Mandarin asli:** 平时有没有听到过一些别人听不到的声音呢？比如说在安静的时候，会不会有声音突然出现，或者在没有人的情况下，感觉有人在和你说话？这些声音有没有影响到你的生活或者让你感到不安呢？我们可以聊聊看这方面的情况。

**Respons Mandarin asli:** 没有听到过别人听不到的声音。安静的时候也没有突然出现的声音，也不觉得有人在和我说话。这方面没什么问题，不会让我感到不安。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-173 | patient_961 | dialogue 4 | turn 11

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar bisikan, musik, atau suara lain yang tidak ada sumbernya?

**Pasien (adaptasi ringkas):** Nggak pernah benar-benar mendengar suara seperti itu. Kalau tertekan, pikiran saya memang kacau, seperti banyak pikiran saling bertengkar. Tapi itu bukan suara yang saya dengar, walaupun tetap mengganggu.

**Pertanyaan Mandarin asli:** 最近有没有经历过幻听呢？有时候在情绪紧张或压力大的时候，大脑可能会制造一些不存在的声音。像是听到一些窃窃私语或者音乐声。这种情况有没有出现过呢？

**Respons Mandarin asli:** 幻听的话，其实我没有真的听到过那种不存在的声音，比如窃窃私语或者音乐声。我知道有些人会有这样的情况，但对我来说，似乎还没有出现。不过，当我情绪紧张或者压力大的时候，我的思维会变得特别混乱，有时候感觉脑子里有很多想法在打架，让我觉得自己像在被拉扯一样，虽然不是幻听，但这种混乱感也挺烦人的。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Banyak pikiran saling bertengkar dibedakan dari benar-benar mendengar suara.

### MDD-ID-174 | patient_961 | dialogue 5 | turn 11

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Saat tegang, pernahkah Anda mendengar suara orang atau bunyi lain tanpa sumber yang jelas?

**Pasien (adaptasi ringkas):** Nggak pernah. Yang saya alami lebih ke perasaan dan tekanan. Kadang suara sekitar terasa menjengkelkan kalau suasana hati buruk, tapi bukan mendengar suara yang nggak ada.

**Pertanyaan Mandarin asli:** 听说有时候紧张或者焦虑的时候心跳会加速，那你在这些时候有没有经历过幻听？比如会不会听到一些不该存在的声音，像是嘈杂的人声或其它声响呢？这种情况什么时候出现比较多？

**Respons Mandarin asli:** 我倒是没有听到过不该存在的声音，像嘈杂的人声或者其他声响这些。我觉得自己的问题更多是在情绪和压力上，不是那种听觉方面的。可能有时候心情不好，会感觉周围声音有点烦，但还不至于出现幻听。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Terganggu suara lingkungan saat suasana hati buruk bukan otomatis halusinasi.

### MDD-ID-175 | patient_984 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan dan keadaan Anda belakangan ini?

**Pasien (adaptasi ringkas):** Kadang masih ada suara seperti orang membicarakan saya, jadi susah fokus dan belajar terganggu. Saya sering sedih, merasa nggak berharga dan hidup nggak berarti, serta kurang tidur. Minum alkohol terasa membuat sedikit santai, tapi saya tahu itu masalah dan ingin mengubah kebiasaan itu.

**Pertanyaan Mandarin asli:** 嗨，你好。今天感觉怎么样？最近情绪上有什么变化吗？我们可以聊聊你的精神状态。

**Respons Mandarin asli:** 我今天感觉还可以，不过有时候还是会听到一些不存在的声音，好像有人在议论我，这让我很困扰。我经常感到情绪低落，有种活着没意思的感觉，而且总是睡不好，晚上老是醒来，白天就觉得特别累。我试过努力集中注意力，但总是因为这些声音分心。学习也受到了影响，我知道这不是正常的状态，但是我控制不住。喝酒好像能稍微让我放松一点，但我知道这不对，也想改掉这个习惯。最近好像更容易想起过去那些不愉快的事，尤其是那段让我感到孤独和困惑的经历，它总是在我脑海里徘徊，让人无法摆脱。这种感觉一直伴随着我，让我的情绪波动很大，时而兴奋时而低落，很难稳定下来。我有时候会觉得自己毫无价值，对未来也没有什么期待。

**Catatan review:** Mengungkap hidup terasa tidak berarti disertai distress dan penggunaan alkohol. Memuat hidup tidak berarti, harga diri rendah dan alkohol. Alkohol adalah laporan coping yang bermasalah, bukan rekomendasi.

### MDD-ID-176 | patient_984 | dialogue 1 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Sejak kapan suara itu muncul, dan kapan paling kuat?

**Pasien (adaptasi ringkas):** Sekitar seminggu lalu. Paling kuat biasanya malam ketika saya nggak bisa tidur. Kalau sepi seperti ada orang terus membicarakan saya, dan itu mengganggu sekali.

**Pertanyaan Mandarin asli:** 关于你听到的那些声音，能不能和我说说它们大概是从什么时候开始出现的？有没有哪个时间段你觉得这些声音特别强烈，比如早上、晚上或者在特定的情况下？我们可以一起看看这个问题。

**Respons Mandarin asli:** 这些声音大概是从一周前开始的，感觉最强烈的时候通常是在晚上。那时候我总是无法入睡，安静下来后就更容易听到，好像有人在不停地议论我，这让我很困扰。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-177 | patient_984 | dialogue 1 | turn 10

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Apakah terus-menerus atau sesekali?

**Pasien (adaptasi ringkas):** Kadang, lebih jelas saat sedih atau banyak tekanan. Seperti orang membicarakan dan menilai saya, kadang ucapannya jelas. Saya tahu nggak nyata, tapi tetap bingung dan takut; musik atau kegiatan lain kadang saya pakai untuk mengalihkan perhatian.

**Pertanyaan Mandarin asli:** 在生活中有没有过听到一些别人没听见的声音？这些声音是偶尔出现还是一直都在呢？想了解一下你有没有经历过类似的情况。

**Respons Mandarin asli:** 是，我有时候会听到一些别人没听见的声音。这些声音不是一直都有，但在我情绪特别低落或者压力大的时候，会更明显一些。感觉好像有人在讨论我，评价我。有时甚至能听到他们说得很清楚，这让我感到困惑和害怕。虽然我知道这些声音不是真的存在，但它们就是会出现在我的脑海里，挥之不去。有时候，我会尽量分散注意力，试着用音乐或者其他事情来压过这些幻听。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-178 | patient_984 | dialogue 2 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Adakah perubahan yang ingin diceritakan?

**Pasien (adaptasi ringkas):** Saya sering sedih dan menangis, merasa nggak berharga. Ada suara seperti orang membicarakan saya; walaupun tahu nggak nyata, tetap sulit diabaikan dan kadang bikin takut. Tidur sering terputus, nafsu makan turun, dan berat badan juga banyak turun.

**Pertanyaan Mandarin asli:** 最近心情怎么样？有没有觉得特别紧张或者情绪上有啥变化？

**Respons Mandarin asli:** 这几天情绪确实不太好，常常感到低落，有时还会无缘无故地哭泣。脑子里总是听到一些不存在的声音，就像有人在背后议论我。我知道这些声音不是真的，但就是控制不住自己去想。我有时觉得很悲观，甚至怀疑自己是不是没什么价值。晚上睡不好，经常醒来，然后就胡思乱想，搞得白天也没精神。体重掉了不少，因为胃口也变差了。我尽量让自己别去想那些事，但情绪还是很难稳定下来。有时候，那些幻听让我觉得特别害怕，总是担心有什么不好的事情会发生。

**Catatan review:** Rendahnya harga diri/keputusasaan dalam konteks gejala berat; perlu skrining. Keluhan berat badan dan harga diri tidak boleh diubah menjadi diagnosis atau kesimpulan risiko otomatis.

### MDD-ID-179 | patient_984 | dialogue 2 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Kapan suara itu biasanya muncul? Adakah keadaan tertentu yang membuatnya lebih jelas?

**Pasien (adaptasi ringkas):** Paling sering saat kesepian atau sedih, misalnya malam sendiri di tempat tidur atau saat tertekan di sekolah. Bersama teman juga kadang muncul, tapi lebih sering saat sepi. Seperti orang membicarakan saya, jadi takut dan cemas.

**Pertanyaan Mandarin asli:** 这些声音一般什么时候出现呢？是在特定的情境下或者某些时间段里更明显吗？

**Respons Mandarin asli:** 那些声音大多是在我感到特别孤独或者情绪低落的时候出现，尤其是晚上一个人躺在床上或者白天在学校压力大的时候。有时跟朋友们待在一起也会突然冒出来，但更常见的是在安静的环境里，当周围没什么声音的时候。这些声音就像有人在背后议论我，尽管我知道它们不是真的，但总是让我感到害怕和焦虑。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-180 | patient_984 | dialogue 2 | turn 10

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti orang berbicara ketika tidak ada orang di sekitar?

**Pasien (adaptasi ringkas):** Belakangan iya, seperti orang bicara di telinga atau membicarakan dan menilai saya, padahal nggak ada orang. Saya jadi bingung dan gelisah.

**Pertanyaan Mandarin asli:** 最近有没有听到一些别人听不到的声音？比如说有人在你耳边讲话或者发出奇怪的声音，但其实周围并没有人？这种情况发生过吗？

**Respons Mandarin asli:** 最近我确实有听到一些别人听不到的声音，感觉就像有人在我耳边讲话，或者有声音在议论和评价我，但实际上周围没有人。这种情况会让我感到困惑和不安。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-181 | patient_984 | dialogue 3 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang paling mengganggu atau membebani Anda belakangan ini?

**Pasien (adaptasi ringkas):** Saya dengar suara seperti orang menilai saya, sering sedih dan menangis sendiri, merasa nggak berharga dan hidup nggak berarti. Tidur buruk dan berat badan turun. Saya minum alkohol beberapa kali seminggu sampai mengganggu tubuh dan hubungan; dua hari lalu masalah perasaan dan belajar bikin semuanya makin berat.

**Pertanyaan Mandarin asli:** 你好，我是这里的心理科医生。很高兴能见到你，别紧张，我们慢慢来聊。先从你的精神状况说起吧，最近有没有什么特别让你担心或者困扰的事情呢？或者有什么让你感到心情很沉重的？你可以随意地跟我说说。

**Respons Mandarin asli:** 最近我总是能听到一些不存在的声音，像是有人在讨论我、评价我。情绪一直很低落，经常独自哭泣，感觉生活没有意义，学习上也遇到了不少问题。有时候觉得自己毫无价值，而且晚上睡不好，总是醒来，还掉了不少体重。我有喝酒的问题，每周都喝好几次，这让我身体不舒服，也影响了跟家人和朋友的关系。两天前因为情感和学习上的事情，感觉变得更糟糕，对我的日常生活影响很大。

**Catatan review:** Mengungkap hidup tidak bermakna disertai gejala psikotik dan penggunaan alkohol. Hidup tidak berarti dan konsumsi alkohol beberapa kali seminggu memerlukan review sensitif; tidak ditambahkan klaim tindakan menyakiti diri.

### MDD-ID-182 | patient_984 | dialogue 4 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Bisa ceritakan yang Anda alami?

**Pasien (adaptasi ringkas):** Saya sedih, sering menangis sendiri, merasa hidup nggak berarti, dan ada suara seperti orang membicarakan saya. Tidur sering terputus dan mimpi buruk. Kadang semangat naik sebentar lalu jatuh lagi; minum alkohol makin sering dan hubungan keluarga makin tegang, walaupun saya ingin berhenti.

**Pertanyaan Mandarin asli:** 嗨，我是这里的医生，你可以叫我李医生。今天我们聊聊你的精神状况吧。最近有没有觉得心情特别紧张或者烦躁的时候？能不能跟我说说？

**Respons Mandarin asli:** 最近，我的精神状况有些不稳定，总是会听到一些不存在的声音，好像有人在背后议论我。感觉很难过，经常独自哭泣，觉得生活没什么意义。睡眠质量也不好，晚上总是频繁醒来，还经常做噩梦。这种情况让我感到非常困扰。我有时会觉得很悲观，无论如何努力都达不到父母的期望，感觉自己毫无价值。还有时候，我会感到莫名的兴奋和精力充沛，但那只是短暂的，很快又会陷入低落。虽然我努力尝试不去喝酒，但这段时间饮酒变得更频繁了，因为这样才能暂时忘掉那些烦心事。不过，这也让我和家人的关系变得更加紧张。我知道这些行为对我没有好处，但似乎无法控制自己。这种状态真的让我很疲惫，也不知该怎么摆脱它。有时候想起来都觉得可怕，像是生活在一个不停打转的漩涡里，每天都在挣扎着想要逃离却无能为力。

**Catatan review:** Mengungkap hidup tidak bermakna/keputusasaan; review risiko. Semangat naik singkat tidak otomatis merupakan episode mania. Alkohol dan keputusasaan dipertahankan untuk review.

### MDD-ID-183 | patient_984 | dialogue 4 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Seberapa jauh orang tua mengetahui keadaan Anda? Dukungan apa yang Anda rasakan?

**Pasien (adaptasi ringkas):** Mereka tahu ada masalah perasaan, tapi saya belum cerita detail soal suara karena takut bikin khawatir atau disalahpahami. Mereka kadang menganggap cuma tekanan belajar. Kami nggak banyak bicara, jadi belum ada dukungan khusus.

**Pertanyaan Mandarin asli:** 你的情况让我非常担心，听起来你经历了很多困难的时刻。我知道和家人的关系紧张会让人很困扰。我想了解一下，你父母对你现在的状况知情吗？他们有没有试图提供什么样的支持或者帮助？

**Respons Mandarin asli:** 他们知道我有一些情绪上的问题，但并不清楚具体的情况。我没有详细告诉他们我的感受和幻听，因为怕他们担心，也不想被误解为是在制造麻烦。他们有时会觉得我是因为学习压力大才这样，所以也没有特别的支持措施。我们之间的沟通其实并不多，他们可能觉得我只是在经历普通的年轻人烦恼。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-184 | patient_984 | dialogue 4 | turn 6

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Dalam keadaan apa Anda lebih terdorong minum alkohol?

**Pasien (adaptasi ringkas):** Kalau tekanan besar, emosi nggak stabil, atau suara terasa nggak tertahankan, saya lebih ingin minum. Rasanya seperti pelarian sebentar. Saya tahu bukan cara yang baik dan berusaha membatasi, tapi kadang dorongannya sulit ditahan.

**Pertanyaan Mandarin asli:** 你提到了喝酒作为一种逃避的方式，虽然我们都知道这可能不是长久之计。能不能说说通常是什么情况下让你选择喝酒呢？比如，你感到压力大或者情绪不稳定的时候会更频繁地喝酒吗？了解这些或许能帮我们找到其他更健康的方式来应对压力和不安。我理解这对于你来说可能是个很敏感的话题，我们一起慢慢来探讨可以怎么更好地帮助你。

**Respons Mandarin asli:** 我通常在压力大或者情绪特别不稳定的时候更容易喝酒。尤其是当我感到无所适从或那些幻听变得难以忍受时，酒精似乎成了一种短暂的逃避方式。我知道这不是个好办法，但那种瞬间的麻痹能让我稍微忘记一些困扰。我会尽量控制自己，但有时候实在太难了，像是一种不由自主的冲动。

**Catatan review:** Penggunaan alkohol sebagai pelarian adalah perilaku yang dilaporkan, bukan strategi yang direkomendasikan.

### MDD-ID-185 | patient_984 | dialogue 5 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `review_required`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana perasaan Anda belakangan ini? Apa yang membuat Anda tertekan?

**Pasien (adaptasi ringkas):** Saya sedih dan tertekan sekali, sering dengar seperti orang menjelekkan saya. Kadang merasa nggak berguna, bahkan pernah terpikir menyakiti diri dan bunuh diri. Tidur buruk dan sering terbangun karena mimpi buruk; rasanya makin berat.

**Pertanyaan Mandarin asli:** 你好，我是这儿的心理医生。咱们先聊聊你的精神状态吧。最近心情怎么样？有没有觉得压力大或者情绪低落？

**Respons Mandarin asli:** 最近确实觉得心情很低落，压力特别大，经常听到一些奇怪的声音，好像有人在背后说我坏话。有时候觉得自己特别没用，甚至想过自残和自杀。晚上睡不好觉，总是做噩梦，然后就醒了，再也睡不着。感觉生活越来越难熬，真的不知道该怎么办了。

**Catatan review:** Mengungkap pikiran menyakiti diri dan bunuh diri secara eksplisit. Ide menyakiti diri dan bunuh diri eksplisit; wajib review sensitif dan tidak masuk batch pelatihan umum tanpa desain yang disetujui.

### MDD-ID-186 | patient_984 | dialogue 5 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Sejak kapan suara itu muncul, seberapa sering, dan apa yang dikatakan?

**Pasien (adaptasi ringkas):** Sekitar seminggu lalu, awalnya sesekali dan sekarang beberapa kali sehari. Seperti orang menjelekkan saya, bilang saya gagal atau nggak layak dicintai. Biasanya saat sendiri, kadang di kelas; saya tahu nggak nyata, tapi takut dan teringat pengalaman dikucilkan dulu.

**Pertanyaan Mandarin asli:** 你说你经常听到一些奇怪的声音，这声音是什么时候开始的？频率如何？能具体说说这些声音的内容吗，比如他们在说什么？

**Respons Mandarin asli:** 那些声音大概一周前开始的，最初只是偶尔听到，现在变得频繁了。声音像是有人在背后说我坏话，议论我，评价我，有时会有一些具体的内容，比如说我是个失败者，不值得被爱之类的。每天都会出现好几次，经常是在我一个人的时候，有时候在课堂上也能听到。我知道这些声音不是真实存在的，但它们还是让我感到很困扰和害怕，就像回到了当年在化学课上那种被孤立和审视的感觉，总觉得身边的人都在关注着我的一举一动。

**Catatan review:** Isi menghina diri berasal dari suara, bukan penilaian sistem terhadap pasien.

### MDD-ID-187 | patient_984 | dialogue 5 | turn 9

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda merasa pusing atau sakit kepala? Seberapa sering dan bagaimana rasanya?

**Pasien (adaptasi ringkas):** Pusing nggak sering, tapi saat tekanan besar kepala terasa kacau. Sesekali sakit seperti ada ikatan ketat di kepala, biasanya saat sedih atau cemas. Suara juga bikin perhatian terpecah; istirahat atau pindah tempat kadang sedikit membantu.

**Pertanyaan Mandarin asli:** 听你说起过学习和情绪的压力，我想了解一下平时有没有出现过头晕或者头痛的情况？有时候，精神上的压力会反映到身体上，这些症状可能是身体在给我们发信号。头晕和头痛可能也是焦虑或情绪困扰的一部分，我们需要留意这些表现。能不能详细说一下这方面的感觉？比如多久出现一次、严重程度怎么样之类的。

**Respons Mandarin asli:** 平时头晕的情况倒是不太常见，但有时候会觉得脑子很混乱，尤其是当压力特别大的时候。可能是一种精神上的疲惫感吧。头痛的话偶尔会有，主要是在那些情绪低落或者焦虑的时候，像是头上紧绷着一圈东西似的。有时候感觉这种疼痛持续不了多久，但在那段时间里会让我更加不安。不过我想这些应该跟我一直以来承受的情绪压力有关，特别是在学业上，老觉得自己做得不够好，有时候脑子里各种声音也让人分心。我试过休息或者换个环境，也许能稍微缓解一下。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-188 | patient_984 | dialogue 5 | turn 18

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana tidur Anda? Apakah suara itu mengganggu istirahat?

**Pasien (adaptasi ringkas):** Saya sulit mulai tidur dan sering terbangun. Suara kecil saja bisa membangunkan, dan suara yang saya dengar itu juga mengganggu istirahat. Siangnya lemas dan pikiran terasa berat.

**Pertanyaan Mandarin asli:** 最近睡眠怎么样？有没有出现过难以入睡或者总是醒来的情况？这些声音会不会也影响到你的休息，让你晚上没法好好睡觉呢？

**Respons Mandarin asli:** 最近晚上入睡挺困难的，经常躺在床上翻来覆去，就是睡不着。就算好不容易睡着了，晚上也总是醒来，特别容易被一点点声音惊醒，那些幻听的声音有时候真的很烦人，让我根本没法好好休息。整个人白天都觉得没精神，脑子也跟浆糊似的。其实我知道要是能睡得好的话，可能白天状态会好一点，但就是控制不了这种情况。

**Catatan review:** Bunyi kecil lingkungan yang membangunkan dan suara halusinasi yang dirujuk pasien dibedakan.

### MDD-ID-189 | patient_984 | dialogue 5 | turn 19

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang sudah Anda coba untuk tidur lebih baik? Bagaimana suara itu memengaruhi tidur Anda?

**Pasien (adaptasi ringkas):** Saya sudah coba musik lembut, tapi belum banyak membantu. Suara itu terasa terus di telinga, bikin susah tidur dan sering terbangun. Saya jadi kesal dan siang capek sekali.

**Pertanyaan Mandarin asli:** 听起来睡眠问题挺困扰你的，翻来覆去睡不着还容易醒。有没有试过放松的方法，比如睡前听点轻音乐或者冥想？这些声音是怎么影响你的入睡的，是一直出现还是偶尔？这样我可以更好地帮你找解决办法。

**Respons Mandarin asli:** 最近睡眠确实成了个大问题。躺床上老是翻来覆去，就是没法入睡，特别是那些幻听的声音老在耳边响，搞得我晚上总醒。这些声音有时候让我很烦，根本休息不好，白天都觉得特别累。其实我试过一些放松的方法，比如听点轻音乐，不过效果不明显，那些声音就像阴魂不散一样，让人很难真正放松下来。

**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.

### MDD-ID-190 | patient_1004 | dialogue 1 | turn 12

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara saat tidak ada orang yang berbicara? Apakah itu membuat Anda tidak nyaman?

**Pasien (adaptasi ringkas):** Nggak pernah mengalami suara seperti itu. Jadi saya juga nggak merasa terganggu atau gelisah karena hal itu.

**Pertanyaan Mandarin asli:** 有没有在没人在说话的情况下听到过声音或者幻听的经历？这种情况会不会让你感到困扰或者不安？

**Respons Mandarin asli:** 没有在没人在说话的情况下听到过声音或者幻听。这种情况没有让我感到困扰或不安。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-191 | patient_1004 | dialogue 2 | turn 18

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar bisikan atau suara yang tidak didengar orang lain? Kapan biasanya muncul?

**Pasien (adaptasi ringkas):** Kadang kalau sangat sepi seperti ada bisikan samar dari jauh, padahal nggak ada orang. Nggak sering, biasanya saat sangat capek atau emosi berubah. Dulu waktu mulai beberapa tahun lalu saya bingung dan gelisah, sekarang agak terbiasa.

**Pertanyaan Mandarin asli:** 那么，我想关心一下你平时有没有听到过一些别人听不到的声音？比如，有没有出现过在安静的时候，听到一些耳语、音乐或者其他无法解释的声音呢？这些现象有时候在压力大或者疲惫的时候也可能发生。如果有类似的情况，请告诉我，我们可以一起来了解原因，并找到合适的方法来应对。记住，我一直都会在这儿陪着你，支持你。

**Respons Mandarin asli:** 有时候在特别安静的环境下，我会听到一些低声的耳语或者模糊不清的声音。感觉像是从远处传来的，但我知道周围并没有人。这种情况不算常见，主要是在我非常疲惫或者情绪波动较大的时候发生。我还记得几年前刚开始出现这些现象时，那种困惑和不安感让我很难受，不过现在已经能稍微习惯一些了。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-192 | patient_1004 | dialogue 3 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti bisikan tanpa sumber yang jelas? Kapan terjadi dan bagaimana sekarang?

**Pasien (adaptasi ringkas):** Dulu saat kuliah pernah, seperti bisikan di telinga yang nggak jelas isinya dan bikin berdebar. Sekarang jauh berkurang, tapi kadang masih muncul saat tertekan atau sendiri memikirkan sesuatu. Latihan relaksasi menurut saya membantu.

**Pertanyaan Mandarin asli:** 有时候，当人们感到特别焦虑或压力很大的时候，可能会出现一些感觉奇怪的情况，比如说听到并不存在的声音。这种经历在医学上被称为“幻听”，是一种让人觉得耳边有声音但实际上没有任何声源的体验。虽然大多数情况下，这种现象可能不会持久，但它确实会让人感到困惑甚至不安。我想了解一下，你是否在平时或者特别紧张的时候，有过类似听到幻听的经历呢？如果有，这种情况通常是在什么样的情境下出现的？了解这方面的信息，也许能帮助我们更好地理解和缓解你的压力反应。

**Respons Mandarin asli:** 嗯，关于幻听，我之前确实有过这样的经历。大概是在大学时期，那种孤立无援的感受让我有时觉得好像有人在耳边低语，但又听不清在说什么，这种时候我会特别心慌。虽然这种情况现在少多了，但偶尔压力大的时候还是会出现，尤其是当我一个人静下来想事情的时候。不过，通过练习一些放松技巧，现在这种情况好多了。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Riwayat lama dengan gejala residual sesekali sekarang; jangan diklasifikasikan ulang sebagai past-only secara otomatis.

### MDD-ID-193 | patient_1004 | dialogue 4 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara seperti orang berbisik? Dalam keadaan apa?

**Pasien (adaptasi ringkas):** Kadang saat sendiri atau emosi nggak stabil, ada bisikan yang nggak jelas. Saya jadi tegang dan merasa ada yang memperhatikan atau membicarakan saya. Walaupun tahu nggak nyata, tetap susah lepas dari gangguannya.

**Pertanyaan Mandarin asli:** 平时会不会有听到一些声音或者耳边有些幻听的情况？这些声音是怎么出现的呢，比如是在你一个人的时候还是在情绪不稳定的时候？

**Respons Mandarin asli:** 有时候在一个人的时候，或者情绪特别不稳定的时候，会有幻听的情况。这些声音往往是模糊不清的，好像有人在低语，但听不清具体内容。这种情况让我感到紧张和不安，因为总觉得周围有人在注视着我或议论我。我知道这些声音并不真实，但还是难以完全摆脱这种困扰。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-194 | patient_1004 | dialogue 4 | turn 15

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Berapa lama suara itu berlangsung? Pernahkah sampai membuat Anda kehilangan kendali?

**Pasien (adaptasi ringkas):** Biasanya saat sendiri atau emosi nggak stabil, seperti bunyi latar orang berbisik yang nggak jelas. Kadang berlangsung beberapa waktu. Bikin tegang dan berdebar, tapi belum sampai kehilangan kendali; lama-lama saya agak terbiasa.

**Pertanyaan Mandarin asli:** 幻听的情况，持续多久呢？有过特别严重的时候吗，比如让你情绪失控或者产生强烈的不安？

**Respons Mandarin asli:** 幻听的情况通常是在我一个人的时候出现，特别是当我情绪不太稳定的时候。这些声音有点像背景噪音，好像有人在低声说话，但内容听不清楚。它们让我感到紧张和不安，因为总觉得背后有人在观察或者讨论我。我知道这些声音是幻觉，但还是会让我心慌。有时候这些声音会持续一段时间，但并没有严重到让我情绪失控。总体来说，虽然偶尔让我烦躁，但慢慢习惯了也能应对。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Durasi sumber tidak spesifik; jangan mengisi angka atau membuat pasien menyatakan tidak tahu tanpa dukungan.

### MDD-ID-195 | patient_1004 | dialogue 4 | turn 17

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda terpikir menyakiti diri atau bunuh diri ketika suara atau rasa sesak muncul?

**Pasien (adaptasi ringkas):** Nggak pernah terpikir menyakiti diri atau bunuh diri. Suara dan sesak memang bikin kesal, tapi saya nggak pernah sampai mempertimbangkan itu.

**Pertanyaan Mandarin asli:** 你在听到这些幻听或者感到胸闷的时候，有没有过想伤害自己的想法？比如说自残或者自杀的念头呢？如果有的话，大概是什么时候开始有这种感觉的？

**Respons Mandarin asli:** 没有过想要伤害自己的想法。我知道有时候感觉不太好，但从来没有真正去考虑过自残或者自杀。我觉得这些幻听和胸闷虽然让我烦躁，但并没有让我走到那一步。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Menyangkal ide menyakiti diri; tidak menyimpulkan risiko keseluruhan atau meniadakan pengalaman suara pada turn sebelumnya.

### MDD-ID-196 | patient_1004 | dialogue 5 | turn 18

Label sumber: `present`; waktu: `past_only`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Bagaimana keadaannya sekarang?

**Pasien (adaptasi ringkas):** Dulu, sekitar empat tahun lalu, kadang ada bisikan seperti menilai atau menyalahkan saya, terutama saat tertekan. Setelah beberapa kali dirawat, suara berangsur hilang dan sekarang praktis nggak mengganggu lagi, termasuk saat stres. Saya merasa keadaan membaik setelah minum olanzapine dan magnesium valproat lepas lambat.

**Pertanyaan Mandarin asli:** 有没有过这样的情况，好像听到一些别人听不到的声音？这些声音有时候会让人感到困扰，特别是在压力大的时候。如果有这样的经历，可以告诉我是哪种情况下比较容易出现。了解这些可能对我们进一步探讨你的情绪状态很有帮助。

**Respons Mandarin asli:** 幻听的情况我在之前有过，那是四年前刚开始出现症状的时候，当时会偶尔听到一些低语声，好像在评论我或者指责我，特别是在情绪紧张或压力大的时候，不过现在已经很少发生了。经过几次住院治疗后，这些声音逐渐消失，现在基本不再困扰我。即使有时候感到压力，也不会再出现那种幻听的情况了。我觉得这可能和药物治疗有一定关系，毕竟在服用奥氮平和丙戊酸镁缓释片之后，我的状态改善了不少。不过，有时候和父亲争执后，会感觉到心里不安，但不会真的听到那些不存在的声音了。

**Catatan review:** Waktu sumber perlu review: past_only. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Kurasi past_only dipertahankan; sumber juga mengatakan sangat jarang lalu praktis tidak muncul. Perlu review nuansa residual. Nama magnesium valproat lepas lambat dan olanzapine memerlukan verifikasi terminologi; manfaat merupakan atribusi pasien.

### MDD-ID-197 | patient_1025 | dialogue 1 | turn 1

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa perubahan perasaan atau pikiran yang paling mengganggu belakangan ini?

**Pasien (adaptasi ringkas):** Sejak nggak terpilih untuk promosi, saya makin curiga pada atasan dan rekan. Kalau mereka berbisik, saya merasa sedang dijelekkan. Malam kadang juga ada suara tanpa sumber yang jelas seperti membicarakan saya, bikin gelisah dan mengganggu pekerjaan serta hidup saya.

**Pertanyaan Mandarin asli:** 嗨，你好，今天我们主要聊聊你的精神状态。最近在情绪、思维或者焦虑方面有什么变化或者困扰吗？

**Respons Mandarin asli:** 最近我感觉自己越来越容易怀疑周围的人，总觉得他们在背后议论我。这种感觉让我很不安，有时候甚至影响到了我的工作和生活。过去，我在工作上非常投入，但自从那次升职没被选上之后，我开始对老板的决定充满了不信任。每当有人在我附近低声交谈，我就立刻认为他们是在说我坏话，特别是当提到老板的时候。这让我经常感到紧张，也让我的脾气变得很不好。我努力想要控制这些念头，但总是无意中陷入怀疑的漩涡。有时候晚上睡觉也听见一些不存在的声音，像是有人在讨论我的事情。这种情况让我非常困扰，让我感觉生活有些失控。我知道这些想法可能不是现实，但它们就是挥之不去。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-198 | patient_1025 | dialogue 1 | turn 2

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Sejak kapan rasa curiga itu muncul? Apa yang Anda alami setelah tidak mendapat promosi?

**Pasien (adaptasi ringkas):** Sejak daftar promosi keluar dan saya nggak terpilih. Saya merasa usaha saya nggak dihargai, lalu mencurigai keputusan atasan dan ucapan rekan. Malam susah tidur dan terasa ada suara samar membicarakan sesuatu; saya makin tegang, mudah marah, dan menjauh dari orang.

**Pertanyaan Mandarin asli:** 能详细说说这些怀疑是什么时候开始的吗？那次升职没选上后，具体发生了什么事情吗？

**Respons Mandarin asli:** 我记得那次怀疑开始是因为我没有被选上升职名单。当时，我感到非常失落，觉得自己明明很努力却没得到认可。这让我对老板的每个决定都充满了怀疑，总觉得他在背后有其他打算。特别是那段时间，我总是回想起会议上的情景，心里一直琢磨是不是哪里做得不够好。随后，跟同事的相处也变得敏感起来，有时候听见他们说话，只要提到老板或者我的名字，就觉得他们在谈论我。这种怀疑一点点地渗透进我的生活，让我越来越紧张和易怒。就连晚上都难以入眠，总感觉有声音在议论着什么，但又不知道具体是什么内容。这些想法不停地困扰着我，让我常常无法正常工作，也逐渐远离了身边的人。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-199 | patient_1025 | dialogue 1 | turn 3

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Selain rasa curiga dan tegang, apa pengaruh keadaan itu pada perasaan dan tidur Anda?

**Pasien (adaptasi ringkas):** Setelah nggak mendapat promosi, saya terus mempertanyakan diri sendiri dan merasa orang menyembunyikan sesuatu. Malam seperti ada suara samar membicarakan saya sampai susah tidur. Saya jadi makin waspada pada semua orang dan mudah merasa diserang.

**Pertanyaan Mandarin asli:** 听上去这段时间你压力很大，尤其在升职后的感觉变化上。除了怀疑和紧张，这种情况对你的工作和生活有没有其他具体的影响，比如情绪或睡眠呢？

**Respons Mandarin asli:** 那次怀疑开始是在升职名单出来之后。当时，我真的很努力，全心全意地投入工作，所以当没选上时，那种失落感像是一把刀子，扎得我心里疼。我开始不断反思是不是自己哪里做得不够好，这种自我怀疑慢慢变成对周围人的不信任。我总觉得老板在背后有别的计划，而且同事们可能也知道些什么，却不告诉我。这些念头一直萦绕在脑海里，尤其是晚上睡觉的时候，总是感觉有人在背后谈论着什么，我甚至能听到一些模糊的声音，像是在说我的事情。那些声音让我整夜难眠，逐渐我就对所有人都产生了戒备心理。即便是小事，也会让我觉得他们在针对我。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Pertanyaan sumber keliru menyebut setelah promosi, padahal pasien tidak terpilih. Adaptasi menghapus asumsi keliru itu.

### MDD-ID-200 | patient_1025 | dialogue 1 | turn 4

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apa yang sudah Anda coba untuk mengurangi kekhawatiran? Adakah yang membantu?

**Pasien (adaptasi ringkas):** Saya coba napas dalam, meditasi, membaca, atau musik. Saat suara muncul saya mengingatkan diri mungkin itu bayangan saya; kadang sedikit membantu, tapi sering masih sulit. Saya juga mencatat perasaan, namun belum menemukan pola yang berguna.

**Pertanyaan Mandarin asli:** 你有没有尝试过一些方法来缓解这些担忧，比如放松练习或者改变思维方式？这种感觉有好转吗？

**Respons Mandarin asli:** 我试过放松练习，像深呼吸和冥想，但感觉帮助不大。晚上听到那些声音的时候，我也试着告诉自己这可能只是我的想象，并努力去转移注意力，比如看看书或者听音乐。有时候稍微有点效果，但大部分时间还是很难摆脱这些怀疑。我还尝试记录下每天的情绪，希望能找出一些规律或触发点，可是目前为止没发现什么特别有用的办法。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-201 | patient_1025 | dialogue 1 | turn 5

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bisa ceritakan suara yang muncul menjelang tidur, serta perasaan atau reaksi tubuh Anda?

**Pasien (adaptasi ringkas):** Seperti bisikan membicarakan saya, samar, tapi kalau terdengar nama saya saya langsung panik. Jantung cepat, tegang, dan telapak tangan berkeringat. Menutup telinga dengan selimut nggak banyak membantu; kadang terasa ada orang lain di kamar.

**Pertanyaan Mandarin asli:** 晚上睡觉听到声音的时候，能描述一下当时的情景吗？比如那些声音听起来像是什么，有没有具体的内容或者场景让你印象深刻？这些声音出现的时候，你会有什么样的感觉或者身体反应吗？

**Respons Mandarin asli:** 晚上睡觉的时候，那些声音总是让我觉得像有人在低声议论着什么，特别是当提到我的名字时，我会感到一阵恐慌。这些声音听起来有点模糊，就像在耳边的低语，内容不太清楚，但我总觉得他们在说我的事情。每次听到这种声音，我都会心跳加速，整个人变得非常紧张，手心出汗。我会努力让自己冷静下来，有时候用被子捂住耳朵，但这样也很难真正摆脱那些声音的干扰。有时候，我甚至感觉房间里好像有其他人存在，这种错觉让我很不安。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-202 | patient_1025 | dialogue 1 | turn 6

Label sumber: `present`; waktu: `sleep_or_dream`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Apakah kepekaan terhadap suara atau perasaan dibicarakan itu juga muncul saat bekerja atau beristirahat pada siang hari?

**Pasien (adaptasi ringkas):** Yang saya alami biasanya saat sudah berbaring mau tidur. Begitu menutup mata seperti ada bisikan membicarakan saya, apalagi kalau terdengar nama saya, saya panik dan berkeringat. Saya coba tutup telinga, tapi tetap susah tenang walaupun tahu mungkin itu bayangan saya.

**Pertanyaan Mandarin asli:** 那些声音带来的紧张感挺明显的，听起来像是议论纷纷，特别是你觉得提到自己名字的时候。通常，这样的情景会让人心跳加快、汗流不止。捂住耳朵、想安静下来却效果有限，那种房间里有其他人存在的感觉更加剧了不安。我建议我们可以深入分析一下这些感受背后的原因，有可能涉及到一些焦虑反应，但具体情况还需要进一步探讨。现在，我想了解一下，在白天工作或者休息的时候，会不会也有类似这种对声音或议论的敏感呢？

**Respons Mandarin asli:** 那些声音出现的时候，我通常已经在床上躺着准备睡觉，但一闭上眼就感觉耳边有人低声议论，尤其当我隐约听到自己的名字时，会突然感到恐慌。这些声音模糊不清，但仿佛总是在讨论我的事情。心跳会加速，手心也开始冒汗，紧张得很。有时候我甚至觉得房间里有别人，让我更不安。我试着用被子捂住耳朵，却依旧难以摆脱这些声音。即便知道可能只是想象，也很难真正放松下来。

**Catatan review:** Waktu sumber perlu review: sleep_or_dream. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Sumber bertanya pengalaman siang, tetapi pasien kembali membahas menjelang tidur. Adaptasi mempertahankan gap ini; label sleep_or_dream tidak diubah menjadi halusinasi saat terjaga.

### MDD-ID-203 | patient_1025 | dialogue 1 | turn 18

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Sejak kapan dan seberapa sering?

**Pasien (adaptasi ringkas):** Mulai nggak lama setelah rapat itu. Awalnya samar, lalu kadang seperti rekan menjelekkan pekerjaan saya, dan sesekali terdengar sangat jelas. Nggak menentu: bisa beberapa kali seminggu atau beberapa kali sehari, lebih sering saat tegang.

**Pertanyaan Mandarin asli:** 有没有平时感到耳边出现过什么声音，是别人听不到的？比如有人在说话或者其他不寻常的声音，这种情况有多久了呢？

**Respons Mandarin asli:** 幻听这事吧，差不多从那次会议后没多久就开始了。我经常感觉耳边有人在说话，特别是在我独自一个人的时候。最开始就是些模糊的声音，后来有几次，我觉得自己好像听见同事在背后议论我，说我工作不行之类的。有时候这些声音会突然变得很清晰，好像就在旁边一样，让人无法忽视。这种情况一直持续着，频率也不太固定，有时候一周几次，有时候一天好几次，特别是心情紧张的时候更容易出现。虽然知道这可能只是幻觉，但每当听到那些声音时，总还是让我很不安。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-204 | patient_1025 | dialogue 1 | turn 21

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda merasa sangat bersemangat, berbicara cepat, atau tidur sedikit tanpa merasa lelah?

**Pasien (adaptasi ringkas):** Nggak, saya nggak pernah merasa sangat bersemangat atau kuat terus tanpa tidur. Saya lebih sering cemas dan tegang, terutama saat suara muncul atau jantung berdebar. Kalau kurang tidur justru keadaan saya terasa nggak baik.

**Pertanyaan Mandarin asli:** 你有没有注意到自己情绪过度兴奋或者狂躁的时候？比如会觉得能量特别多，睡得很少但不觉得累，或者说话特别快、停不下来。这种状态如果有的话，会持续多久呢？

**Respons Mandarin asli:** 狂躁的状态我还真没怎么经历过，我一般不会觉得特别兴奋或者精力过剩。我的情绪更多是偏向紧张和焦虑，就像之前提到的，那些幻听和心跳加快的时候。不过要说到那种能量满满、睡得很少也不觉得累的情况，我倒是没有过。这些年我基本上都是睡眠不足，精神状态时好时坏，有时候工作压力一大就更难受，但没有那种不睡觉还能一直忙不停的情况。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-205 | patient_1025 | dialogue 2 | turn 2

Label sumber: `ambiguous`; waktu: `mixed_or_unclear`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Bagaimana kebiasaan tidur Anda? Apa yang terjadi saat sudah berbaring?

**Pasien (adaptasi ringkas):** Biasanya sekitar jam sepuluh malam, tapi pikiran terus berjalan. Bukan karena lampu atau suara sekitar; begitu memejamkan mata, masalah keluarga dan berbagai suara di kepala membuat saya bingung membedakan kenyataan dan bayangan. Kadang dada terasa sesak dan semalaman nggak tidur.

**Pertanyaan Mandarin asli:** 晚上睡不好确实会让人心情变得更糟，那你平时的睡眠习惯是怎么样的呢？比如你通常几点上床，晚上躺下后会有什么特别的想法吗？有没有什么事情特别影响到你的休息，比如光线、噪音或者心事重重？这些细节都可能对我们理解你的睡眠问题有帮助。

**Respons Mandarin asli:** 晚上我一般十点左右上床，但常常辗转反侧，脑子停不下来。光线和噪音倒没什么，就是一闭上眼就开始想事情。脑子里各种声音让我分不清现实和幻想，特别是对家庭那件事的担忧，总觉得有人在暗中议论我。这种想法一直困扰着我，让我难以入睡。有时候心事重重，压得胸口发闷，整夜难眠。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Waktu sumber perlu review: mixed_or_unclear. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline. Suara di kepala saat memejamkan mata bercampur pikiran/khawatir keluarga. Label ambiguous dan temporal mixed_or_unclear dipertahankan.

### MDD-ID-206 | patient_1025 | dialogue 2 | turn 7

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar ucapan atau suara ketika tidak ada yang sedang berbicara?

**Pasien (adaptasi ringkas):** Nggak. Saya kadang merasa orang membicarakan saya, tapi nggak benar-benar dengar suara. Lebih ke rasa curiga dan nggak aman dengan keadaan sekitar.

**Pertanyaan Mandarin asli:** 听起来，你经历了很多不容易的时刻，我很理解那种持续的烦躁和焦虑。为了更全面地了解你的状况，我想问一下，你平时有没有过幻听的体验，比如听到一些实际上没有人在说的话或者声音？这方面的信息可能会帮助我们更好地了解情况。

**Respons Mandarin asli:** 没有幻听。我有时觉得别人可能在背后议论我，但没听到过什么声音。一直以来，这种感觉主要来自于我对周围环境的怀疑和不安，而不是实际的听觉体验。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-207 | patient_1025 | dialogue 3 | turn 10

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara tanpa sumber yang jelas, termasuk saat sedih atau tertekan?

**Pasien (adaptasi ringkas):** Pernah, tapi nggak sering, biasanya saat sangat tegang atau banyak tekanan. Seperti bisikan yang nggak jelas, kadang terasa rekan menjelekkan saya. Biasanya lewat setelah beberapa waktu; saya mencoba napas dalam atau mengalihkan perhatian.

**Pertanyaan Mandarin asli:** 有没有过听到不真实的声音，特别是在情绪低落或者压力大的时候？这种情况我们称为幻听，即使是很短暂的，我都想了解一下。

**Respons Mandarin asli:** 幻听这种事有过，但不常发生。通常是在我特别紧张或者压力大的时候，会偶尔听到一些模糊的声音，像是有人在低声讨论什么，但我分辨不出具体内容。有时候感觉是公司同事在说我坏话，特别是在我心情很差的时候。这种声音让我很烦躁，就像脑子里有个人一直在喋喋不休，我知道它们可能不是真的，但就是挥之不去。不过这种情况没有持续太久，通常过一阵子就消失了。我尽量用一些技巧来让自己冷静下来，比如深呼吸或者转移注意力。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-208 | patient_1025 | dialogue 4 | turn 21

Label sumber: `denied`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain, termasuk saat tegang atau merasa dikucilkan?

**Pasien (adaptasi ringkas):** Nggak pernah. Saya memang merasa dikucilkan dan curiga pada rekan, tapi bukan mendengar suara. Saat stres kadang berdebar atau sakit kepala, dan saya berusaha mengendalikan pikiran saya.

**Pertanyaan Mandarin asli:** 平时有没有听到一些别人听不到的声音？这些声音是不是在情绪紧张或感觉被孤立的时候更容易出现？

**Respons Mandarin asli:** 没有听到过别人听不到的声音。虽然我对同事总有种被孤立和怀疑的感觉，但这并没有导致我出现幻听。我一直在努力控制自己的情绪和想法，尽量不让这种偏执影响我的生活。不过，每当处于压力大的时候，我确实会感到一些不适，比如心跳加快或者头痛之类的，但这些都是因为紧张造成的，没有涉及到听觉方面的问题。

**Catatan review:** Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer. Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.

### MDD-ID-209 | patient_1025 | dialogue 5 | turn 14

Label sumber: `present`; waktu: `current_or_unspecified`; flag: `not_flagged`. Status: draft.

**Mahasiswa (adaptasi):** Pernahkah Anda mendengar suara yang tidak didengar orang lain? Kapan muncul dan apa pengaruhnya?

**Pasien (adaptasi ringkas):** Kadang saat sangat tegang atau tertekan, seperti orang bicara pelan tapi nggak jelas isinya. Nggak terus-menerus dan pengaruhnya pada keseharian nggak besar, tapi saat itu saya cemas. Karena orang lain nggak dengar, saya kadang bertanya-tanya apa itu cuma kekeliruan saya.

**Pertanyaan Mandarin asli:** 平时会不会有听到一些别人听不到的声音，尤其是在你感到紧张或压力大的时候？这种情况持续多久，会对你的日常生活造成影响吗？

**Respons Mandarin asli:** 嗯，有时候确实会听到一些声音，特别是在我很紧张或者感受到压力的时候。那些声音通常不太清楚，就像是有人在低声说话，但听不清具体在说什么。有时候这些声音会让我觉得更焦虑，不过它们不是一直都有，只是在特别紧张的时刻才会出现。对我的日常生活影响不算很大，但当时确实让我感到不安。有时候，我会怀疑这些声音是不是我的错觉，因为没有其他人能听到，感觉自己被盯着或者被议论的时候，这种情况会更明显。

**Catatan review:** Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.
