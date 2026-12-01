import {
  ESCORT_DESTINATIONS,
  PRECEPTOR_PROFILE,
  getWardCaseById,
  type EscortDestinationId,
} from "@playground/shared";
import { useGameStore } from "../store/useGameStore";

function getStudentName(): string {
  return useGameStore.getState().profile?.name || "Mahasiswa";
}

export function triggerPreceptorInteraction(): void {
  const store = useGameStore.getState();
  const name = getStudentName();

  if (
    store.storyStep === "report_preceptor" ||
    store.storyStep === "pick_case"
  ) {
    store.openDialogue({
      id: "preceptor_welcome",
      frames: [
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text: `Pagi, ${name}. Selamat datang di shift pagi Bangsal Keperawatan Jiwa.`,
        },
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text: "Sebelum berkeliling, cek Papan Operan dulu ya untuk melihat daftar pasien dan memilih kasus yang mau kamu dampingi hari ini.",
          choices: [
            {
              id: "open_board",
              label: "Buka Papan Operan Kasus",
              tone: "primary",
              onSelect: () => {
                const s = useGameStore.getState();
                s.setStoryStep("pick_case");
                s.openNurseModal("cases");
              },
            },
            {
              id: "later",
              label: "Lihat sekitar dulu",
              tone: "secondary",
              onSelect: () => useGameStore.getState().closeDialogue(),
            },
          ],
        },
      ],
    });
    return;
  }

  if (store.storyStep === "find_patient") {
    store.openDialogue({
      id: "preceptor_reminder_garden",
      frames: [
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text: "Ardi tadi terlihat di Taman Bangsal dekat bangku barat. Lewat pintu Selasar di tengah ruangan saja ya, lalu dekati pelan-pelan.",
          choices: [
            {
              id: "go_garden",
              label: "Siap, menuju Taman Bangsal",
              tone: "primary",
              onSelect: () => useGameStore.getState().closeDialogue(),
            },
            {
              id: "check_record",
              label: "Cek ulang Rekam Medis",
              tone: "secondary",
              onSelect: () => useGameStore.getState().openNurseModal("cases"),
            },
          ],
        },
      ],
    });
    return;
  }

  if (store.storyStep === "escort_patient") {
    const dest = store.escortDestination
      ? ESCORT_DESTINATIONS[store.escortDestination].label
      : "ruang pilihan";
    store.openDialogue({
      id: "preceptor_escort_hint",
      frames: [
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text: `Ardi sedang berjalan bersamamu menuju ${dest}. Ajak ia melangkah santai ke lokasi yang disepakati ya.`,
        },
      ],
    });
    return;
  }

  if (store.storyStep === "return_debrief") {
    store.openDialogue({
      id: "preceptor_post_conference",
      frames: [
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text: `Selamat datang kembali, ${name}. Bagus sekali kamu sudah menghampiri Ardi dan mendengarkan pilihannya dengan tenang.`,
        },
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text: "Mari kita lihat ringkasan alur akhir shift untuk bahan refleksi latihanmu hari ini.",
          choices: [
            {
              id: "open_summary",
              label: "Lihat Ringkasan Akhir Shift",
              tone: "primary",
              onSelect: () => {
                const s = useGameStore.getState();
                s.setStoryStep("free_roam");
                s.openShiftSummary();
              },
            },
          ],
        },
      ],
    });
    return;
  }

  // free_roam
  store.openDialogue({
    id: "preceptor_free_roam",
    frames: [
      {
        speakerKind: "preceptor",
        speakerName: PRECEPTOR_PROFILE.name,
        speakerRole: PRECEPTOR_PROFILE.title,
        text: "Shift pagi untuk kasus Ardi sudah selesai. Kamu bisa berkeliling mengenal bangsal, meninjau catatan kasus, atau mengulang shift dari awal.",
        choices: [
          {
            id: "summary",
            label: "Lihat Ringkasan Shift",
            tone: "primary",
            onSelect: () => useGameStore.getState().openShiftSummary(),
          },
          {
            id: "board",
            label: "Buka Papan Kasus",
            tone: "secondary",
            onSelect: () => useGameStore.getState().openNurseModal("cases"),
          },
          {
            id: "close",
            label: "Lanjut Jelajah",
            tone: "secondary",
            onSelect: () => useGameStore.getState().closeDialogue(),
          },
        ],
      },
    ],
  });
}

