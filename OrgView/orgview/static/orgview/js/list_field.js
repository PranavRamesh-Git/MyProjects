const listFields = document.querySelectorAll(".list-field");

listFields.forEach(function (field) {

    const container = field.querySelector(".list-container");

    const addButton = field.querySelector(".add-line");

    const fieldName = field.dataset.fieldName;


    // ADD NEW LINE

    addButton.addEventListener("click", function () {

        const row = document.createElement("div");

        row.classList.add("list-row");


        const input = document.createElement("input");

        input.type = "text";

        input.name = fieldName;

        input.placeholder = "Enter details";

        input.setAttribute("aria-label", fieldName);


        const removeButton = document.createElement("button");

        removeButton.type = "button";

        removeButton.classList.add("remove-line");

        removeButton.textContent = "−";

        removeButton.setAttribute("aria-label", "Remove line");


        row.appendChild(input);

        row.appendChild(removeButton);

        container.appendChild(row);

        input.focus();

    });


    // REMOVE EXISTING LINE

    container.addEventListener("click", function (event) {

        if (event.target.classList.contains("remove-line")) {

            const row = event.target.closest(".list-row");

            row.remove();

        }

    });

});