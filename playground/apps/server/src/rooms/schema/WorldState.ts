import { MapSchema, Schema, type } from "@colyseus/schema";

export class Player extends Schema {
  @type("string") sessionId = "";
  @type("string") name = "Tamu";
  @type("string") studentId = "";
  @type("string") role = "mahasiswa"; // "mahasiswa" | "dosen"
  @type("string") avatarId = "student_blue";
  @type("number") x = 0;
  @type("number") y = 0;
  @type("string") direction = "down";
  @type("boolean") isMoving = false;
  @type("string") zoneId = "";
  @type("boolean") isMuted = true;
  @type("boolean") isSpeaking = false;
  @type("boolean") isObserver = false;
}

export class WorldState extends Schema {
  @type("string") mapId = "park";
  @type("string") sessionCode = "LATIHAN-1";
  @type({ map: Player }) players = new MapSchema<Player>();
}
