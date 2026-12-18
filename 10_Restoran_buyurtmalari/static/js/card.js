const API_URL = "/api/dishes/";

function renderItem(dish) {
  const card = el("article", "dish");
  const line = el("div", "dish-line");
  line.append(el("h3", "", dish.name), el("span", "dots"), el("strong", "", money(dish.price)));
  const tags = el("p", "tags");
  if (dish.is_spicy) tags.append(el("span", "tag hot", "achchiq"));
  tags.append(el("span", "tag", `${dish.cook_minutes} daqiqa`));
  if (!dish.is_available) tags.append(el("span", "tag off", "hozir yo'q"));
  card.append(line, el("p", "", dish.description), tags);
  return card;
}

// Taomlar bo'limlarga ajratib chiziladi
function renderList(box, dishes) {
  const sections = [];
  for (const dish of dishes) {
    let section = sections[sections.length - 1];
    if (!section || section.dataset.name !== dish.category_name) {
      section = el("section", "menu-section");
      section.dataset.name = dish.category_name;
      section.append(el("h2", "", dish.category_name));
      sections.push(section);
    }
    section.append(renderItem(dish));
  }
  box.replaceChildren(...sections);
}
