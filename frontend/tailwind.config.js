/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        background: {
          DEFAULT: '#0f172a', // Slate 900
          card: '#1e293b', // Slate 800
        },
        primary: {
          DEFAULT: '#06b6d4', // Cyan 500
          hover: '#0891b2', // Cyan 600
        },
        danger: {
          DEFAULT: '#ef4444', // Red 500
          glow: '#f87171',
        }
      },
      backdropBlur: {
        xs: '2px',
      }
    },
  },
  plugins: [],
}
