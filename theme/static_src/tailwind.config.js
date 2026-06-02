/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        '../../templates/**/*.html', // nếu có templates ngoài project
        '../../**/templates/**/*.html', // QUAN TRỌNG: quét core/templates/core/
        '../../**/*.js', // nếu có js
    ],
    theme: {
        extend: {},
    },
    plugins: [
        require('@tailwindcss/forms'),
        require('@tailwindcss/typography'),
        require('@tailwindcss/aspect-ratio'),
        require('daisyui'),
    ],
    daisyui: {
        themes: ['light'],
    },
};
