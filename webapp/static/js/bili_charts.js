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
  renderBars(byId("viewChart"), data.views);
  renderBars(byId("durationChart"), data.duration);
  renderTags(byId("keywordChart"), data.keywords);
})();
