/**
 * NutriSip Animations Module
 * Premium animations for the holographic interface
 */

const AnimationsModule = (function() {
    let animationFrameId = null;
    let isAnimating = false;
    
    // Fade animations
    function fadeIn(element, duration = 300) {
        return new Promise((resolve) => {
            if (!element) return resolve();
            element.style.opacity = '0';
            element.style.display = 'block';
            
            let start = null;
            function animate(timestamp) {
                if (!start) start = timestamp;
                const progress = timestamp - start;
                const opacity = Math.min(progress / duration, 1);
                element.style.opacity = opacity;
                
                if (progress < duration) {
                    animationFrameId = requestAnimationFrame(animate);
                } else {
                    element.style.opacity = '1';
                    resolve();
                }
            }
            animationFrameId = requestAnimationFrame(animate);
        });
    }
    
    function fadeOut(element, duration = 300) {
        return new Promise((resolve) => {
            if (!element) return resolve();
            
            let start = null;
            function animate(timestamp) {
                if (!start) start = timestamp;
                const progress = timestamp - start;
                const opacity = Math.max(1 - (progress / duration), 0);
                element.style.opacity = opacity;
                
                if (progress < duration) {
                    animationFrameId = requestAnimationFrame(animate);
                } else {
                    element.style.opacity = '0';
                    element.style.display = 'none';
                    resolve();
                }
            }
            animationFrameId = requestAnimationFrame(animate);
        });
    }
    
    // Slide animations
    function slideIn(element, direction = 'right', duration = 300) {
        return new Promise((resolve) => {
            if (!element) return resolve();
            
            const startPosition = direction === 'right' ? '100%' : 
                                 direction === 'left' ? '-100%' :
                                 direction === 'up' ? '-100%' : '100%';
            
            element.style.transform = `translateX(${startPosition})`;
            element.style.display = 'block';
            
            let start = null;
            function animate(timestamp) {
                if (!start) start = timestamp;
                const progress = Math.min((timestamp - start) / duration, 1);
                const translateX = direction === 'right' || direction === 'left' ? 
                                  (1 - progress) * (direction === 'right' ? 100 : -100) : 0;
                const translateY = direction === 'up' || direction === 'down' ?
                                  (1 - progress) * (direction === 'up' ? -100 : 100) : 0;
                
                element.style.transform = `translate(${translateX}%, ${translateY}%)`;
                
                if (progress < 1) {
                    animationFrameId = requestAnimationFrame(animate);
                } else {
                    element.style.transform = 'translate(0, 0)';
                    resolve();
                }
            }
            animationFrameId = requestAnimationFrame(animate);
        });
    }
    
    function slideOut(element, direction = 'right', duration = 300) {
        return new Promise((resolve) => {
            if (!element) return resolve();
            
            let start = null;
            function animate(timestamp) {
                if (!start) start = timestamp;
                const progress = Math.min((timestamp - start) / duration, 1);
                const translateX = direction === 'right' || direction === 'left' ? 
                                  progress * (direction === 'right' ? 100 : -100) : 0;
                const translateY = direction === 'up' || direction === 'down' ?
                                  progress * (direction === 'up' ? -100 : 100) : 0;
                
                element.style.transform = `translate(${translateX}%, ${translateY}%)`;
                
                if (progress < 1) {
                    animationFrameId = requestAnimationFrame(animate);
                } else {
                    element.style.display = 'none';
                    resolve();
                }
            }
            animationFrameId = requestAnimationFrame(animate);
        });
    }
    
    // Scale/pulse animations
    function pulse(element, scale = 1.05, duration = 300) {
        return new Promise((resolve) => {
            if (!element) return resolve();
            
            let start = null;
            function animate(timestamp) {
                if (!start) start = timestamp;
                const progress = Math.min((timestamp - start) / duration, 1);
                const currentScale = 1 + (scale - 1) * Math.sin(progress * Math.PI);
                element.style.transform = `scale(${currentScale})`;
                
                if (progress < 1) {
                    animationFrameId = requestAnimationFrame(animate);
                } else {
                    element.style.transform = 'scale(1)';
                    resolve();
                }
            }
            animationFrameId = requestAnimationFrame(animate);
        });
    }
    
    function glowPulse(element, intensity = 0.3, duration = 1500) {
        if (!element) return;
        
        element.style.transition = `box-shadow ${duration}ms ease-in-out`;
        setInterval(() => {
            element.style.boxShadow = `0 0 ${20 + Math.random() * 20}px rgba(16, 185, 129, ${0.3 + Math.random() * 0.3})`;
        }, duration / 2);
    }
    
    // Count-up animation for numbers
    function countUp(element, targetNumber, duration = 2000) {
        return new Promise((resolve) => {
            if (!element) return resolve();
            
            const startNumber = 0;
            const increment = targetNumber / (duration / 16);
            let currentNumber = startNumber;
            
            function animate() {
                currentNumber += increment;
                if (currentNumber >= targetNumber) {
                    element.textContent = Math.floor(targetNumber).toLocaleString();
                    resolve();
                } else {
                    element.textContent = Math.floor(currentNumber).toLocaleString();
                    animationFrameId = requestAnimationFrame(animate);
                }
            }
            animationFrameId = requestAnimationFrame(animate);
        });
    }
    
    // Typewriter effect
    function typeText(element, text, speed = 50) {
        return new Promise((resolve) => {
            if (!element) return resolve();
            
            element.textContent = '';
            let index = 0;
            
            function type() {
                if (index < text.length) {
                    element.textContent += text.charAt(index);
                    index++;
                    setTimeout(type, speed);
                } else {
                    resolve();
                }
            }
            type();
        });
    }
    
    // Staggered card animations
    function staggerCards(cards, animation = 'fadeIn', delay = 50) {
        cards.forEach((card, index) => {
            setTimeout(() => {
                if (animation === 'fadeIn') {
                    card.style.opacity = '0';
                    card.style.animation = 'fadeInUp 0.4s ease forwards';
                } else if (animation === 'slideIn') {
                    card.style.transform = 'translateY(30px)';
                    card.style.opacity = '0';
                    card.style.animation = 'slideInUp 0.4s ease forwards';
                }
                card.style.animationDelay = `${index * 0.05}s`;
            }, index * delay);
        });
    }
    
    // Page transition
    async function animatePageTransition(oldPageId, newPageId) {
        const oldPage = document.getElementById(oldPageId);
        const newPage = document.getElementById(newPageId);
        
        if (oldPage) {
            await fadeOut(oldPage, 200);
            oldPage.classList.remove('active');
        }
        
        if (newPage) {
            newPage.classList.add('active');
            await fadeIn(newPage, 300);
            
            // Animate cards in new page
            const cards = newPage.querySelectorAll('.item-premium, .category-premium, .about-card');
            if (cards.length) {
                cards.forEach((card, i) => {
                    card.style.opacity = '0';
                    card.style.transform = 'translateY(20px)';
                    setTimeout(() => {
                        card.style.transition = 'all 0.4s ease';
                        card.style.opacity = '1';
                        card.style.transform = 'translateY(0)';
                    }, i * 50);
                });
            }
        }
    }
    
    // Parallax scroll effect
    function initParallax() {
        window.addEventListener('scroll', () => {
            const scrolled = window.pageYOffset;
            const parallaxElements = document.querySelectorAll('.parallax');
            parallaxElements.forEach(el => {
                const speed = el.dataset.speed || 0.5;
                el.style.transform = `translateY(${scrolled * speed}px)`;
            });
        });
    }
    
    // Stop all animations
    function stopAllAnimations() {
        if (animationFrameId) {
            cancelAnimationFrame(animationFrameId);
            animationFrameId = null;
        }
    }
    
    // Public API
    return {
        fadeIn,
        fadeOut,
        slideIn,
        slideOut,
        pulse,
        glowPulse,
        countUp,
        typeText,
        staggerCards,
        animatePageTransition,
        initParallax,
        stopAllAnimations
    };
})();

// Add CSS animations to document
const animationStyles = `
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes glowPulse {
        0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
        100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    
    .glow-animation {
        animation: glowPulse 2s infinite;
    }
`;

const styleSheet = document.createElement('style');
styleSheet.textContent = animationStyles;
document.head.appendChild(styleSheet);

// Export for use
window.AnimationsModule = AnimationsModule;