const namespace = 'http://www.w3.org/2000/svg';
const sprite = new URL('./lucide.svg', import.meta.url).href;

export function setIcon(control, name, label) {
    if (control.dataset.icon !== name) {
        if (!control.classList.contains('game-image-control')) {
            const svg = document.createElementNS(namespace, 'svg');
            svg.setAttribute('aria-hidden', 'true');
            const use = document.createElementNS(namespace, 'use');
            use.setAttribute('href', sprite + '#' + name);
            svg.append(use);
            control.replaceChildren(svg);
        }
        control.dataset.icon = name;
    }
    if (control.dataset.tooltip !== label) control.dataset.tooltip = label;
    if (control.getAttribute('aria-label') !== label) control.setAttribute('aria-label', label);
}
