import "dotenv/config";
import http from "node:http";
import cors from "cors";
import express from "express";
import colyseus from "colyseus";
import wsTransportPkg from "@colyseus/ws-transport";
import { WorldRoom } from "./rooms/WorldRoom.js";
import { createLiveKitToken } from "./services/livekit.js";
import { sessionLogger } from "./services/sessionLogger.js";

const { Server } = colyseus;
const { WebSocketTransport } = wsTransportPkg;

const PORT = Number(process.env.PORT || 2567);
const CLIENT_ORIGIN = process.env.CLIENT_ORIGIN || "*";

const app = express();
app.use(cors({ origin: CLIENT_ORIGIN === "*" ? true : CLIENT_ORIGIN }));
app.use(express.json());

app.get("/health", (_req, res) => {
  res.json({
    ok: true,
    service: "psychnurse-playground-server",
    timestamp: new Date().toISOString(),
  });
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