export function acceptWardCase(caseId: string): void {
  const wardCase = getWardCaseById(caseId);
  if (!wardCase || wardCase.status !== "available") return;

  const store = useGameStore.getState();
  store.setActiveCase(caseId);
  store.setEscortDestination(null);
  store.setChosenMeetingLocation(null);
  store.setOpeningApproach(null);
  store.setStoryStep("find_patient");
  store.closeNurseModal();

  store.openDialogue({
    id: "preceptor_handover_done",
    frames: [
      {
        speakerKind: "preceptor",
        speakerName: PRECEPTOR_PROFILE.name,
        speakerRole: PRECEPTOR_PROFILE.title,
        text: `Baik, kamu dampingi ${wardCase.patientName} hari ini. Tadi ia bilang ingin cari angin di Taman Bangsal dekat bangku barat.`,
      },
      {
        speakerKind: "preceptor",
        speakerName: PRECEPTOR_PROFILE.name,
        speakerRole: PRECEPTOR_PROFILE.title,
        text: "Lewati pintu Selasar di tengah bangsal, amati dulu kondisinya sebelum menyapa, dan tawarkan pilihan tempat jika ia ingin suasana lebih tenang.",
        choices: [
          {
            id: "go_find",
            label: `Siap, temui ${wardCase.patientName} di Taman`,
            tone: "primary",
            onSelect: () => useGameStore.getState().closeDialogue(),
          },
        ],
      },
    ],
  });
}

export function triggerPatientInteraction(): void {
  const store = useGameStore.getState();
  const activeCase = getWardCaseById(store.activeCaseId);
  if (!activeCase || !activeCase.patientName) return;

  if (store.storyStep === "escort_patient") {
    const destLabel = store.escortDestination
      ? ESCORT_DESTINATIONS[store.escortDestination].label
      : "tempat yang lebih nyaman";
    store.openDialogue({
      id: "ardi_while_escorting",
      frames: [
        {
          speakerKind: "patient",
          speakerName: activeCase.patientName,
          speakerRole: "Pasien Simulasi (Fiktif)",
          text: `Saya ikut dari belakang ya, Sus. Kita jalan pelan-pelan ke ${destLabel}.`,
        },
      ],
    });
    return;
  }

  if (
    store.storyStep === "return_debrief" ||
    store.storyStep === "free_roam"
  ) {
    store.openDialogue({
      id: "ardi_after_session",
      frames: [
        {
          speakerKind: "patient",
          speakerName: activeCase.patientName,
          speakerRole: "Pasien Simulasi (Fiktif)",
          text: "Terima kasih sudah menemani hari ini, Sus. Saya istirahat sebentar di sini dulu ya.",
          choices: [
            {
              id: "close",
              label: "Baik, Pak Ardi. Silakan beristirahat.",
              tone: "primary",
              onSelect: () => useGameStore.getState().closeDialogue(),
            },
            {
              id: "chart",
              label: "Lihat Rekam Medis Singkat",
              tone: "secondary",
              onSelect: () => useGameStore.getState().openNurseModal("cases"),
            },
          ],
        },
      ],
    });
    return;
  }

  // storyStep === "find_patient": Momen Observasi & Sapaan Pembuka
  const name = getStudentName();
  store.openDialogue({
    id: "ardi_approach_opening",
    frames: [
      {
        speakerKind: "narrator",
        speakerName: "Observasi Perawat",
        text: "Ardi duduk sendiri di dekat bangku taman. Ia tampak lelah, bahunya sedikit tegang, dan sesekali menoleh ke sekeliling.",
      },
      {
        speakerKind: "narrator",
        speakerName: "Pilih Sapaan Pembuka",
        text: "Bagaimana kamu membuka percakapan pertama dengan Ardi?",
        choices: [
          {
            id: "greet_calm",
            label: `"Selamat pagi, Pak Ardi. Saya perawat ${name}. Boleh saya menemani sebentar?"`,
            tone: "primary",
            onSelect: () => {
              useGameStore.getState().setOpeningApproach("calm");
              openLocationOfferDialogue("calm");
            },
          },
          {
            id: "greet_direct",
            label: '"Halo Pak Ardi, lagi dengar suara lagi ya? Ayo langsung kita latihan."',
            tone: "secondary",
            onSelect: () => openDirectRecoveryDialogue(),
          },
          {
            id: "peek_chart",
            label: "Intip Catatan Handover dulu",
            tone: "secondary",
            onSelect: () => useGameStore.getState().openNurseModal("cases"),
          },
        ],
      },
    ],
  });
}

function openDirectRecoveryDialogue(): void {
  const store = useGameStore.getState();
  store.openDialogue({
    id: "ardi_direct_pushback",
    frames: [
      {
        speakerKind: "patient",
        speakerName: "Ardi",
        speakerRole: "Pasien Simulasi (Fiktif)",
        text: "...Saya lagi capek, Sus. Belum mau langsung disuruh latihan. Tolong pelan-pelan saja ya.",
      },
      {
        speakerKind: "narrator",
        speakerName: "Respon Perawat",
        text: "Ardi tampak berhati-hati dan menjaga jarak. Perbaiki nada pendekatanmu:",
        choices: [
          {
            id: "recover_calm",
            label: '"Maaf Pak Ardi, saya terlalu terburu-buru. Kita bicara santai sesuai kenyamanan Bapak saja ya."',
            tone: "primary",
            onSelect: () => {
              useGameStore.getState().setOpeningApproach("direct_recovered");
              openLocationOfferDialogue("direct_recovered");
            },
          },
        ],
      },
    ],
  });
}

