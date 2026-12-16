import { env } from "cloudflare:workers";

const HOP_BY_HOP_HEADERS = new Set([
  "connection",
  "keep-alive",
  "proxy-authenticate",
  "proxy-authorization",
  "te",
  "trailer",
  "transfer-encoding",
  "upgrade",
]);

function isApiPath(pathname: string): boolean {
  return pathname === "/health" || pathname === "/api" || pathname.startsWith("/api/");
}

function buildUpstreamRequest(request: Request, backendOrigin: string): Request {
  const incomingUrl = new URL(request.url);
  const targetUrl = new URL(`${incomingUrl.pathname}${incomingUrl.search}`, backendOrigin);

  const headers = new Headers();
  for (const [key, value] of request.headers.entries()) {
    const lower = key.toLowerCase();
    if (HOP_BY_HOP_HEADERS.has(lower) || lower === "host") {
      continue;
    }
    headers.set(key, value);
  }
  headers.set("X-Forwarded-Host", incomingUrl.host);
  headers.set("X-Forwarded-Proto", incomingUrl.protocol.replace(":", ""));

  const hasBody = request.method !== "GET" && request.method !== "HEAD";
  return new Request(targetUrl.toString(), {
    method: request.method,
    headers,
    body: hasBody ? request.body : undefined,
    redirect: "manual",
  });
}

function buildProxyResponse(upstream: Response): Response {
  const headers = new Headers();
  for (const [key, value] of upstream.headers.entries()) {
    const lower = key.toLowerCase();
    if (HOP_BY_HOP_HEADERS.has(lower) || lower === "set-cookie") {
      continue;
    }
    headers.append(key, value);
  }

  // Forward Set-Cookie headers cleanly for same-origin session cookies
  const getSetCookie = (upstream.headers as Headers & { getSetCookie?: () => string[] }).getSetCookie;
  if (typeof getSetCookie === "function") {
    for (const cookie of getSetCookie.call(upstream.headers)) {
      headers.append("Set-Cookie", cookie);
    }
  } else {
    const singleCookie = upstream.headers.get("set-cookie");
    if (singleCookie) {
      headers.append("Set-Cookie", singleCookie);
    }
  }

  return new Response(upstream.body, {
    status: upstream.status,
    statusText: upstream.statusText,
    headers,
  });
}

export default {
  async fetch(request: Request): Promise<Response> {
    const url = new URL(request.url);
    const workerEnv = env as {
      ASSETS: Fetcher;
      BACKEND_ORIGIN: string;
    };

    if (isApiPath(url.pathname)) {
      const started = Date.now();
      try {
        const upstreamReq = buildUpstreamRequest(request, workerEnv.BACKEND_ORIGIN);
        const upstreamRes = await fetch(upstreamReq);
        console.log(
          JSON.stringify({
            event: "api_proxy",
            method: request.method,
            path: url.pathname,
            status: upstreamRes.status,
            durationMs: Date.now() - started,
          }),
        );
        return buildProxyResponse(upstreamRes);
      } catch (err) {
        const message = err instanceof Error ? err.message : String(err);
        console.error(
          JSON.stringify({
            event: "api_proxy_error",
            method: request.method,
            path: url.pathname,
            error: message,
            durationMs: Date.now() - started,
          }),
        );
        return Response.json(
          { error: "Backend PsychNurse AI sedang tidak terjangkau. Coba beberapa saat lagi." },
          { status: 502 },
        );
      }
    }

    // Redirect bare /playground to /playground/ so relative assets resolve cleanly
    if (url.pathname === "/playground") {
      return Response.redirect(`${url.origin}/playground/`, 301);
    }

    return workerEnv.ASSETS.fetch(request);
  },
};
