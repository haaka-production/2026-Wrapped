import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Surfaces: soot, stepped by tone. Neutral 90-95% of the interface.
        ink: {
          950: "#121212",
          900: "#181818",
          800: "#1f1f1f",
          700: "#282828",
          600: "#333333",
        },
        // Text
        bone: {
          50: "#ffffff",
          200: "#cbcbcb",
          400: "#b3b3b3",
          600: "#7c7c7c",
        },
        // The one accent: Spotify-style green. Used for the main action, focus and data highlights.
        ember: {
          DEFAULT: "#1ed760",
          soft: "#3be477",
          deep: "#1db954",
        },
        // Data-only secondary: a neutral, never a second hue.
        frost: {
          DEFAULT: "#bdbdbd",
          deep: "#7d7d7d",
        },
        background: "#121212",
        surface: "#1f1f1f",
      },
      fontFamily: {
        sans: ["var(--font-sans)", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "SFMono-Regular", "monospace"],
        display: ["var(--font-display)", "var(--font-sans)", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      fontSize: {
        // Intentional display scale (fluid).
        "display-xl": ["clamp(5.5rem, 25vw, 21rem)", { lineHeight: "0.95", letterSpacing: "-0.04em" }],
        "display-lg": ["clamp(3.25rem, 11vw, 9.5rem)", { lineHeight: "1", letterSpacing: "-0.035em" }],
        "display-md": ["clamp(2.5rem, 6vw, 5.5rem)", { lineHeight: "1.05", letterSpacing: "-0.03em" }],
        "display-sm": ["clamp(1.875rem, 3.6vw, 3rem)", { lineHeight: "1.02", letterSpacing: "-0.02em" }],
      },
      letterSpacing: {
        meta: "0.14em",
      },
      transitionTimingFunction: {
        // One easing family for the whole product.
        out: "cubic-bezier(0.22, 1, 0.36, 1)",
        "in-out-soft": "cubic-bezier(0.65, 0, 0.35, 1)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        "scan-line": {
          "0%": { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(100%)" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.7s cubic-bezier(0.22,1,0.36,1) both",
        shimmer: "shimmer 2.4s linear infinite",
      },
    },
  },
  plugins: [],
};

export default config;
