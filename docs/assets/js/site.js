const list = document.getElementById("caps");
const search = document.getElementById("search");
const entries = JSON.parse(document.getElementById("catalog").textContent);
let category = "all";

function draw() {
  const query = search.value.trim().toLowerCase();
  list.replaceChildren(
    ...entries
      .filter(([cat, name, text]) => (category === "all" || cat === category) &&
        `${name} ${text}`.toLowerCase().includes(query))
      .map(([cat, name, text]) => {
        const card = document.createElement("div");
        const title = document.createElement("code");
        const body = document.createElement("div");
        const icon = document.createElement("img");
        icon.src = `assets/icons/icon-${cat}.svg`;
        icon.alt = "";
        icon.width = icon.height = 28;
        card.className = "card";
        title.textContent = name;
        body.textContent = `${cat}: ${text}`;
        card.append(icon, title, body);
        return card;
      }),
  );
}

search.addEventListener("input", draw);
for (const pill of document.querySelectorAll("[data-cat]")) {
  pill.addEventListener("click", () => {
    category = pill.dataset.cat;
    for (const other of document.querySelectorAll("[data-cat]"))
      other.setAttribute("aria-pressed", String(other === pill));
    draw();
  });
}
for (const button of document.querySelectorAll("[data-copy]")) {
  button.addEventListener("click", async () => {
    await navigator.clipboard.writeText(button.parentElement.querySelector("code").textContent);
    button.textContent = "Copied";
    setTimeout(() => (button.textContent = "Copy"), 1500);
  });
}
draw();
