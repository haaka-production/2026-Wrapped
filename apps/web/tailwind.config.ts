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
        background: "#050714",
        surface: "#0b1026",
        accent: {
          violet: "#7c3aed",
          blue: "#3b82f6",
          cyan: "#06b6d4",
        },
      },
    },
  },
  plugins: [],
};

export default config;
