// Helpers used by both pages.

// The four states a test can be in. Each has a symbol and a word, so the
// meaning never depends on colour alone (some people can't tell red from green).
const STATUS = {
  pass: { symbol: "✓", label: "Passed" },
  fail: { symbol: "✕", label: "Failed" },
  error: { symbol: "!", label: "Error" },
  "not-run": { symbol: "", label: "Not run yet" },
};

// Load the file that Python wrote. "no-cache" makes the browser ask the server
// if there is a newer version, so visitors don't see old results.
async function loadData() {
  const response = await fetch("data/results.json", { cache: "no-cache" });
  if (!response.ok) {
    throw new Error("The server answered with status " + response.status);
  }
  return response.json();
}

// Create an HTML element, e.g. createElement("p", "lead", "Hello").
//
// SECURITY: we always set textContent and never innerHTML. AI answers can
// contain anything, including <script> tags. textContent shows them as plain
// text, while innerHTML would run them in the visitor's browser.
function createElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function createLink(href, text, className) {
  const link = createElement("a", className, text);
  link.href = href;
  return link;
}

function categoryUrl(name) {
  return "category.html?c=" + encodeURIComponent(name);
}

// Categories as a list in display order. The JSON stores them by name.
function sortedCategories(data) {
  return Object.values(data.categories).sort((a, b) => a.order - b.order);
}

// All results of one target in one category, or undefined if it wasn't run.
function getCategoryResults(target, categoryName) {
  return target.categories[categoryName];
}

// The result of one test for one target, or undefined if it wasn't run.
function findResult(target, categoryName, caseId) {
  const categoryResults = getCategoryResults(target, categoryName);
  if (!categoryResults) return undefined;
  return categoryResults.cases.find((result) => result.id === caseId);
}

function getStatus(result) {
  if (!result) return "not-run";
  if (result.error) return "error";
  return result.passed ? "pass" : "fail";
}

// "math-004" -> "4". Short enough to fit in headings and labels.
function caseNumber(caseId) {
  return String(Number(caseId.split("-").pop()));
}

function showUpdated(data) {
  if (data.updated_at) {
    document.getElementById("updated").textContent = "Results last updated: " + data.updated_at;
  }
}

function showLoadError(container, error) {
  console.error(error);
  container.replaceChildren(
    createElement(
      "p",
      "notice",
      "The results could not be loaded. If you opened this page as a file, start a local server " +
        "(python -m http.server -d docs) and open http://localhost:8000 instead."
    )
  );
}
