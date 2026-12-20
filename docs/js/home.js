// Fills in the home page: answer sheets, comparison table and category list.

async function showHomePage() {
  const sheets = document.getElementById("sheets");
  try {
    const data = await loadData();
    const categories = sortedCategories(data);
    const targets = Object.values(data.targets);

    sheets.replaceChildren(...targets.map((target) => createSheet(target, categories)));
    showComparison(targets, categories);
    document.getElementById("categories").replaceChildren(...categories.map(createCategoryItem));
    setUpSearch(categories, targets);
    showUpdated(data);
  } catch (error) {
    showLoadError(sheets, error);
  }
}

// One "answer sheet": a row per category with one box per test.
function createSheet(target, categories) {
  const sheet = createElement("section", "sheet");
  sheet.append(createElement("h2", "sheet-title", target.name));
  sheet.append(createElement("p", "sheet-model", target.model));

  const totalTests = categories.reduce((sum, category) => sum + category.cases.length, 0);
  const { passed, total } = target.summary;
  sheet.append(createElement("p", "sheet-score", passed + " of " + total + " passed"));
  if (total < totalTests) {
    // Say clearly that the score covers only part of the tests.
    sheet.append(createElement("p", "sheet-note", totalTests - total + " of " + totalTests + " tests not run yet"));
  }

  const rows = createElement("ul", "sheet-rows");
  rows.append(...categories.map((category) => createSheetRow(target, category)));
  // Number the boxes, so that the CSS can make them appear one after another.
  rows.querySelectorAll(".box").forEach((box, index) => box.style.setProperty("--order", index));
  sheet.append(rows, createLegend());
  return sheet;
}

function createSheetRow(target, category) {
  const row = createElement("li", "sheet-row");
  row.append(createLink(categoryUrl(category.category), category.title, "sheet-category"));

  const boxes = createElement("span", "boxes");
  for (const testCase of category.cases) {
    const status = getStatus(findResult(target, category.category, testCase.id));
    const box = createLink(categoryUrl(category.category) + "#" + testCase.id, STATUS[status].symbol, "box " + status);
    // The tooltip for mouse users, and the spoken text for screen readers.
    const description = category.title + ", test " + caseNumber(testCase.id) + ": " + STATUS[status].label;
    box.title = description;
    box.setAttribute("aria-label", description);
    boxes.append(box);
  }
  row.append(boxes);
  return row;
}

function createLegend() {
  const legend = createElement("p", "legend");
  for (const name of ["pass", "fail", "error", "not-run"]) {
    const item = createElement("span", "legend-item");
    const box = createElement("span", "box small " + name, STATUS[name].symbol);
    box.setAttribute("aria-hidden", "true"); // the label next to it says the same
    item.append(box, STATUS[name].label);
    legend.append(item);
  }
  return legend;
}

// A table with one row per category and one column per target.
// Comparing scores is only fair where every target took the same tests.
function showComparison(targets, categories) {
  const shared = categories.filter((category) =>
    targets.every((target) => getCategoryResults(target, category.category))
  );
  if (targets.length < 2 || shared.length === 0) return;

  const header = createElement("tr");
  header.append(createElement("th", "", "Category"));
  header.append(...targets.map((target) => createElement("th", "number", target.name)));

  const rows = shared.map((category) => {
    const row = createElement("tr");
    const nameCell = createElement("td");
    nameCell.append(createLink(categoryUrl(category.category), category.title));
    row.append(nameCell);
    for (const target of targets) {
      const { passed, total } = getCategoryResults(target, category.category).summary;
      row.append(createElement("td", "number", passed + " / " + total));
    }
    return row;
  });

  const head = createElement("thead");
  head.append(header);
  const body = createElement("tbody");
  body.append(...rows);
  document.getElementById("comparison-table").replaceChildren(head, body);
  document.getElementById("comparison").hidden = false;
}

function createCategoryItem(category) {
  const item = createElement("li");
  const heading = createElement("h3");
  heading.append(createLink(categoryUrl(category.category), category.title));
  item.append(heading, createElement("p", "", category.description));
  item.append(createElement("p", "small-text", category.cases.length + " tests"));
  return item;
}

showHomePage();
