import "dotenv/config";
import http from "node:http";
import cors from "cors";
import express from "express";
import colyseus from "colyseus";
import wsTransportPkg from "@colyseus/ws-transport";
import { WorldRoom } from "./rooms/WorldRoom.js";
import { createLiveKitToken } from "./services/livekit.js";
import { sessionLogger } from "./services/sessionLogger.js";
import {
  ElevenLabsError,
  getElevenLabsStatus,
  synthesizeElevenLabsSpeech,
  transcribeElevenLabsSpeech,
  type TtsCharacter,
} from "./services/elevenlabs.js";

const { Server } = colyseus;
const { WebSocketTransport } = wsTransportPkg;

const PORT = Number(process.env.PORT || 2567);
const CLIENT_ORIGIN = process.env.CLIENT_ORIGIN || "*";
const PSYCHNURSE_SIM_URL = (
  process.env.PSYCHNURSE_SIM_URL || "http://127.0.0.1:8765"
).replace(/\/+$/, "");

const app = express();
const allowedOrigins =
  CLIENT_ORIGIN === "*"
    ? true
    : Array.from(
        new Set([
          CLIENT_ORIGIN,
          "http://localhost:5173",
          "http://127.0.0.1:5173",
        ]),
      );
app.use(
  cors({
    origin: allowedOrigins,
    exposedHeaders: [
      "X-TTS-Provider",
      "X-TTS-Cache",
      "X-TTS-Model",
      "X-STT-Provider",
      "X-STT-Model",
    ],
  }),
);
app.use(express.json());

app.get("/health", (_req, res) => {
  res.json({
    ok: true,
    service: "psychnurse-playground-server",
    timestamp: new Date().toISOString(),
  });
});

app.get("/api/tts/status", (_req, res) => {
  res.json(getElevenLabsStatus());
});

app.get("/api/stt/status", (_req, res) => {
  res.json(getElevenLabsStatus());
});

async function proxySimRequest(
  path: string,
  method: "GET" | "POST",
  body?: unknown,
  timeoutMs = 35_000,
): Promise<{ status: number; data: Record<string, unknown> }> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(`${PSYCHNURSE_SIM_URL}${path}`, {
      method,
      headers: method === "POST" ? { "Content-Type": "application/json" } : undefined,
      body: method === "POST" ? JSON.stringify(body ?? {}) : undefined,
      signal: controller.signal,
    });
    const text = await response.text();
    let parsed: Record<string, unknown> = {};
    try {
      parsed = text ? (JSON.parse(text) as Record<string, unknown>) : {};
    } catch {
      parsed = { error: text || "Respons simulator tidak valid." };
    }
    return { status: response.status, data: parsed };
  } finally {
    clearTimeout(timer);
  }
}

app.get("/api/sim/status", async (_req, res) => {
  try {
    const result = await proxySimRequest("/api/status", "GET", undefined, 3_000);
    if (result.status >= 200 && result.status < 300) {
      res.json({
        connected: true,
        simUrl: PSYCHNURSE_SIM_URL,
        ...result.data,
      });
      return;
    }
    res.json({
      connected: false,
      simUrl: PSYCHNURSE_SIM_URL,
      error: `Status HTTP ${result.status}`,
    });
  } catch {
    res.json({
      connected: false,
      simUrl: PSYCHNURSE_SIM_URL,
      error: "Backend PsychNurse AI belum aktif.",
    });
  }
});

app.post("/api/sim/create", async (req, res) => {
  try {
    const result = await proxySimRequest("/api/create", "POST", req.body);
    res.status(result.status).json(result.data);
  } catch (error) {
    console.error("[SimProxy] /api/sim/create error:", error);
    res.status(503).json({
      error: "Simulator PsychNurse AI tidak terjangkau.",
      code: "sim_unreachable",
    });
  }
});

app.post("/api/sim/load", async (req, res) => {
  try {
    const result = await proxySimRequest("/api/load", "POST", req.body);
    res.status(result.status).json(result.data);
  } catch (error) {
    console.error("[SimProxy] /api/sim/load error:", error);
    res.status(503).json({
      error: "Simulator PsychNurse AI tidak terjangkau.",
      code: "sim_unreachable",
    });
  }
});

app.post("/api/sim/action", async (req, res) => {
  try {
    const result = await proxySimRequest("/api/action", "POST", req.body);
    res.status(result.status).json(result.data);
  } catch (error) {
    console.error("[SimProxy] /api/sim/action error:", error);
    res.status(503).json({
      error: "Simulator PsychNurse AI tidak terjangkau.",
      code: "sim_unreachable",
    });
  }
});

