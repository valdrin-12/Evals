// Fills in the category page. The address decides which one: category.html?c=math

// How each grading method is explained to visitors. The test's "expected" value follows it.
const GRADER_TEXT = {
  exact: "The whole answer must be exactly this",
  contains: "The answer must contain this",
  contains_any: "The answer must contain at least one of these",
  not_contains: "The answer must not contain this",
  regex: "The answer must match this pattern",
  max_words: "The answer may have at most this many words",
  final_answer: "The final answer must be this",
  valid_json: "The answer must be valid JSON with these keys",
  code_tests: "The code is run and must pass these tests",
  llm_judge: "An AI judge grades the answer with these rules",
};

async function showCategoryPage() {
  const page = document.getElementById("category");
  try {
    const data = await loadData();
    const name = new URLSearchParams(location.search).get("c");
    const categories = sortedCategories(data);
    const category = categories.find((item) => item.category === name);
    if (!category) {
      page.replaceChildren(createElement("h1", "", "Category not found"), createLink("index.html#tests", "See all categories"));
      return;
    }

    document.title = category.title + " – Evals";
    const targets = Object.values(data.targets);
    const cases = createElement("div", "cases");
    const showCases = (shownTargets) =>
      cases.replaceChildren(...category.cases.map((testCase) => createCase(category, testCase, shownTargets)));
    showCases(targets);

    page.replaceChildren(createCategoryHeader(category, targets));
    if (targets.length > 1) page.append(createTargetFilter(targets, showCases));
    if (cases.querySelector("details")) page.append(createOpenAllButton(cases));
    page.append(cases, createPageLinks(category, categories));
    showUpdated(data);
    scrollToCase();
  } catch (error) {
    showLoadError(page, error);
  }
}

function createCategoryHeader(category, targets) {
  const header = createElement("header", "category-header");
  header.append(createElement("h1", "", category.title));
  header.append(createElement("p", "lead", category.description));
  header.append(createElement("h2", "", "Why it matters"));
  header.append(createElement("p", "", category.why_it_matters));
  header.append(createElement("h2", "", "Results"));

  const list = createElement("ul", "target-scores");
  for (const target of targets) {
    list.append(createTargetScore(target, getCategoryResults(target, category.category)));
  }
  header.append(list);
  return header;
}

function createTargetScore(target, results) {
  const item = createElement("li");
  item.append(createElement("strong", "", target.name));
  if (!results) {
    item.append(" Not run yet");
    return item;
  }
  item.append(" " + results.summary.passed + " of " + results.summary.total + " passed");

  let details = target.model + ", graded on " + results.run_at;
  if (results.judge) details += ", judged by " + results.judge;
  item.append(createElement("span", "small-text", details));
  return item;
}

// A menu to show the answers of all targets or just one.
function createTargetFilter(targets, showCases) {
  const label = createElement("label", "filter", "Show answers from ");
  const select = createElement("select");
  select.append(new Option("all AIs", "all"));
  targets.forEach((target, index) => select.append(new Option(target.name, index)));
  select.addEventListener("change", () => {
    showCases(select.value === "all" ? targets : [targets[select.value]]);
  });
  label.append(select);
  return label;
}

// Opens all answers. If they are all open already, it closes them.
function createOpenAllButton(cases) {
  const button = createElement("button", "open-all", "Open or close all answers");
  button.addEventListener("click", () => {
    const answers = [...cases.querySelectorAll(".answer > details")];
    const someAreClosed = answers.some((answer) => !answer.open);
    answers.forEach((answer) => (answer.open = someAreClosed));
  });
  return button;
}

function createCase(category, testCase, targets) {
  const article = createElement("article", "case");
  article.id = testCase.id; // so that category.html?c=math#math-004 can point here
  article.append(createElement("h2", "case-title", "Test " + caseNumber(testCase.id)));
  article.append(createTexts(testCase.input, "question"));
  article.append(createElement("p", "label", "Why this test matters:"));
  article.append(createElement("p", "", testCase.why));
  article.append(createCriteria(testCase));
  for (const target of targets) {
    article.append(createAnswer(target, testCase, findResult(target, category.category, testCase.id)));
  }
  return article;
}

