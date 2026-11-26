/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        paper: '#F8FAF9',
        mist: '#F0F4F2',
        line: '#E4EBE7',
        ink: '#26332E',
        body: '#4A5751',
        muted: '#68756F',
        brand: {
          DEFAULT: '#397B68',
          dark: '#2E6555',
          deep: '#244F43',
          light: '#E8F1ED',
          tint: '#F3F8F5',
        },
        sage: '#A7C4B5',
        warn: '#A87A22',
        warnSoft: '#FBF4E6',
        danger: '#A94B44',
        dangerSoft: '#FBEEEC',
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'Segoe UI', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      boxShadow: {
        card: '0 1px 2px rgba(38,51,46,0.04), 0 1px 3px rgba(38,51,46,0.03)',
        lift: '0 6px 20px -8px rgba(38,51,46,0.16), 0 2px 6px -2px rgba(38,51,46,0.06)',
        pop: '0 16px 40px -16px rgba(38,51,46,0.22)',
      },
      fontSize: {
        '2xs': ['0.6875rem', { lineHeight: '1rem' }],
      },
      animation: {
        'fade-in': 'fadeIn 0.25s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(3px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      },
    },
  },
  plugins: [],
}
