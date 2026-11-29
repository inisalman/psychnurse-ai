import fs from "node:fs";
import path from "node:path";
import type {
  ChatMessage,
  MapId,
  ParticipantLog,
  SessionExport,
  UserRole,
} from "@playground/shared";

interface SessionBucket {
  sessionCode: string;
  participants: Map<string, ParticipantLog>;
  speakingSince: Map<string, number>;
  messages: ChatMessage[];
}

class SessionLogger {
  private sessions = new Map<string, SessionBucket>();
  private logDir = path.resolve(process.cwd(), "session-logs");

  private getOrCreate(sessionCode: string): SessionBucket {
    const normalized = sessionCode.trim().toUpperCase() || "LATIHAN-1";
    let bucket = this.sessions.get(normalized);
    if (!bucket) {
      bucket = {
        sessionCode: normalized,
        participants: new Map(),
        speakingSince: new Map(),
        messages: [],
      };
      this.sessions.set(normalized, bucket);
    }
    return bucket;
  }

  recordJoin(params: {
    sessionCode: string;
    sessionId: string;
    name: string;
    studentId: string;
    role: UserRole;
    mapId: MapId;
  }): void {
    const bucket = this.getOrCreate(params.sessionCode);
    const existing = bucket.participants.get(params.sessionId);
    if (existing) {
      existing.leftAt = null;
      existing.lastMapId = params.mapId;
      return;
    }

    bucket.participants.set(params.sessionId, {
      sessionId: params.sessionId,
      name: params.name,
      studentId: params.studentId,
      role: params.role,
      joinedAt: Date.now(),
      leftAt: null,
      lastMapId: params.mapId,
      lastZoneId: "",
      messageCount: 0,
      totalSpeakingSeconds: 0,
    });
  }

  recordZoneChange(sessionCode: string, sessionId: string, zoneId: string): void {
    const bucket = this.getOrCreate(sessionCode);
    const participant = bucket.participants.get(sessionId);
    if (participant) {
      participant.lastZoneId = zoneId;
    }
  }

  recordSpeakingState(
    sessionCode: string,
    sessionId: string,
    isSpeaking: boolean,
  ): void {
    const bucket = this.getOrCreate(sessionCode);
    const participant = bucket.participants.get(sessionId);
    if (!participant) return;

    const now = Date.now();
    const startedAt = bucket.speakingSince.get(sessionId);

    if (isSpeaking && !startedAt) {
      bucket.speakingSince.set(sessionId, now);
    } else if (!isSpeaking && startedAt) {
      const elapsedSeconds = (now - startedAt) / 1000;
      participant.totalSpeakingSeconds = Number(
        (participant.totalSpeakingSeconds + elapsedSeconds).toFixed(1),
      );
      bucket.speakingSince.delete(sessionId);
    }
  }

  recordMessage(sessionCode: string, message: ChatMessage): void {
    const bucket = this.getOrCreate(sessionCode);
    bucket.messages.push(message);
    const participant = bucket.participants.get(message.senderId);
    if (participant) {
      participant.messageCount += 1;
    }
  }

  recordLeave(sessionCode: string, sessionId: string): void {
    this.recordSpeakingState(sessionCode, sessionId, false);
    const bucket = this.getOrCreate(sessionCode);
    const participant = bucket.participants.get(sessionId);
    if (participant) {
      participant.leftAt = Date.now();
    }
    this.persistSnapshot(sessionCode);
  }

  exportSession(sessionCode: string): SessionExport {
    const bucket = this.getOrCreate(sessionCode);
    return {
      sessionCode: bucket.sessionCode,
      exportedAt: new Date().toISOString(),
      participants: Array.from(bucket.participants.values()),
      messages: bucket.messages,
    };
  }

  exportSessionCsv(sessionCode: string): string {
    const data = this.exportSession(sessionCode);
    const header = [
      "session_code",
      "session_id",
      "name",
      "student_id",
      "role",
      "last_map",
      "last_zone",
      "message_count",
      "speaking_seconds",
      "joined_at",
      "left_at",
    ].join(",");

    const escapeCsv = (value: string | number | null): string => {
      const str = value === null ? "" : String(value);
      return `"${str.replace(/"/g, '""')}"`;
    };

    const rows = data.participants.map((p) =>
      [
        data.sessionCode,
        p.sessionId,
        p.name,
        p.studentId,
        p.role,
        p.lastMapId,
        p.lastZoneId,
        p.messageCount,
        p.totalSpeakingSeconds,
        new Date(p.joinedAt).toISOString(),
        p.leftAt ? new Date(p.leftAt).toISOString() : "",
      ]
        .map(escapeCsv)
        .join(","),
    );

    return [header, ...rows].join("\n");
  }

  persistSnapshot(sessionCode: string): void {
    try {
      fs.mkdirSync(this.logDir, { recursive: true });
      const data = this.exportSession(sessionCode);
      const safeName = data.sessionCode.replace(/[^A-Z0-9_-]/gi, "_");
      const filePath = path.join(this.logDir, `${safeName}.json`);
      fs.writeFileSync(filePath, JSON.stringify(data, null, 2), "utf-8");
    } catch (error) {
      console.warn("[SessionLogger] Gagal menulis snapshot:", error);
    }
  }
}

export const sessionLogger = new SessionLogger();
