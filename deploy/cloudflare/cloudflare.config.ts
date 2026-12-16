import { bindings, defineConfig } from "cf/config";
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" };

export default defineConfig({
  worker: {
    name: "psychnurse-ai",
    entrypoint,
    compatibilityDate: "2026-12-16",
    compatibilityFlags: ["nodejs_compat"],
    domains: ["psychnurse.ngaskep.web.id"],
    assets: {
      htmlHandling: "auto-trailing-slash",
      notFoundHandling: "none",
      runWorkerFirst: ["/api/*", "/health"],
    },
    observability: {
      enabled: true,
      logs: {
        enabled: true,
        headSamplingRate: 1,
      },
      traces: {
        enabled: true,
        headSamplingRate: 0.2,
      },
    },
    env: {
      ASSETS: bindings.assets(),
      BACKEND_ORIGIN: bindings.text(
        process.env.BACKEND_ORIGIN || "https://api-psychnurse.ngaskep.web.id",
      ),
    },
  },
});