app.post("/api/tts", async (req, res) => {
  const { text, character } = req.body ?? {};
  const normalizedChar: TtsCharacter =
    character === "patient_sari"
      ? "patient_sari"
      : character === "patient_ardi" || character === "patient"
        ? "patient_ardi"
        : "preceptor";

  if (typeof text !== "string" || !text.trim()) {
    res.status(400).json({ error: "Field text wajib diisi." });
    return;
  }

  try {
    const result = await synthesizeElevenLabsSpeech({
      text,
      character: normalizedChar,
    });
    res.setHeader("Content-Type", result.contentType);
    res.setHeader("Cache-Control", "private, max-age=3600");
    res.setHeader("X-TTS-Provider", "elevenlabs");
    res.setHeader("X-TTS-Cache", result.cached ? "HIT" : "MISS");
    res.setHeader("X-TTS-Model", result.modelId);
    res.send(result.audio);
  } catch (error) {
    if (error instanceof ElevenLabsError) {
      res.status(error.statusCode).json({
        error: error.message,
        code: error.code,
      });
      return;
    }
    console.error("[ElevenLabs] Unexpected TTS error:", error);
    res.status(500).json({
      error: "Terjadi kendala saat membuat audio ElevenLabs.",
      code: "internal_error",
    });
  }
});

app.post(
  "/api/stt",
  express.raw({
    type: ["audio/*", "application/octet-stream"],
    limit: "15mb",
  }),
  async (req, res) => {
    const audioBuffer = Buffer.isBuffer(req.body) ? req.body : Buffer.alloc(0);
    if (audioBuffer.length === 0) {
      res.status(400).json({
        error: "Audio rekaman kosong atau format tidak didukung.",
        code: "empty_audio",
      });
      return;
    }

    const mimeType =
      String(req.headers["x-audio-mime"] || req.headers["content-type"] || "")
        .trim() || "audio/webm";
    const languageCode =
      typeof req.query.lang === "string" && req.query.lang.trim()
        ? req.query.lang.trim()
        : "ind";

    try {
      const result = await transcribeElevenLabsSpeech({
        audio: audioBuffer,
        mimeType,
        languageCode,
      });
      res.setHeader("X-STT-Provider", "elevenlabs");
      res.setHeader("X-STT-Model", result.modelId);
      res.json({
        text: result.text,
        languageCode: result.languageCode,
        modelId: result.modelId,
        provider: "elevenlabs",
      });
    } catch (error) {
      if (error instanceof ElevenLabsError) {
        res.status(error.statusCode).json({
          error: error.message,
          code: error.code,
        });
        return;
      }
      console.error("[ElevenLabs] Unexpected STT error:", error);
      res.status(500).json({
        error: "Terjadi kendala saat mentranskripsi audio.",
        code: "internal_error",
      });
    }
  },
);

app.post("/api/livekit-token", async (req, res) => {
  const { roomName, identity, displayName } = req.body ?? {};
  if (!roomName || !identity) {
    res.status(400).json({ error: "roomName dan identity wajib diisi." });
    return;
  }

  try {
    const result = await createLiveKitToken({
      roomName: String(roomName),
      identity: String(identity),
      displayName: String(displayName || identity),
    });
    res.json(result);
  } catch (error) {
    console.error("[LiveKit] Token error:", error);
    res.status(500).json({ error: "Gagal membuat token LiveKit." });
  }
});

app.get("/api/sessions/:sessionCode/export", (req, res) => {
  const expectedPasscode = process.env.LECTURER_PASSCODE || "DOSEN2026";
  const providedPasscode =
    String(req.headers["x-lecturer-passcode"] || req.query.passcode || "").trim();

  if (providedPasscode !== expectedPasscode) {
    res.status(403).json({ error: "Akses ditolak: khusus role Dosen." });
    return;
  }

  const sessionCode = String(req.params.sessionCode || "LATIHAN-1");
  const format = String(req.query.format || "json").toLowerCase();

  if (format === "csv") {
    const csv = sessionLogger.exportSessionCsv(sessionCode);
    res.setHeader("Content-Type", "text/csv; charset=utf-8");
    res.setHeader(
      "Content-Disposition",
      `attachment; filename="evaluasi-${sessionCode}.csv"`,
    );
    res.send(csv);
    return;
  }

  res.json(sessionLogger.exportSession(sessionCode));
});

app.use(
  (
    err: { type?: string; status?: number; message?: string },
    _req: express.Request,
    res: express.Response,
    next: express.NextFunction,
  ) => {
    if (err?.type === "entity.too.large") {
      res.status(413).json({
        error: "Ukuran rekaman audio terlalu besar (maksimal 12 MB).",
        code: "audio_too_large",
      });
      return;
    }
    if (err && typeof err.status === "number") {
      res.status(err.status).json({
        error: err.message || "Permintaan tidak valid.",
        code: "bad_request",
      });
      return;
    }
    next(err);
  },
);

const httpServer = http.createServer(app);

const gameServer = new Server({
  transport: new WebSocketTransport({
    server: httpServer,
  }),
});

gameServer.define("world", WorldRoom).filterBy(["mapId", "sessionCode"]);

httpServer.listen(PORT, () => {
  console.log(`[Playground Server] Aktif di http://localhost:${PORT}`);
});
