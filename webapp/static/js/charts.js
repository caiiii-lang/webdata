(function () {
  function byId(id) {
    return document.getElementById(id);
  }

  function readData() {
    const node = byId("chart-data");
    if (!node) {
      return null;
    }
    try {
      return JSON.parse(node.textContent);
    } catch (error) {
      console.error("chart-data parse failed", error);
      return null;
    }
  }

  function renderBars(container, items) {
    if (!container || !items || !items.length) {
      return;
    }
    const maxValue = Math.max(...items.map((item) => item.value), 1);
    container.innerHTML = items
      .map((item) => {
        const width = Math.max((item.value / maxValue) * 100, 6);
        return `
          <div class="bar-row">
            <strong>${item.label}</strong>
            <div class="bar-track"><div class="bar-fill" style="width:${width}%"></div></div>
            <span>${item.value}</span>
          </div>
        `;
      })
      .join("");
  }

  function renderLine(container, items) {
    if (!container || !items || !items.length) {
      return;
    }
    const width = 640;
    const height = 260;
    const padding = 32;
    const maxValue = Math.max(...items.map((item) => item.value), 1);
    const stepX = items.length > 1 ? (width - padding * 2) / (items.length - 1) : 0;

    const points = items.map((item, index) => {
      const x = padding + index * stepX;
      const y = height - padding - (item.value / maxValue) * (height - padding * 2);
      return { ...item, x, y };
    });

    const path = points.map((point, index) => `${index === 0 ? "M" : "L"} ${point.x} ${point.y}`).join(" ");
    const circles = points
      .map(
        (point) => `
          <circle class="line-point" cx="${point.x}" cy="${point.y}" r="4"></circle>
          <text class="line-label" x="${point.x}" y="${height - 8}" text-anchor="middle">${point.label}</text>
          <text class="line-label" x="${point.x}" y="${point.y - 10}" text-anchor="middle">${point.value}</text>
        `
      )
      .join("");

    container.innerHTML = `
      <div class="line-wrap">
        <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="年份分布图">
          <path class="line-path" d="${path}"></path>
          ${circles}
        </svg>
      </div>
    `;
  }

  function renderTags(container, items) {
    if (!container || !items || !items.length) {
      return;
    }
    container.innerHTML = `
      <div class="tag-cloud">
        ${items
          .map(
            (item) =>
              `<span style="font-size:${item.weight}px">${item.label}<small>${item.value}</small></span>`
          )
          .join("")}
      </div>
    `;
  }

  const data = readData();
  if (!data) {
    return;
  }

  renderBars(byId("categoryChart"), data.category);
  renderBars(byId("scoreChart"), data.score);
  renderLine(byId("yearChart"), data.year);
  renderTags(byId("keywordChart"), data.keywords);
})();
