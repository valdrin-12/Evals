// The search on the home page. All tests are already loaded, so it filters them
// right in the browser while the visitor types. No server is needed.

function setUpSearch(categories, targets) {
  const textField = document.getElementById("search-text");
  const statusField = document.getElementById("search-status");

  const update = () => showMatches(categories, targets, textField.value, statusField.value);
  textField.addEventListener("input", update);
  statusField.addEventListener("change", update);
  update(); // the browser may have kept an earlier search after a reload
}

// Without a search the page shows the categories. With one, it shows the matching tests.
function showMatches(categories, targets, text, status) {
  const words = text.toLowerCase().split(/\s+/).filter(Boolean); // filter(Boolean) drops empty words
  const isSearching = words.length > 0 || status !== "all";
  const count = document.getElementById("search-count");
  const list = document.getElementById("search-results");
  document.getElementById("categories").hidden = isSearching;
  count.hidden = !isSearching;
  list.hidden = !isSearching;
  if (!isSearching) return;

  const matches = [];
  for (const category of categories) {
    for (const testCase of category.cases) {
      if (hasWords(category, testCase, words) && hasStatus(category, testCase, targets, status)) {
        matches.push(createMatch(category, testCase, targets));
      }
    }
  }
  count.textContent = matches.length === 0 ? "No tests found." : "Tests found: " + matches.length;
  list.replaceChildren(...matches);
}

// Every word must appear somewhere in the category name, the question or the reason for the test.
function hasWords(category, testCase, words) {
  const allText = [category.title, testCase.input, testCase.why].join(" ").toLowerCase();
  return words.every((word) => allText.includes(word));
}

// With several AIs, one AI with this result is enough.
function hasStatus(category, testCase, targets, status) {
  if (status === "all") return true;
  return targets.some((target) => getStatus(findResult(target, category.category, testCase.id)) === status);
}

function createMatch(category, testCase, targets) {
  const item = createElement("li", "match");
  const question = [].concat(testCase.input)[0]; // the first one, if there are several phrasings
  item.append(createLink(categoryUrl(category.category) + "#" + testCase.id, question, "match-question"));

  const details = createElement("p", "small-text", category.title + ", test " + caseNumber(testCase.id));
  for (const target of targets) {
    const status = STATUS[getStatus(findResult(target, category.category, testCase.id))];
    details.append(" · " + target.name + ": " + status.label.toLowerCase());
  }
  item.append(details);
  return item;
}
