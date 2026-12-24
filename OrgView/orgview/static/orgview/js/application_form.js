const educationContainer = document.querySelector("#education-container");
const educationTemplate = document.querySelector("#education-template");
const educationTotal = document.querySelector("#id_education-TOTAL_FORMS");
const addEducation = document.querySelector("#add-education");

function addFormsetForm(prefix) {

    const container = document.querySelector(`#${prefix}-container`);
    const template = document.querySelector(`#${prefix}-template`);
    const total = document.querySelector(`#id_${prefix}-TOTAL_FORMS`);

    const index = Number(total.value);
    const html = template.innerHTML.replaceAll("__prefix__", index);

    container.insertAdjacentHTML("beforeend", html);
    total.value = index + 1;
}

document.querySelector("#add-education").addEventListener("click", () => {
    addFormsetForm("education");
});

document.querySelector("#add-work").addEventListener("click", () => {
    addFormsetForm("work");
});

document.addEventListener("click", (event) => {

    if (event.target.classList.contains("remove-form")) {

        const card = event.target.closest(".education-card, .work-card");

        const deleteField = card.querySelector('input[name$="-DELETE"]');

        deleteField.checked = true;

        card.style.display = "none";
    }
});