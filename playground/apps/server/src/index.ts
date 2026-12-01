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
  type TtsCharacter,
} from "./services/elevenlabs.js";

const { Server } = colyseus;
const { WebSocketTransport } = wsTransportPkg;

const PORT = Number(process.env.PORT || 2567);
const CLIENT_ORIGIN = process.env.CLIENT_ORIGIN || "*";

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
    exposedHeaders: ["X-TTS-Provider", "X-TTS-Cache", "X-TTS-Model"],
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

app.post("/api/tts", async (req, res) => {
  const { text, character } = req.body ?? {};
  const normalizedChar: TtsCharacter =
    character === "patient" ? "patient" : "preceptor";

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