// Show one text, or a numbered list when there are several phrasings of a question.
function createTexts(texts, className) {
  if (!Array.isArray(texts)) return createElement("div", className, texts);
  const list = createElement("ol", "phrasings");
  for (const text of texts) {
    const item = createElement("li");
    item.append(createElement("div", className, text));
    list.append(item);
  }
  return list;
}

function createCriteria(testCase) {
  const box = createElement("div", "criteria");
  box.append(createElement("p", "label", (GRADER_TEXT[testCase.grader] || testCase.grader) + ":"));
  if (testCase.rubric) {
    box.append(createElement("p", "", testCase.rubric));
    return box;
  }
  // "expected" can be one value or a list. [].concat() turns both into a list.
  const values = [].concat(testCase.expected);
  const separator = testCase.grader === "final_answer" && values.length > 1 ? " or " : "";
  const line = createElement("p", testCase.grader === "code_tests" ? "expected-lines" : "expected");
  values.forEach((value, index) => {
    if (index > 0 && separator) line.append(separator);
    line.append(createElement("code", "", value));
  });
  box.append(line);
  return box;
}

function createAnswer(target, testCase, result) {
  const status = getStatus(result);
  const answer = createElement("section", "answer");

  const heading = createElement("h3", "answer-title");
  const box = createElement("span", "box small " + status, STATUS[status].symbol);
  box.setAttribute("aria-hidden", "true");
  heading.append(box, target.name + ": " + STATUS[status].label.toLowerCase());
  answer.append(heading);
  if (!result) return answer;

  if (isOutdated(testCase, result)) {
    answer.append(createElement("p", "notice", "This test was changed after this result was saved, so they may not match."));
  }
  if (result.error) {
    answer.append(createElement("p", "", "The AI could not be reached: " + result.error));
    return answer;
  }

  const details = createElement("details");
  details.append(createElement("summary", "", Array.isArray(result.output) ? "Answers" : "Answer"));
  details.append(...createAnswerTexts(testCase, result.output));
  // Short answers are shown right away. Long ones need a click, to keep the page easy to scan.
  details.open = JSON.stringify(result.output).length < 300;
  answer.append(details);

  if (result.score > 0 && result.score < 1) {
    answer.append(createElement("p", "small-text", "Score: " + result.score + " out of 1"));
  }
  answer.append(createElement("p", "small-text", "Verdict: " + result.reasoning));
  return answer;
}

// Maths and logic answers are shown in a readable form, with the original text one
// click below. Other answers are always shown as they came, because there the exact
// characters matter: ** means "to the power of" in Python, for example.
function createAnswerTexts(testCase, output) {
  const original = createTexts(output, "output");
  if (testCase.grader !== "final_answer") return [original];

  const readable = createTexts(Array.isArray(output) ? output.map(makeReadable) : makeReadable(output), "output");
  if (readable.textContent === original.textContent) return [original];

  const details = createElement("details");
  details.append(createElement("summary", "", "Original text from the AI"), original);
  return [readable, details];
}

// True if the question or the grading changed after this result was saved.
function isOutdated(testCase, result) {
  const fields = ["input", "grader", "expected", "rubric"];
  return fields.some((field) => JSON.stringify(testCase[field]) !== JSON.stringify(result[field]));
}

// Links to the previous and next category at the bottom of the page.
function createPageLinks(category, categories) {
  const nav = createElement("nav", "page-links");
  nav.setAttribute("aria-label", "Other categories");
  const position = categories.indexOf(category);
  const previous = categories[position - 1];
  const next = categories[position + 1];
  if (previous) nav.append(createLink(categoryUrl(previous.category), "← " + previous.title));
  if (next) nav.append(createLink(categoryUrl(next.category), next.title + " →", "next"));
  return nav;
}

// The browser normally scrolls to "#math-004" by itself, but it tries before
// our script has added the tests to the page. So we do it once they exist.
function scrollToCase() {
  const testCase = document.getElementById(location.hash.slice(1));
  if (testCase) testCase.scrollIntoView();
}

showCategoryPage();
