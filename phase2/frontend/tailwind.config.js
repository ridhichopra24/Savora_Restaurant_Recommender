/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        aubergine: { DEFAULT: "#3d1f2e", light: "#5a2e44" },
        saffron: { DEFAULT: "#e8a13a", dark: "#c9821c" },
        cream: "#faf6f0",
      },
    },
  },
  plugins: [],
};
