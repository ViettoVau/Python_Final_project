(function() {
    const container = document.getElementById('neuralNetwork');
    if (!container) return;

    const width = window.innerWidth;
    const height = window.innerHeight;
    const neuronCount = 40;
    const connectionCount = 50;

    function random(min, max) {
        return Math.random() * (max - min) + min;
    }

    // Создаём нейроны
    for (let i = 0; i < neuronCount; i++) {
        const neuron = document.createElement('div');
        neuron.className = 'neuron' + (Math.random() > 0.7 ? ' neuron-large' : '');
        neuron.style.left = random(0, width) + 'px';
        neuron.style.top = random(0, height) + 'px';
        neuron.style.animationDelay = random(0, 3) + 's';
        container.appendChild(neuron);
    }

    // Создаём связи между нейронами
    const neurons = document.querySelectorAll('.neuron, .neuron-large');
    for (let i = 0; i < connectionCount; i++) {
        const idx1 = Math.floor(random(0, neurons.length));
        let idx2 = Math.floor(random(0, neurons.length));
        while (idx2 === idx1) {
            idx2 = Math.floor(random(0, neurons.length));
        }
        const n1 = neurons[idx1];
        const n2 = neurons[idx2];
        const x1 = parseFloat(n1.style.left);
        const y1 = parseFloat(n1.style.top);
        const x2 = parseFloat(n2.style.left);
        const y2 = parseFloat(n2.style.top);
        const length = Math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2);
        const angle = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI;

        const conn = document.createElement('div');
        conn.className = 'connection';
        conn.style.left = x1 + 'px';
        conn.style.top = y1 + 'px';
        conn.style.width = length + 'px';
        conn.style.transform = `rotate(${angle}deg)`;
        conn.style.animationDelay = random(0, 2) + 's';
        container.appendChild(conn);
    }

    // Обновление при изменении размера окна (пересоздаём для корректного отображения)
    window.addEventListener('resize', function() {
        // Простая перезагрузка страницы при ресайзе (можно улучшить, но для демо подойдёт)
        location.reload();
    });
})();