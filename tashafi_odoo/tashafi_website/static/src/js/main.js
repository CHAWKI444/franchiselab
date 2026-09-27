/** @odoo-module **/
/**
 * Tashafi Website – Main JavaScript
 * Handles scroll reveals, navbar effects, counters, and interactions
 */

document.addEventListener('DOMContentLoaded', function () {
    'use strict';

    // ==========================================
    // Scroll Reveal (Intersection Observer)
    // ==========================================
    const revealElements = document.querySelectorAll(
        '.tashafi-reveal, .tashafi-reveal-left, .tashafi-reveal-right, .tashafi-reveal-scale'
    );

    if (revealElements.length > 0 && 'IntersectionObserver' in window) {
        const revealObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('visible');
                        revealObserver.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
        );

        revealElements.forEach((el) => revealObserver.observe(el));
    } else {
        // Fallback: show all elements
        revealElements.forEach((el) => el.classList.add('visible'));
    }

    // ==========================================
    // Navbar Scroll Effect
    // ==========================================
    const navbar = document.querySelector('.tashafi-navbar');
    if (navbar) {
        let lastScroll = 0;

        const handleNavbarScroll = () => {
            const currentScroll = window.pageYOffset;
            if (currentScroll > 60) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
            lastScroll = currentScroll;
        };

        window.addEventListener('scroll', handleNavbarScroll, { passive: true });
        handleNavbarScroll(); // Initial check
    }

    // ==========================================
    // Animated Counters
    // ==========================================
    const statNumbers = document.querySelectorAll('.tashafi-stat-number[data-count]');

    if (statNumbers.length > 0 && 'IntersectionObserver' in window) {
        const counterObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        animateCounter(entry.target);
                        counterObserver.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.5 }
        );

        statNumbers.forEach((el) => counterObserver.observe(el));
    }

    function animateCounter(element) {
        const target = parseInt(element.getAttribute('data-count'), 10);
        const suffix = element.getAttribute('data-suffix') || '';
        const prefix = element.getAttribute('data-prefix') || '';
        const duration = 2000;
        const startTime = performance.now();

        function updateCounter(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            // Ease out cubic
            const easeProgress = 1 - Math.pow(1 - progress, 3);
            const current = Math.floor(easeProgress * target);
            element.textContent = prefix + current.toLocaleString() + suffix;

            if (progress < 1) {
                requestAnimationFrame(updateCounter);
            } else {
                element.textContent = prefix + target.toLocaleString() + suffix;
            }
        }

        requestAnimationFrame(updateCounter);
    }

    // ==========================================
    // Smooth Scroll for Anchor Links
    // ==========================================
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
        anchor.addEventListener('click', function (e) {
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;

            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                e.preventDefault();
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start',
                });
            }
        });
    });

    // ==========================================
    // Mobile Menu Toggle Enhancement
    // ==========================================
    const mobileToggle = document.querySelector('.navbar-toggler');
    if (mobileToggle) {
        mobileToggle.addEventListener('click', function () {
            document.body.classList.toggle('mobile-nav-open');
        });
    }

    // ==========================================
    // Form Validation Enhancement
    // ==========================================
    const contactForm = document.querySelector('#tashafi-contact-form');
    if (contactForm) {
        contactForm.addEventListener('submit', function (e) {
            const requiredFields = contactForm.querySelectorAll('[required]');
            let isValid = true;

            requiredFields.forEach((field) => {
                field.classList.remove('is-invalid');
                if (!field.value.trim()) {
                    field.classList.add('is-invalid');
                    isValid = false;
                }
                // Email validation
                if (field.type === 'email' && field.value.trim()) {
                    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    if (!emailRegex.test(field.value.trim())) {
                        field.classList.add('is-invalid');
                        isValid = false;
                    }
                }
            });

            if (!isValid) {
                e.preventDefault();
                // Scroll to first invalid field
                const firstInvalid = contactForm.querySelector('.is-invalid');
                if (firstInvalid) {
                    firstInvalid.focus();
                    firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        });

        // Real-time validation feedback
        contactForm.querySelectorAll('.tashafi-form-input, .tashafi-form-textarea').forEach((input) => {
            input.addEventListener('blur', function () {
                if (this.hasAttribute('required') && !this.value.trim()) {
                    this.classList.add('is-invalid');
                } else {
                    this.classList.remove('is-invalid');
                }
            });

            input.addEventListener('input', function () {
                this.classList.remove('is-invalid');
            });
        });
    }

    // ==========================================
    // Parallax Effect (Hero Section)
    // ==========================================
    const heroSection = document.querySelector('.tashafi-hero');
    if (heroSection) {
        window.addEventListener('scroll', function () {
            const scrolled = window.pageYOffset;
            if (scrolled < window.innerHeight) {
                const rate = scrolled * 0.3;
                heroSection.style.backgroundPositionY = rate + 'px';
            }
        }, { passive: true });
    }

    // ==========================================
    // Lazy Loading for images
    // ==========================================
    if ('loading' in HTMLImageElement.prototype) {
        const lazyImages = document.querySelectorAll('img[data-src]');
        lazyImages.forEach((img) => {
            img.src = img.dataset.src;
            img.removeAttribute('data-src');
        });
    } else if ('IntersectionObserver' in window) {
        const lazyObserver = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                    lazyObserver.unobserve(img);
                }
            });
        });

        document.querySelectorAll('img[data-src]').forEach((img) => {
            lazyObserver.observe(img);
        });
    }

    // ==========================================
    // Custom Chatbot Toggle
    // ==========================================
    const chatbotBtn = document.getElementById('tashafi-chatbot-btn');
    const chatbotWindow = document.getElementById('tashafi-chatbot-window');
    const chatbotClose = document.getElementById('tashafi-chatbot-close');

    if (chatbotBtn && chatbotWindow && chatbotClose) {
        chatbotBtn.addEventListener('click', function(e) {
            e.preventDefault();
            chatbotWindow.classList.toggle('active');
            chatbotBtn.classList.toggle('hidden');
        });

        chatbotClose.addEventListener('click', function(e) {
            e.preventDefault();
            chatbotWindow.classList.remove('active');
            chatbotBtn.classList.remove('hidden');
        });
    }
});
