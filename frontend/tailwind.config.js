/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#0D2444', // Dark Navy Blue
          light: '#1A3A6D',
          dark: '#07182F',
        },
        accent: {
          DEFAULT: '#14B8A6', // Teal
          light: '#5EEAD4',
          dark: '#0D9488',
        },
      }
    },
  },
  plugins: [],
}
