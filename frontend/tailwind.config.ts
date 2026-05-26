import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './app/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './hooks/**/*.{ts,tsx}',
    './lib/**/*.{ts,tsx}',
  ],
  theme: {
    screens: {
      sm: '640px',
      md: '768px',
      lg: '1024px',
      xl: '1280px',
      '2xl': '1536px',
    },
    container: {
      center: true,
      padding: {
        DEFAULT: '1rem',
        sm: '1.5rem',
        lg: '2rem',
      },
    },
    extend: {
      colors: {
        // Insurance domain theme
        brand: {
          50: '#eef5ff',
          100: '#d9e8ff',
          200: '#bcd6ff',
          300: '#8ebcff',
          400: '#5996ff',
          500: '#3273ff',
          600: '#1f55f0',
          700: '#1a42d8',
          800: '#1b39ae',
          900: '#1d3689',
          950: '#152357',
        },
        accent: {
          50: '#f0fdfa',
          500: '#14b8a6',
          600: '#0d9488',
          700: '#0f766e',
        },
        risk: {
          low: '#16a34a',
          medium: '#f59e0b',
          high: '#dc2626',
        },
      },
      spacing: {
        // Guarantee a tap-target token
        tap: '3rem', // 48px
      },
      minHeight: {
        tap: '3rem',
      },
      minWidth: {
        tap: '3rem',
      },
    },
  },
  plugins: [],
};

export default config;
