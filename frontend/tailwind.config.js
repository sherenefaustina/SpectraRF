/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#4a90e2',
        secondary: '#50c878',
        danger: '#e74c3c',
        warning: '#f39c12',
      }
    },
  },
  plugins: [],
}