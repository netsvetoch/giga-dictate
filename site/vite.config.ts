import react from "@vitejs/plugin-react";
import { createServer, defineConfig, type Plugin, type ViteDevServer } from "vite";

const root = import.meta.dirname;
const base = "/giga-dictate/";
const alias = { "@": `${root}/src` };

// Renders the page into the HTML, so it reads fine without JavaScript.
function prerender(): Plugin {
  let server: ViteDevServer | undefined;
  let dev = false;
  return {
    name: "prerender",
    configureServer(instance) {
      server = instance;
      dev = true;
    },
    async buildStart() {
      server ??= await createServer({
        root,
        base,
        configFile: false,
        resolve: { alias },
        plugins: [react()],
        server: { middlewareMode: true, hmr: false, ws: false },
        appType: "custom",
        logLevel: "error",
      });
    },
    async transformIndexHtml(html, { path }) {
      const { render } = await server!.ssrLoadModule("/src/render.tsx");
      return html.replace("<!--page-->", () => render(path.includes("/ru/") ? "ru" : "en"));
    },
    async closeBundle() {
      if (!dev) await server?.close();
    },
  };
}

export default defineConfig({
  root,
  base,
  resolve: { alias },
  plugins: [react(), prerender()],
  build: {
    outDir: "../docs",
    emptyOutDir: true,
    assetsDir: "app",
    rollupOptions: { input: [`${root}/index.html`, `${root}/ru/index.html`] },
  },
});
