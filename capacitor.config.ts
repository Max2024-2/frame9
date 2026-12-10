import type { CapacitorConfig } from "@capacitor/cli";

// Frame9 is a server app (auth, database, uploads). The iOS shell is a WebView
// that loads the deployed site, so the address must be set at build time.
const appUrl = process.env.CAP_SERVER_URL ?? process.env.APP_URL ?? "https://frame9.app";

let host = "frame9.app";
try {
  host = new URL(appUrl).host;
} catch {
  // keep the default host; the CLI validates the URL on sync
}

const config: CapacitorConfig = {
  appId: "app.frame9.display",
  appName: "Frame9",
  // Small offline page used only when the server cannot be reached.
  webDir: "ios-web",
  server: {
    url: appUrl,
    cleartext: appUrl.startsWith("http://"),
    allowNavigation: [host],
  },
  ios: {
    contentInset: "never",
    backgroundColor: "#0b0e14",
  },
};

export default config;
