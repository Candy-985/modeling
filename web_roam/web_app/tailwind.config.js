/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        serif: [
          '"Noto Serif SC"',
          '"Source Han Serif SC"',
          '"Songti SC"',
          'STSong',
          'SimSun',
          'serif',
        ],
        kai: ['"STKaiti"', 'KaiTi', '"Kaiti SC"', '"Noto Serif SC"', 'SimSun', 'serif'],
        sans: [
          '"PingFang SC"',
          '"Microsoft YaHei"',
          '"Noto Sans SC"',
          'system-ui',
          'sans-serif',
        ],
      },
      colors: {
        jz: {
          red: '#8f2f22',
          redlight: '#b5483a',
          green: '#2e6b50',
          jade: '#3f8f6d',
          gold: '#c9a25a',
          goldlight: '#e6cf9c',
          ink: '#141a24',
          paper: '#f6efe2',
        },
      },
      boxShadow: {
        glass: '0 10px 40px -12px rgba(8, 14, 26, 0.55)',
      },
    },
  },
  plugins: [],
};
