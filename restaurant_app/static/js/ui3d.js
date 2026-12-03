/* Interactive 3D Tilt, Glare & Menu Filtering */
document.addEventListener('DOMContentLoaded', () => {
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    if (!prefersReducedMotion) {
        const tiltCards = document.querySelectorAll('.card-menu, .tilt-card-3d');
        tiltCards.forEach((card) => {
            card.addEventListener('mousemove', (e) => {
                const rect = card.getBoundingClientRect();
                const x = e.clientX - rect.left;
                const y = e.clientY - rect.top;
                const centerX = rect.width / 2;
                const centerY = rect.height / 2;

                const rotateX = ((y - centerY) / centerY) * -6;
                const rotateY = ((x - centerX) / centerX) * 6;

                card.style.setProperty('--mouse-x', `${(x / rect.width) * 100}%`);
                card.style.setProperty('--mouse-y', `${(y / rect.height) * 100}%`);
                card.style.transform = `perspective(1000px) rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg) translateY(-6px)`;
            });

            card.addEventListener('mouseleave', () => {
                card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateY(0px)';
            });
        });
    }

    // Live Menu Search & Category Filter
    const searchInput = document.getElementById('menuSearchInput');
    const filterButtons = document.querySelectorAll('.filter-pill-btn');
    const menuItems = document.querySelectorAll('.menu-item-col');
    const visibleCountEl = document.getElementById('visibleMenuCount');

    if (menuItems.length > 0 && (searchInput || filterButtons.length > 0)) {
        let activeCategory = 'all';

        const applyFilter = () => {
            const query = searchInput ? searchInput.value.trim().toLowerCase() : '';
            let visibleCount = 0;

            menuItems.forEach((col) => {
                const name = (col.dataset.name || '').toLowerCase();
                const category = (col.dataset.category || '').toLowerCase();
                const matchesSearch = !query || name.includes(query) || category.includes(query);
                const matchesCategory = activeCategory === 'all' || category === activeCategory;

                if (matchesSearch && matchesCategory) {
                    col.style.display = '';
                    visibleCount++;
                } else {
                    col.style.display = 'none';
                }
            });

            if (visibleCountEl) {
                visibleCountEl.textContent = `Jami: ${visibleCount} ta`;
            }
        };

        if (searchInput) {
            searchInput.addEventListener('input', applyFilter);
        }

        filterButtons.forEach((btn) => {
            btn.addEventListener('click', () => {
                filterButtons.forEach((b) => b.classList.remove('active'));
                btn.classList.add('active');
                activeCategory = (btn.dataset.filter || 'all').toLowerCase();
                applyFilter();
            });
        });
    }

    // Live Order Total Calculator on Menu Detail Page
    const qtyInput = document.getElementById('id_quantity');
    const unitPriceEl = document.getElementById('unitDishPrice');
    const liveTotalEl = document.getElementById('liveOrderTotal');
    if (qtyInput && unitPriceEl && liveTotalEl) {
        const unitPrice = parseFloat(unitPriceEl.dataset.price || '0');
        const updateTotal = () => {
            const qty = Math.max(1, parseInt(qtyInput.value || '1', 10));
            const total = (unitPrice * qty).toLocaleString('uz-UZ', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2,
            });
            liveTotalEl.textContent = `${total} so'm`;
        };
        qtyInput.addEventListener('input', updateTotal);
        updateTotal();
    }
});

