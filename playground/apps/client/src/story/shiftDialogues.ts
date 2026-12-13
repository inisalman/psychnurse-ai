import {
  ESCORT_DESTINATIONS,
  PRECEPTOR_PROFILE,
  WARD_CASES,
  getWardCaseById,
  type EscortDestinationId,
  type WardCaseDefinition,
} from "@playground/shared";
import { useGameStore } from "../store/useGameStore";

function getStudentName(): string {
  return useGameStore.getState().profile?.name || "Mahasiswa";
}

function getActiveOrDefaultCase(): WardCaseDefinition {
  const activeId = useGameStore.getState().activeCaseId;
  return getWardCaseById(activeId) ?? WARD_CASES[0];
}

export function triggerPreceptorInteraction(): void {
  const store = useGameStore.getState();
  const name = getStudentName();
  const activeCase = getActiveOrDefaultCase();
  const patientName = activeCase.patientName || "pasien";
  const areaLabel = activeCase.npcSpawn?.areaLabel || "bangsal";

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
      id: "preceptor_reminder_patient",
      frames: [
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text:
            activeCase.storyBeats?.reminderHint ||
            `${patientName} tadi terlihat di ${areaLabel}. Dekati pelan-pelan ya.`,
          choices: [
            {
              id: "go_patient",
              label: `Siap, menuju ${areaLabel}`,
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
          text: `${patientName} sedang berjalan bersamamu menuju ${dest}. Ajak ia melangkah santai ke lokasi yang disepakati ya.`,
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
          text: `Selamat datang kembali, ${name}. Bagus sekali kamu sudah menghampiri ${patientName} dan mendengarkan pilihannya dengan tenang.`,
        },
        {
          speakerKind: "preceptor",
          speakerName: PRECEPTOR_PROFILE.name,
          speakerRole: PRECEPTOR_PROFILE.title,
          text: "Mari kita lihat ringkasan alur akhir shift dan debrief formatif untuk bahan refleksi latihanmu hari ini.",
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
        text: `Shift pagi untuk kasus ${patientName} (${activeCase.diagnosisLabel}) sudah selesai. Kamu bisa memilih kasus lain di Papan Kasus, meninjau catatan, atau mengulang shift dari awal.`,
        choices: [
          {
            id: "summary",
            label: "Lihat Ringkasan Shift",
            tone: "primary",
            onSelect: () => useGameStore.getState().openShiftSummary(),
          },
          {
            id: "board",
            label: "Buka Papan Kasus (Pilih Pasien Lain)",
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

  const areaLabel = wardCase.npcSpawn?.areaLabel || "bangsal";
  const isOutdoor = wardCase.npcSpawn?.section !== "indoor";

  store.openDialogue({
    id: "preceptor_handover_done",
    frames: [
      {
        speakerKind: "preceptor",
        speakerName: PRECEPTOR_PROFILE.name,
        speakerRole: PRECEPTOR_PROFILE.title,
        text:
          wardCase.storyBeats?.handoverHint ||
          `Baik, kamu dampingi ${wardCase.patientName} hari ini di ${areaLabel}.`,
      },
      {
        speakerKind: "preceptor",
        speakerName: PRECEPTOR_PROFILE.name,
        speakerRole: PRECEPTOR_PROFILE.title,
        text: isOutdoor
          ? "Lewati pintu Selasar di tengah bangsal, amati dulu kondisinya sebelum menyapa, dan tawarkan pilihan tempat jika ia ingin suasana lebih tenang."
          : "Amati dulu kondisinya sebelum menyapa, bangun suasana yang hangat tanpa membandingkan, dan tawarkan pilihan tempat bila ia ingin suasana lebih privat.",
        choices: [
          {
            id: "go_find",
            label: `Siap, temui ${wardCase.patientName} di ${areaLabel}`,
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

  const patientName = activeCase.patientName;
  const beats = activeCase.storyBeats;
  const salutation = activeCase.salutation || patientName;

  if (store.storyStep === "escort_patient") {
    const destLabel = store.escortDestination
      ? ESCORT_DESTINATIONS[store.escortDestination].label
      : "tempat yang lebih nyaman";
    store.openDialogue({
      id: "patient_while_escorting",
      frames: [
        {
          speakerKind: "patient",
          speakerName: patientName,
          speakerRole: "Pasien Simulasi (Fiktif)",
          text: `Saya ikut dari belakang ya, Ners. Kita jalan pelan-pelan ke ${destLabel}.`,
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
      id: "patient_after_session",
      frames: [
        {
          speakerKind: "patient",
          speakerName: patientName,
          speakerRole: "Pasien Simulasi (Fiktif)",
          text:
            beats?.afterSessionLine ||
            "Terima kasih sudah menemani hari ini, Ners. Saya istirahat sebentar di sini dulu ya.",
          choices: [
            {
              id: "close",
              label:
                beats?.afterSessionReplyLabel ||
                `Baik, ${salutation}. Silakan beristirahat.`,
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
  const calmGreeting = (
    beats?.calmGreetingTemplate ||
    `"Selamat pagi, ${salutation}. Saya perawat {studentName}. Boleh saya menemani sebentar?"`
  ).replace("{studentName}", name);

  store.openDialogue({
    id: "patient_approach_opening",
    frames: [
      {
        speakerKind: "narrator",
        speakerName: "Observasi Perawat",
        text:
          beats?.observationLine ||
          `${patientName} tampak duduk sendiri dan sedikit tegang.`,
      },
      {
        speakerKind: "narrator",
        speakerName: "Pilih Sapaan Pembuka",
        text: `Bagaimana kamu membuka percakapan pertama dengan ${patientName}?`,
        choices: [
          {
            id: "greet_calm",
            label: calmGreeting,
            tone: "primary",
            onSelect: () => {
              useGameStore.getState().setOpeningApproach("calm");
              openLocationOfferDialogue("calm");
            },
          },
          {
            id: "greet_direct",
            label:
              beats?.directGreetingLabel ||
              `"Halo ${salutation}, ayo langsung kita mulai latihan sekarang."`,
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
  const activeCase = getActiveOrDefaultCase();
  const patientName = activeCase.patientName || "Pasien";
  const salutation = activeCase.salutation || patientName;
  const beats = activeCase.storyBeats;

  store.openDialogue({
    id: "patient_direct_pushback",
    frames: [
      {
        speakerKind: "patient",
        speakerName: patientName,
        speakerRole: "Pasien Simulasi (Fiktif)",
        text:
          beats?.directPushbackLine ||
          "...Saya belum siap langsung latihan, Ners. Tolong pelan-pelan saja ya.",
      },
      {
        speakerKind: "narrator",
        speakerName: "Respon Perawat",
        text: `${patientName} tampak berhati-hati dan menjaga jarak. Perbaiki nada pendekatanmu:`,
        choices: [
          {
            id: "recover_calm",
            label:
              beats?.directRecoveryLabel ||
              `"Maaf ${salutation}, saya terlalu terburu-buru. Kita bicara santai sesuai kenyamanan saja ya."`,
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
  const activeCase = getActiveOrDefaultCase();
  const patientName = activeCase.patientName || "Pasien";
  const beats = activeCase.storyBeats;
  const areaLabel = activeCase.npcSpawn?.areaLabel || "Bangsal Jiwa";
  const isFemale = (activeCase.patientGender || "").toLowerCase() === "perempuan";
  const pronoun = isFemale ? "Mbak" : "Bapak";

  const replyLine =
    style === "calm"
      ? beats?.calmReplyLine || "...Pagi, Ners. Boleh, kita bicara pelan-pelan saja."
      : beats?.directRecoveredReplyLine ||
        "...Iya, tidak apa-apa, Ners. Kita ngobrol pelan-pelan saja.";

  store.openDialogue({
    id: "patient_location_choice",
    frames: [
      {
        speakerKind: "patient",
        speakerName: patientName,
        speakerRole: "Pasien Simulasi (Fiktif)",
        text: replyLine,
      },
      {
        speakerKind: "narrator",
        speakerName: "Tawarkan Pilihan Tempat",
        text: `${patientName} mulai bersedia berbicara. Tawarkan pilihan tempat yang nyaman baginya:`,
        choices: [
          {
            id: "offer_gazebo",
            label: '"Mau pindah ke Gazebo Barat biar lebih teduh dan agak privat?"',
            tone: "primary",
            onSelect: () => startEscortTo("gazebo_barat"),
          },
          {
            id: "offer_counseling",
            label: `"Kalau ${pronoun} ingin ruang tenang dan tertutup, kita bisa ke Sudut Konseling 1 di dalam."`,
            tone: "primary",
            onSelect: () => startEscortTo("konseling_1"),
          },
          {
            id: "stay_here",
            label:
              beats?.stayLocationChoiceLabel ||
              `"Kita ngobrol pelan-pelan di ${areaLabel} saja ya kalau sudah nyaman di sini."`,
            tone: "secondary",
            onSelect: () => {
              const s = useGameStore.getState();
              s.setChosenMeetingLocation(areaLabel);
              openSessionCheckpointDialogue(
                areaLabel,
                false,
                beats?.stayLocationOpeningLine,
              );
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
  const activeCase = getActiveOrDefaultCase();
  const patientName = activeCase.patientName || "Pasien";
  const reply =
    destId === "gazebo_barat"
      ? "Boleh, Ners. Di gazebo lebih teduh. Saya ikut jalan di belakang ya."
      : "Iya, sepertinya lebih tenang di ruang konseling di dalam. Mari, saya ikut di belakang.";

  store.openDialogue({
    id: `patient_agree_${destId}`,
    frames: [
      {
        speakerKind: "patient",
        speakerName: patientName,
        speakerRole: "Pasien Simulasi (Fiktif)",
        text: reply,
        choices: [
          {
            id: "start_walk",
            label: `Ajak ${patientName} berjalan ke ${dest.label}`,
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
  const activeCase = getActiveOrDefaultCase();
  store.setChosenMeetingLocation(dest.label);
  store.setEscortDestination(null);
  store.startVoiceSession({
    caseId: activeCase.id,
    patientName: activeCase.patientName || "Pasien",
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
  const activeCase = getActiveOrDefaultCase();
  store.startVoiceSession({
    caseId: activeCase.id,
    patientName: activeCase.patientName || "Pasien",
    locationLabel,
    openingPatientLine:
      arrivalLine ||
      activeCase.storyBeats?.stayLocationOpeningLine ||
      "Di sini saja tidak apa-apa, Ners. Saya cukup nyaman bicara di sini. Ners mau mulai tanya apa dulu?",
  });
}

export function finishVoiceSessionWithClosingBeat(): void {
  const store = useGameStore.getState();
  const activeCase = getActiveOrDefaultCase();
  const patientName = activeCase.patientName || "Pasien";
  store.closeVoiceSession();
  store.openDialogue({
    id: "patient_session_closing",
    frames: [
      {
        speakerKind: "patient",
        speakerName: patientName,
        speakerRole: "Pasien Simulasi (Fiktif)",
        text:
          activeCase.storyBeats?.closingPatientLine ||
          "Terima kasih ya, Ners, sudah mau mendengarkan dan memberi pilihan tempat yang nyaman hari ini. Saya istirahat sebentar di sini dulu.",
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
