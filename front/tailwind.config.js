/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      colors: {
        mundyr: { DEFAULT: '#4D4634', dark: '#3A3428', light: '#6B6050' },
        gold:   { DEFAULT: '#F39200', dark: '#D97E00', light: '#FDB84D' },
        sky:     '#293757',
        steel:   '#707276',
        escadra: '#111224',
        wave:    '#035C6B',
        step:    '#6A653A',
        marun:   '#671318',
        oliva:   '#444A38',
        bg:         '#F7F6F2',
        'bg-muted': '#EFEDE7',
        surface:    '#FFFFFF',
        border:     '#E0DDD5',
        'text-primary':   '#1C1A14',
        'text-secondary': '#5C5A52',
        'text-muted':     '#9B9890',
      },
      borderRadius: {
        DEFAULT: '4px',
        sm: '3px',
        md: '4px',
        lg: '6px',
        xl: '8px',
      },
      boxShadow: {
        card: '0 1px 3px rgba(77,70,52,0.08)',
        'card-hover': '0 4px 12px rgba(77,70,52,0.15)',
      },
      transitionDuration: {
        DEFAULT: '200ms',
      },
    },
  },
  plugins: [],
}