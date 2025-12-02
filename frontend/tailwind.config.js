/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx}",
    "./components/**/*.{js,ts,jsx,tsx}",
    "./pages/**/*.{js,ts,jsx,tsx}",
    "./src/**/*.{js,ts,jsx,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          white: "#fdfbf7",
          light: "#fbfaf5",
          cream: "#f8f6f0",
          beige: "#f5f1eb",
          brown: {
            50: "#f5f4f2",
            100: "#e7e4e0",
            200: "#d3cec7",
            300: "#b9ada5",
            400: "#9f8c82",
            500: "#846b60",
            600: "#69544d",
            700: "#503f3a",
            800: "#372a27",
            900: "#1e1514",
          },
          accent: {
            warm: "#c97d5f",
            gold: "#d4af6b",
          },
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        serif: ['Merriweather', 'serif'],
      },
      boxShadow: {
        'soft': '0 2px 15px -3px rgba(0, 0, 0, 0.07), 0 10px 20px -2px rgba(0, 0, 0, 0.04)',
        'warm': '0 4px 20px rgba(55, 42, 39, 0.1)',
      },
    },
  },
  plugins: [],
}
