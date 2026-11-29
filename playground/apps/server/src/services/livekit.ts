import { AccessToken } from "livekit-server-sdk";

export interface LiveKitTokenResult {
  configured: boolean;
  url: string;
  token: string | null;
  reason?: string;
}

export async function createLiveKitToken(params: {
  roomName: string;
  identity: string;
  displayName: string;
}): Promise<LiveKitTokenResult> {
  const url = process.env.LIVEKIT_URL ?? "";
  const apiKey = process.env.LIVEKIT_API_KEY ?? "";
  const apiSecret = process.env.LIVEKIT_API_SECRET ?? "";

  if (!url || !apiKey || !apiSecret) {
    return {
      configured: false,
      url: "",
      token: null,
      reason:
        "LiveKit belum dikonfigurasi di apps/server/.env (LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET).",
    };
  }

  const at = new AccessToken(apiKey, apiSecret, {
    identity: params.identity,
    name: params.displayName,
    ttl: "2h",
  });

  at.addGrant({
    room: params.roomName,
    roomJoin: true,
    canPublish: true,
    canSubscribe: true,
  });

  const token = await at.toJwt();
  return {
    configured: true,
    url,
    token,
  };
}
