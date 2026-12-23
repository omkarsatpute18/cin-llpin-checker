
"use strict";

const input = document.getElementById("identifiers");
const counter = document.getElementById("input-count");
const exampleButton = document.getElementById("load-examples");
const staleResults = document.getElementById("stale-results");

if (input && counter) {

    const initialValue = input.value;

    const maxLines = Number(input.dataset.maxLines);
    const maxChars = Number(input.dataset.maxChars);

    function updateInputState() {

        const text = input.value;

        const identifierCount = text
            .split(/\r\n|\n|\r/)
            .filter(line => line.trim().length > 0)
            .length;

        const characterCount = Array.from(text).length;

        counter.textContent =
            `${identifierCount} / ${maxLines} identifiers`;

        const exceedsLimit =
            identifierCount > maxLines ||
            characterCount > maxChars;

        counter.classList.toggle(
            "over-limit",
            exceedsLimit
        );

        if (exceedsLimit) {
            counter.textContent += " — input limit exceeded";
        }

        if (staleResults) {
            staleResults.hidden = text === initialValue;
        }
    }

    input.addEventListener("input", updateInputState);

    if (exampleButton) {

        exampleButton.hidden = false;

        exampleButton.addEventListener("click", () => {

            input.value = [
                "L17110MH1973PLC019786",
                "AAA-1234",
                "AAA1234",
                "U12345XX2020ZZZ123456",
                "aaa-1234"
            ].join("\n");

            updateInputState();
            input.focus();
        });
    }

    updateInputState();
}
