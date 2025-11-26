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
          50: '#eff6ff',
          100: '#dbeafe',
          200: '#bfdbfe',
          300: '#93c5fd',
          400: '#60a5fa',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
          800: '#1e40af',
          900: '#1e3a8a',
        },
      },
    },
  },
  safelist: [
    // keep common text/bg/border colors & sizes you expect in DB content
    { pattern: /(text|bg|border)-(slate|gray|neutral|red|orange|amber|yellow|lime|green|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-(50|100|200|300|400|500|600|700|800|900)/ },
    { pattern: /(prose|prose-lg|prose-xl|prose-invert)/ },
    { pattern: /(font-(sans|serif|mono)|text-(xs|sm|base|lg|xl|2xl|3xl|4xl|5xl))/ },
    // add more patterns if your CMS injects other utilities (e.g., pt-*, mt-*, rounded-*)
    { pattern: /(p|m|pt|pr|pb|pl|px|py|mt|mr|mb|ml|mx|my)-(0|0\.5|1|1\.5|2|3|4|5|6|8|10|12|16)/ },
    { pattern: /rounded(-(sm|md|lg|xl|2xl|3xl|full))?/ },
  ],
  plugins: [require('@tailwindcss/typography')],
}
