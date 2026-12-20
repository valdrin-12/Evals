// Makes an AI answer easier to read.
//
// AIs often write maths in LaTeX, a code for typesetting: \frac{3}{4} means 3/4.
// They also write Markdown, where **word** means bold. We show plain text, so
// without this step visitors would see all those signs.
//
// This only changes how an answer looks on the page. The grading happened
// earlier, in Python, and used the original text.

// LaTeX commands and what we show instead. A command that isn't listed stays as it is.
const LATEX_SYMBOLS = new Map([
  ["times", "×"],
  ["cdot", "·"],
  ["div", "÷"],
  ["approx", "≈"],
  ["neq", "≠"],
  ["leq", "≤"],
  ["geq", "≥"],
  ["pm", "±"],
  ["pi", "π"],
  ["Rightarrow", "⇒"],
  ["rightarrow", "→"],
  ["quad", ""], // only a wide space
]);

const SMALL_DIGITS = "⁰¹²³⁴⁵⁶⁷⁸⁹";

function makeReadable(text) {
  return readableMath(removeMathMarkers(removeMarkdown(text)));
}

function removeMarkdown(text) {
  return text
    .replace(/\*\*(.+?)\*\*/g, "$1") // **bold** -> bold
    .replace(/^( *)\* /gm, "$1• "); // "* item" -> "• item"
}

// LaTeX puts maths between dollar signs: $x = 8$ or $$x = 8$$. A real dollar is
// written \$ there. We hide the real ones behind a rare character while we remove
// the others. A single $ as in "costs $66" has no partner, so it stays.
function removeMathMarkers(text) {
  const realDollar = "\uE000";
  return text
    .replaceAll("\\$", realDollar)
    .replaceAll("$$", "")
    .replace(/\$(\S|\S[^$\n]*\S)\$(?!\d)/g, "$1")
    .replaceAll(realDollar, "$");
}

// The order matters: \frac can only be read once there are no other { } inside it.
function readableMath(text) {
  return text
    .replaceAll("\\%", "%")
    .replaceAll(" \\text{ ", "\\text{ ") // LaTeX ignores the first of these two spaces, so we drop it
    .replace(/\\(?:text|mathrm|mathbf)\{([^{}]*)\}/g, "$1") // \text{Area} -> Area
    .replace(/\\([A-Za-z]+)/g, (command, name) => LATEX_SYMBOLS.get(name) ?? command)
    .replace(/\^\{?(\d+)\}?/g, (power, digits) => [...digits].map((digit) => SMALL_DIGITS[digit]).join("")) // 3^2 -> 3²
    .replace(/(\d)\\frac/g, "$1 \\frac") // 1\frac{7}{12} must become 1 7/12, not 17/12
    .replace(/(\\frac\{[^{}]*\}\{[^{}]*\})(?=[A-Za-z(])/g, "$1 ") // \frac{1}{2}x must become 1/2 x, not 1/2x
    .replace(/(÷ *)?\\frac\{([^{}]*)\}\{([^{}]*)\}/g, readableFraction)
    .replace(/\\boxed\{([^{}]*)\}/g, "$1"); // a box around the final answer
}

// \frac{19}{12} -> 19/12. After ÷ the fraction needs brackets: 180 ÷ 9/4 would
// mean (180 ÷ 9) / 4, which is a different number than 180 ÷ (9/4).
function readableFraction(match, divide, top, bottom) {
  const fraction = addBrackets(top) + "/" + addBrackets(bottom);
  return divide ? divide + "(" + fraction + ")" : fraction;
}

// A number or a single word is clear without brackets. Anything longer, like 9 + 10, needs them.
function addBrackets(part) {
  return /^(\$?[\d.,]+|\p{L}+)$/u.test(part) ? part : "(" + part + ")";
}
