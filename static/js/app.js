/**
 * app.js - The Pitch Visualizer (Client-side Interactivity)
 *
 * - Live sentence/character counting in the textarea
 * - Form submit loading state with progress messages
 */

document.addEventListener('DOMContentLoaded', () => {
    // Textarea live stats
    const textarea = document.getElementById('narrative');
    const sentenceCount = document.getElementById('sentenceCount');
    const charCount = document.getElementById('charCount');

    if (textarea && sentenceCount && charCount) {
        const updateCounts = () => {
            const text = textarea.value.trim();
            const chars = text.length;

            const sentences = text
                ? text.split(/[.!?]+/).filter(s => s.trim().length > 5).length
                : 0;

            sentenceCount.textContent = `${sentences} sentence${sentences !== 1 ? 's' : ''} detected`;
            charCount.textContent = `${chars} character${chars !== 1 ? 's' : ''}`;

            if (sentences >= 3) {
                sentenceCount.style.color = '#4ade80';
            } else if (sentences >= 1) {
                sentenceCount.style.color = '#fbbf24';
            } else {
                sentenceCount.style.color = '';
            }
        };

        textarea.addEventListener('input', updateCounts);
        updateCounts();
    }

    // Form loading state
    const form = document.getElementById('generateForm');
    const submitBtn = document.getElementById('generateBtn');

    if (form && submitBtn) {
        const btnText = submitBtn.querySelector('.btn__text');
        const btnLoading = submitBtn.querySelector('.btn__loading');
        const loadingText = submitBtn.querySelector('.btn__loading-text');

        const progressMessages = [
            'Analyzing narrative structure...',
            'Segmenting into scenes...',
            'Engineering visual prompts...',
            'Generating storyboard images...',
            'Composing your storyboard...',
            'Almost there, finalizing panels...',
            'Applying style modifiers...',
            'Rendering final output...',
        ];

        form.addEventListener('submit', () => {
            if (btnText) btnText.style.display = 'none';
            if (btnLoading) btnLoading.style.display = 'flex';
            submitBtn.disabled = true;
            submitBtn.style.opacity = '0.8';
            submitBtn.style.cursor = 'wait';

            let msgIndex = 0;
            const messageInterval = setInterval(() => {
                msgIndex = (msgIndex + 1) % progressMessages.length;
                if (loadingText) {
                    loadingText.textContent = progressMessages[msgIndex];
                }
            }, 4000);

            window.addEventListener('beforeunload', () => {
                clearInterval(messageInterval);
            });
        });
    }

    // Style card selection visual feedback
    const styleOptions = document.querySelectorAll('.style-option');
    styleOptions.forEach(option => {
        option.addEventListener('click', () => {
            const card = option.querySelector('.style-option__card');
            card.style.transform = 'scale(0.95)';
            setTimeout(() => {
                card.style.transform = '';
            }, 150);
        });
    });
});
