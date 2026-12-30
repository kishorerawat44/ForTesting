/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        midnight: {
          DEFAULT: '#07131C',
          800: '#0B1D29',
          700: '#102A3A',
          600: '#16384C',
        },
        gold: {
          DEFAULT: '#C28A2A',
          light: '#D9A94A',
          dark: '#9A6C1F',
        },
        teal: {
          DEFAULT: '#047E75',
          light: '#0AA396',
        },
        feather: {
          green: '#347F2D',
          blue: '#071B70',
        },
        ivory: {
          DEFAULT: '#F3F0E7',
          dark: '#E7E2D3',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
