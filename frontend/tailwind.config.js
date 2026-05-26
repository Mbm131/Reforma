/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        reforma: {
          text: "#333333",
          gold: "#FFD700",
          blue: "#4F6EF7",
          sky: "#6EA8FE",
        },
      },
    },
  },
  plugins: [],
};
