export type ShiftStoryStep =
  | "report_preceptor"
  | "pick_case"
  | "find_patient"
  | "escort_patient"
  | "return_debrief"
  | "free_roam";

export type EscortDestinationId = "gazebo_barat" | "konseling_1";

export type OpeningApproachStyle = "calm" | "direct_recovered";

export interface EscortDestinationMeta {
  id: EscortDestinationId;
  label: string;
  section: "indoor" | "outdoor";
  targetTileX: number;
  targetTileY: number;
  arrivalPatientLine: string;
}

export const PRECEPTOR_PROFILE = {
  name: "Ns. Rina",
  title: "Perawat Senior (Preceptor)",
  tileX: 5,
  tileY: 3,
} as const;

export const SELASAR_WAYPOINT = {
  tileX: 17,
  tileY: 16,
} as const;

export const ESCORT_DESTINATIONS: Record<
  EscortDestinationId,
  EscortDestinationMeta
> = {
  gazebo_barat: {
    id: "gazebo_barat",
    label: "Gazebo Barat",
    section: "outdoor",
    targetTileX: 7,
    targetTileY: 28,
    arrivalPatientLine:
      "Di gazebo ini lebih teduh dan tidak terlalu ramai. Saya merasa lebih tenang bicara di sini.",
  },
  konseling_1: {
    id: "konseling_1",
    label: "Sudut Konseling 1",
    section: "indoor",
    targetTileX: 31,
    targetTileY: 5,
    arrivalPatientLine:
      "Ruangannya tenang dan tertutup ya. Saya jadi lebih nyaman untuk bercerita di sini.",
  },
};

export interface StoryObjectiveMeta {
  stepNumber: number;
  totalSteps: number;
  shortTitle: string;
  detail: string;
}

import type { WardCaseDefinition } from "./types.js";

export function getStoryObjectiveMeta(
  step: ShiftStoryStep,
  escortDestination: EscortDestinationId | null,
  activeCase?: WardCaseDefinition | null,
): StoryObjectiveMeta {
  const patientName = activeCase?.patientName || "pasien";
  const areaLabel = activeCase?.npcSpawn?.areaLabel || "bangsal";
  const isOutdoor = activeCase?.npcSpawn?.section !== "indoor";

  switch (step) {
    case "report_preceptor":
      return {
        stepNumber: 1,
        totalSteps: 5,
        shortTitle: "Lapor ke Ns. Rina di Nurse Station",
        detail: "Mulai operan shift pagi sebelum menemui pasien.",
      };
    case "pick_case":
      return {
        stepNumber: 2,
        totalSteps: 5,
        shortTitle: "Pilih kasus pasien di Papan Operan",
        detail: "Tinjau catatan handover dan terima kasus yang tersedia.",
      };
    case "find_patient":
      return {
        stepNumber: 3,
        totalSteps: 5,
        shortTitle: `Temui ${patientName} di ${areaLabel}`,
        detail: isOutdoor
          ? "Lewati pintu Selasar selatan menuju lokasi pasien di taman."
          : "Berjalan ke arah Ruang Aktivitas / TAK dan dekati pasien pelan-pelan.",
      };
    case "escort_patient": {
      const destLabel = escortDestination
        ? ESCORT_DESTINATIONS[escortDestination].label
        : "lokasi pilihan";
      return {
        stepNumber: 4,
        totalSteps: 5,
        shortTitle: `Ajak ${patientName} menuju ${destLabel}`,
        detail: `Berjalan pelan, ${patientName} akan mengikuti dari belakang.`,
      };
    }
    case "return_debrief":
      return {
        stepNumber: 5,
        totalSteps: 5,
        shortTitle: "Kembali ke Ns. Rina untuk refleksi shift",
        detail: "Laporkan hasil pertemuan awal di Nurse Station.",
      };
    case "free_roam":
      return {
        stepNumber: 5,
        totalSteps: 5,
        shortTitle: "Shift selesai: Jelajah bebas bangsal",
        detail: "Anda bisa mengulang shift atau meninjau ruangan lain.",
      };
  }
}
