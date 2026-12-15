import { defineConfig } from "@playwright/test";
const server = (port: number, key?: string) => ({
  command:
    "go run ./cmd/server -addr 127.0.0.1:" +
    port +
    " -store outputs/browser-" +
    port +
    (key ? ' -source "$' + key + '"' : ""),
  cwd: "..",
  url: "http://127.0.0.1:" + port,
  timeout: 120000,
});
export default defineConfig({
  testDir: "e2e",
  workers: 1,
  timeout: 30000,
  use: {
    baseURL: "http://127.0.0.1:18910",
    channel: process.env.ACADEMY_CHROME,
    viewport: { width: 1440, height: 900 },
  },
  webServer: [
    server(18910),
    ...(process.env.AOE_PLAYBACK_KOTD4
      ? [server(18911, "AOE_PLAYBACK_KOTD4")]
      : []),
    ...(process.env.ACADEMY_E2E_ZIP ? [server(18912, "ACADEMY_E2E_ZIP")] : []),
    ...(process.env.ACADEMY_OBS ? [server(18913, "ACADEMY_OBS")] : []),
  ],
});
