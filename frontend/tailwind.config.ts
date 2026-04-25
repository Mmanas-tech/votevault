import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0A0A0F",
        surface: "rgba(18, 18, 26, 0.5)",
        elevated: "rgba(28, 28, 40, 0.6)",
        textPrimary: "#F0F0FF",
        textSecondary: "#8888AA"
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        body: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"]
      },
      boxShadow: {
        glow: "0 0 24px color-mix(in srgb, var(--accent) 55%, transparent)"
      }
    }
  },
  plugins: []
} satisfies Config;
