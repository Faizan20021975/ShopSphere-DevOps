import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const projectRoot = dirname(fileURLToPath(import.meta.url));
const appPaths = new Set(["/", "/login", "/cart", "/checkout", "/orders", "/wishlist", "/admin"]);

const storefrontEntry = {
  name: "storefront-entry",
  enforce: "post",
  configureServer(server) {
    server.middlewares.use((request, _response, next) => {
      const requestUrl = request.url || "/";
      const pathname = requestUrl.split("?")[0];
      const isInternalOrAsset = pathname.startsWith("/@") || pathname.startsWith("/src/") || pathname.startsWith("/node_modules/") || pathname.includes(".");
      const isAppPage = appPaths.has(pathname) || (pathname.startsWith("/products/") && !isInternalOrAsset);
      if (isAppPage || (!isInternalOrAsset && pathname !== "/")) {
        request.url = `/storefront.html${requestUrl.slice(pathname.length)}`;
      }
      next();
    });
  },
  generateBundle(_options, bundle) {
    const htmlEntries = Object.entries(bundle).filter(([, output]) =>
      output.type === "asset" && output.fileName.endsWith(".html")
    );
    if (htmlEntries.length !== 1) {
      throw new Error(`Expected one HTML entry, found ${htmlEntries.length}.`);
    }

    const [sourceName, html] = htmlEntries[0];
    delete bundle[sourceName];
    this.emitFile({type: "asset", fileName: "index.html", source: html.source});
  },
};

export default defineConfig({
  plugins: [react(), storefrontEntry],
  server: { port: 5173 },
  build: {
    rollupOptions: {
      input: resolve(projectRoot, "storefront.html"),
      output: {
        entryFileNames: "assets/sf-apparel-[hash].js",
        chunkFileNames: "assets/[name]-[hash].js",
        assetFileNames: assetInfo => assetInfo.name?.endsWith(".css")
          ? "assets/sf-apparel-[hash][extname]"
          : "assets/[name]-[hash][extname]",
      },
    },
  },
});