function openLocationOfferDialogue(style: "calm" | "direct_recovered"): void {
  const store = useGameStore.getState();
  const replyLine =
    style === "calm"
      ? "...Pagi, Sus. Boleh... maaf ya, semalam saya susah tidur lagi karena suara yang memanggil nama saya."
      : "...Iya, tidak apa-apa. Semalam saya memang kurang tidur, jadi agak lelah hari ini.";

  store.openDialogue({
    id: "ardi_location_choice",
    frames: [
      {
        speakerKind: "patient",
        speakerName: "Ardi",
        speakerRole: "Pasien Simulasi (Fiktif)",
        text: replyLine,
      },
      {
        speakerKind: "narrator",
        speakerName: "Tawarkan Pilihan Tempat",
        text: "Ardi mulai bersedia berbicara. Tawarkan pilihan tempat yang nyaman baginya:",
        choices: [
          {
            id: "offer_gazebo",
            label: '"Mau pindah ke Gazebo Barat biar lebih teduh dan agak privat?"',
            tone: "primary",
            onSelect: () => startEscortTo("gazebo_barat"),
          },
          {
            id: "offer_counseling",
            label: '"Kalau Bapak ingin ruang tenang dan tertutup, kita bisa ke Sudut Konseling 1 di dalam."',
            tone: "primary",
            onSelect: () => startEscortTo("konseling_1"),
          },
          {
            id: "stay_garden",
            label: '"Kita ngobrol pelan-pelan di sini saja ya kalau Bapak sudah nyaman di taman."',
            tone: "secondary",
            onSelect: () => {
              const s = useGameStore.getState();
              s.setChosenMeetingLocation("Taman Bangsal (Bangku Barat)");
              openSessionCheckpointDialogue("Taman Bangsal (Bangku Barat)", false);
            },
          },
        ],
      },
    ],
  });
}

function startEscortTo(destId: EscortDestinationId): void {
  const dest = ESCORT_DESTINATIONS[destId];
  const store = useGameStore.getState();
  const reply =
    destId === "gazebo_barat"
      ? "Boleh, Sus. Di gazebo lebih teduh. Saya ikut jalan di belakang ya."
      : "Iya, sepertinya lebih tenang di ruang konseling di dalam. Mari, saya ikut di belakang.";

  store.openDialogue({
    id: `ardi_agree_${destId}`,
    frames: [
      {
        speakerKind: "patient",
        speakerName: "Ardi",
        speakerRole: "Pasien Simulasi (Fiktif)",
        text: reply,
        choices: [
          {
            id: "start_walk",
            label: `Ajak Ardi berjalan ke ${dest.label}`,
            tone: "amber",
            onSelect: () => {
              const s = useGameStore.getState();
              s.setEscortDestination(destId);
              s.setStoryStep("escort_patient");
              s.closeDialogue();
            },
          },
        ],
      },
    ],
  });
}

export function triggerEscortArrival(destId: EscortDestinationId): void {
  const dest = ESCORT_DESTINATIONS[destId];
  const store = useGameStore.getState();
  store.setChosenMeetingLocation(dest.label);
  store.setEscortDestination(null);
  store.startVoiceSession({
    caseId: store.activeCaseId || "ardi_halusinasi",
    patientName: "Ardi",
    locationLabel: dest.label,
    openingPatientLine: dest.arrivalPatientLine,
  });
}

function openSessionCheckpointDialogue(
  locationLabel: string,
  _movedLocation: boolean,
  arrivalLine?: string,
): void {
  const store = useGameStore.getState();
  store.startVoiceSession({
    caseId: store.activeCaseId || "ardi_halusinasi",
    patientName: "Ardi",
    locationLabel,
    openingPatientLine:
      arrivalLine ||
      "Di sini saja tidak apa-apa, Sus. Udaranya segar dan saya cukup nyaman bicara di bangku ini. Bapak atau Ibu mau mulai tanya apa dulu?",
  });
}

export function finishVoiceSessionWithClosingBeat(): void {
  const store = useGameStore.getState();
  store.closeVoiceSession();
  store.openDialogue({
    id: "ardi_session_closing",
    frames: [
      {
        speakerKind: "patient",
        speakerName: "Ardi",
        speakerRole: "Pasien Simulasi (Fiktif)",
        text: "Terima kasih ya, Sus, sudah mau mendengarkan dan memberi pilihan tempat yang nyaman hari ini. Saya istirahat sebentar di sini dulu.",
        choices: [
          {
            id: "back_to_nurse_station",
            label: "Pamit & Kembali ke Nurse Station (Lapor Ns. Rina)",
            tone: "primary",
            onSelect: () => {
              const s = useGameStore.getState();
              s.setEscortDestination(null);
              s.setStoryStep("return_debrief");
              s.closeDialogue();
            },
          },
        ],
      },
    ],
  });
}
