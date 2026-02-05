document.addEventListener("DOMContentLoaded", () => {
    const counters = document.querySelectorAll('.counter');

    const rollNumber = (el) => {
        const target = parseInt(el.getAttribute('data-target')) || 0;
        const label = el.nextElementSibling ? el.nextElementSibling.innerText.toLowerCase() : "";

        // Suffix Logic: Check karo kya suffix hona chahiye
        let suffix = "+";
        if (label.includes("clients") || target >= 1000) {
            suffix = "k+";
        }

        // Clear initial content
        el.innerHTML = '';

        // Create a wrapper for rolling
        const roller = document.createElement('div');
        roller.className = "roller-wrapper";
        roller.style.display = 'flex';
        roller.style.flexDirection = 'column';
        roller.style.transition = 'transform 3s cubic-bezier(0.25, 1, 0.5, 1)';

        // Numbers add karna (0 se target tak)
        for (let i = 0; i <= target; i++) {
            const num = document.createElement('span');
            num.innerText = i;
            roller.appendChild(num);
        }

        // Suffix Span
        const suffixSpan = document.createElement('span');
        suffixSpan.innerText = suffix;
        suffixSpan.style.display = 'inline-block';

        el.appendChild(roller);
        el.appendChild(suffixSpan);

        // Animation trigger
        setTimeout(() => {
            const firstNum = roller.querySelector('span');
            if (firstNum) {
                const height = firstNum.offsetHeight;
                roller.style.transform = `translateY(-${target * height}px)`;
            }
        }, 100);
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                rollNumber(entry.target);
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });

    counters.forEach(c => observer.observe(c));
});