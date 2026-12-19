const forms = require('@tailwindcss/forms')

/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: { DEFAULT: '#124F5E', dark: '#0D3D49', light: '#E7F0F2' },
        accent: '#7B1E7A',
        canvas: '#F6F8FA',
        ink: '#1F2937',
        muted: '#6B7280',
      },
      fontFamily: { sans: ['Cairo', 'sans-serif'] },
      boxShadow: { soft: '0 10px 35px rgba(31, 41, 55, .07)' },
      borderRadius: { xl: '1rem' },
    },
  },
  plugins: [forms],
}
