function createDoughnutChart(elementId, labels, values, colors) {
  const canvas = document.getElementById(elementId);
  if (!canvas) return;
  return new Chart(canvas, {
    type: 'doughnut',
    data: { labels, datasets: [{ data: values, backgroundColor: colors, borderWidth: 0 }] },
    options: {
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 12, padding: 16 } } },
      cutout: '70%',
      responsive: true,
      maintainAspectRatio: false,
    },
  });
}

function createBarChart(elementId, labels, datasets, colors) {
  const canvas = document.getElementById(elementId);
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: datasets.map((dataset) => ({
        label: dataset.label,
        data: dataset.values,
        backgroundColor: dataset.color,
        borderRadius: 12,
        barThickness: 28,
      })),
    },
    options: {
      plugins: { legend: { position: 'bottom' } },
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { grid: { display: false } }, y: { beginAtZero: true } },
    },
  });
}

function createLineChart(elementId, labels, data, color) {
  const canvas = document.getElementById(elementId);
  if (!canvas) return;
  return new Chart(canvas, {
    type: 'line',
    data: { labels, datasets: [{ label: 'Net savings', data, borderColor: color, backgroundColor: 'rgba(99,102,241,0.15)', fill: true, tension: 0.35, pointRadius: 4 }] },
    options: {
      plugins: { legend: { display: false } },
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { grid: { display: false } }, y: { beginAtZero: true } },
    },
  });
}
