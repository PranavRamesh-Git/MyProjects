

/*button and dropdown container */
const mealCategoryButton = document.querySelector('#meal-category-btn');
const mealCategoryDropdown = document.querySelector('#meal-category-dropdown');

const mealTimeButton = document.querySelector('#meal-time-btn');
const mealTimeDropdown = document.querySelector('#meal-time-dropdown');

const cuisineButton = document.querySelector('#cuisine-btn');
const cuisineDropdown = document.querySelector('#cuisine-dropdown');

/*SEARCH FILTERS */
const clearBtn = document.querySelector("#clear");

const clearDiscover = document.querySelector('#clear-discover');

const viewRecipeBtns = document.querySelectorAll('.view-recipe');

const modal = document.querySelector('#modal-overlay');
const closeModal = document.querySelector('#close-modal');
const modalContainer = document.querySelector('#modal-container');
const pageBtns = document.querySelectorAll(".page-btn");

const discoverPageBtns = document.querySelectorAll(".page-btn-discover");

/* form */
const categoryFormBtn = document.querySelector("#meal-category-formbtn");
const categoryFormDropdown = document.querySelector("#meal-category-dropdown-form");

const mealTimeFormBtn = document.querySelector("#meal-time-formbtn");
const mealTimeFormDropdown = document.querySelector("#meal-time-dropdown-form");

const addCategoryBtn = document.querySelector("#add-category");
const newCategory = document.querySelector("#new-category");

const addMealTimeBtn = document.querySelector("#add-meal-time");
const newMealTime = document.querySelector("#new-meal-time");

/* form add ingredients */
const ingredientsContainer = document.querySelector("#ingredients-container");
const addIngredientBtn = document.querySelector("#add-ingredient");

/* form  add instructions */
const instructionsContainer = document.querySelector("#instructions-container");
const addInstructionBtn = document.querySelector("#add-instruction");

/* bulk delete */
const selectAllRecipes = document.querySelector("#select-all-recipes");
const recipeCheckboxes = document.querySelectorAll(".recipe-checkbox");
const bulkDeleteBtn = document.querySelector("#bulk-delete-btn");
const selectedCount = document.querySelector("#selected-count");

let selectedRecipes = new Set(
    JSON.parse(sessionStorage.getItem("selectedRecipes") || "[]")
);
/* cookbook status of add recipe to cookbook */
const cookbookRecipes = new Set(JSON.parse(localStorage.getItem("cookbookRecipes") || "[]"));
const aiADDcookbook = document.querySelectorAll(".add-ai-recipe");

/* CSRF TOKEN */
const csrfToken = document.querySelector('meta[name="csrf_token"]').content;

/* ASK AI */

const aiRecipeForms = document.querySelectorAll(".ai-recipe-form");
const aiLoading = document.querySelector("#ai-loading");
const askAiBtn = document.querySelector("#ask-ai-btn");
const clearAIbtn = document.querySelector("#clear-ai-btn");


aiRecipeForms.forEach(function(form){

    form.addEventListener("submit", function(){

        const loading = form.querySelector(".ai-loading");
        const button = form.querySelector(".ask-ai-btn");

        loading.classList.add("active");

        button.disabled = true;
        button.textContent = "PLEASE WAIT...";

    });

});
if(clearAIbtn){
    clearAIbtn.addEventListener('click',function(){
        window.location.href = "/ask_KitcheLabAI";
    });
}
function getSelectedRecipes(){

    return Array.from(selectedRecipes);

}

function saveSelectedRecipes(){

    sessionStorage.setItem(
        "selectedRecipes",
        JSON.stringify(Array.from(selectedRecipes))
    );

}


function updateSelectedCount(){

    if(!selectedCount || !bulkDeleteBtn || !selectAllRecipes){
        return;
    }

    recipeCheckboxes.forEach(checkbox => {

        checkbox.checked = selectedRecipes.has(checkbox.value);

    });

    selectedCount.textContent =
        `${selectedRecipes.size} selected across all pages`;

    bulkDeleteBtn.disabled = selectedRecipes.size === 0;

    const selectedOnPage = Array.from(recipeCheckboxes)
        .filter(checkbox => checkbox.checked).length;

    selectAllRecipes.checked =
        recipeCheckboxes.length > 0 &&
        selectedOnPage === recipeCheckboxes.length;

    selectAllRecipes.indeterminate =
        selectedOnPage > 0 &&
        selectedOnPage < recipeCheckboxes.length;

}

if(selectAllRecipes){

    selectAllRecipes.addEventListener("change", function(){

        const checked = selectAllRecipes.checked;

        recipeCheckboxes.forEach(checkbox => {

            if(checked){

                selectedRecipes.add(checkbox.value);

            }
            else{

                selectedRecipes.delete(checkbox.value);

            }

        });

        saveSelectedRecipes();

        updateSelectedCount();

    });

}
if(selectAllRecipes){

    recipeCheckboxes.forEach(checkbox => {

        checkbox.addEventListener("change", function(){

            if(checkbox.checked){

                selectedRecipes.add(checkbox.value);

            }
            else{

                selectedRecipes.delete(checkbox.value);

            }

            saveSelectedRecipes();

            updateSelectedCount();

        });

    });

    updateSelectedCount();

}
if(bulkDeleteBtn){

    bulkDeleteBtn.addEventListener("click", async function(){

        const ids = Array.from(selectedRecipes);

        if(ids.length === 0){
            return;
        }

        if(!confirm(`Delete ${ids.length} selected recipes across all pages?`)){
            return;
        }

        bulkDeleteBtn.disabled = true;

        try{

            const response = await fetch("/api/bulkDeleteRecipes", {

                method: "DELETE",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },

                body: JSON.stringify({
                    ids: ids
                })

            });

            const data = await response.json();

            if(!response.ok){
                throw new Error(data.error);
            }

            selectedRecipes.clear();

            sessionStorage.removeItem("selectedRecipes");

            window.location.reload();

        }
        catch(error){

            alert(error.message);

        }
        finally{

            updateSelectedCount();

        }

    });

}

const clearSelection = document.querySelector("#clear-selection");

if(clearSelection){

    clearSelection.addEventListener("click", function(){

        selectedRecipes.clear();

        sessionStorage.removeItem("selectedRecipes");

        updateSelectedCount();

    });

}
function addIngredient(afterRow = null){

    const row = document.createElement("div");
    row.classList.add("ingredient-row");

    row.innerHTML = `
        <input name="ingredient-name" type="text"
               placeholder="Ingredient name" required>

        <input name="ingredient-specification" type="text"
               placeholder="Specification">

        <input name="ingredient-quantity" type="number"
               min="0" step="any" placeholder="Quantity">

        <input name="ingredient-unit" type="text"
               placeholder="Unit">

        <button class="add-ingredient-below" type="button">
            + ADD BELOW
        </button>               
        <button class="remove-field" type="button">
            REMOVE
        </button>
    `;
    if(afterRow){
        afterRow.after(row);
    }
    else{
        ingredientsContainer.appendChild(row);
    }
}

if(addIngredientBtn){
    addIngredientBtn.addEventListener("click", function(){
        addIngredient();
    });

    if(ingredientsContainer.children.length === 0){
        addIngredient();
    }
}


function addInstruction(afterRow = null){

    const row = document.createElement("div");
    row.classList.add("instruction-row");

    row.innerHTML = `
        <textarea name="instructions"
                  placeholder="Enter cooking instruction"
                  required></textarea>
        <button class="add-instruction-below" type="button">
            + ADD BELOW
        </button>
        <button class="remove-field" type="button">
            REMOVE
        </button>
    `;
    if(afterRow){
        afterRow.after(row);
    }
    else{
        instructionsContainer.appendChild(row);
    }
}

if(addInstructionBtn){
    addInstructionBtn.addEventListener("click", function(){
        addInstruction();
    });

    if(instructionsContainer.children.length === 0){
        addInstruction();
    }
}

/* event listener to Remove ingredients and instructions */
document.addEventListener("click", async function(event){
    if(event.target.classList.contains("remove-field")){
        const btn = event.target.closest(".remove-field");

        if(btn){

            const row = btn.closest(".ingredient-row, .instruction-row");

            if(row){
                row.remove();
            }
        }
    }
    if(event.target.classList.contains("add-ingredient-below")){

        const row = event.target.closest(".ingredient-row");
        addIngredient(row);
    }

    if(event.target.classList.contains("add-instruction-below")){

        const row = event.target.closest(".instruction-row");
        addInstruction(row);
    }       
    if(event.target.classList.contains("delete-recipe")){
        const id = event.target.dataset.id;
        const recipe_name = event.target.dataset.name;
        try{
            const response = await fetch('/api/deleteRecipe',{
                method: "DELETE",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken

                },
                body: JSON.stringify({
                    "id": id
                })

            });
            const data = await response.json();
            if(!response.ok){
                throw new Error(data.error || `HTTP ERROR: ${response.status}`);
            }
            cookbookRecipes.delete(recipe_name.trim().toLowerCase());

            localStorage.setItem("cookbookRecipes",JSON.stringify(Array.from(cookbookRecipes)));
            window.location.reload();
            console.log(`DELETED THE RECIPE : ${recipe_name}!!` )
        }
        catch(error){
            console.log("ERROR: ",error)
        }
    }
    if(event.target.classList.contains("add-recipe")){
        const id = Number(event.target.dataset.id);
        try{
            const response = await fetch('api/addRecipe',{
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken

                },
                body: JSON.stringify({
                    "id": id,
                    "source": "dummyjson"
                })

            });
            const data = await response.json();
            if(!response.ok){
                throw new Error(data.error || `HTTP ERROR: ${response.status}`);
            }

            window.location.reload();            
            console.log(`ADDED THE RECIPE -> ${data.success}!!` )
        }
        catch(error){
            console.log("ERROR: ",error)
        }
    }
    if(event.target.classList.contains("edit-recipe")){
        const id = event.target.dataset.id;
        window.location.href = `/editRecipe/${id}`;
    } 
    if(event.target.classList.contains("view-ai-recipe")){
        const id = event.target.dataset.id;
        const name = event.target.dataset.name;
        const source = event.target.dataset.source;
        const ingredients = JSON.parse(event.target.dataset.ingredients);
        const instructions = JSON.parse(event.target.dataset.instructions);
        const externalRecipes = [];
        const recipe = JSON.parse(event.target.dataset.recipe);
        renderModal(id, name, ingredients, instructions, source,externalRecipes,recipe);

        modal.classList.add("open");        
    }
    if(event.target.classList.contains("add-ai-recipe")){

        const btn = event.target;

        btn.disabled = true;
        btn.textContent = "ADDING...";

        try{

            const recipe = JSON.parse(btn.dataset.recipe);

            const response = await fetch("/api/addRecipe", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },

                body: JSON.stringify({
                    source: "KitchenLabAI",
                    recipe: recipe
                })

            });

            const data = await response.json();

            if(!response.ok){
                throw new Error(data.error || "Unable to add recipe");
            }

            const name = recipe.name.trim().toLowerCase();

            cookbookRecipes.add(name);

            localStorage.setItem("cookbookRecipes",JSON.stringify(Array.from(cookbookRecipes)));

            updateCookbookBtn();


        }
        catch(error){

            console.error(error);

            btn.disabled = false;
            btn.textContent = "ADD TO COOKBOOK";

            alert(error.message);

        }
    }  
    
});


if(categoryFormBtn){
    categoryFormBtn.addEventListener("click", function(){
        categoryFormDropdown.classList.toggle("open");
    });
}

if(mealTimeFormBtn){
    mealTimeFormBtn.addEventListener("click", function(){
        mealTimeFormDropdown.classList.toggle("open");
    });
}

if(addCategoryBtn){
    addCategoryBtn.addEventListener("click", function(){
        addTag(newCategory, categoryFormDropdown, "category");
    });
}

if(addMealTimeBtn){
    addMealTimeBtn.addEventListener("click", function(){
        addTag(newMealTime, mealTimeFormDropdown, "meal_time");
    });
}

if(cuisineButton){
    cuisineButton.addEventListener('click',function(){
        cuisineDropdown.classList.toggle("open");
    });
}
if(mealCategoryButton){
    mealCategoryButton.addEventListener('click',function(){
        mealCategoryDropdown.classList.toggle("open");
    });
}
if(mealTimeButton){
    mealTimeButton.addEventListener('click',function(){
        mealTimeDropdown.classList.toggle("open");
    });
}

document.addEventListener('keydown', function(event){

    if(event.key === 'Escape'){

        document.querySelectorAll(".dropdown").forEach(function(menu){
            menu.classList.remove("open");
        });

        if(modal){
            modal.classList.remove("open");
        }
    }

});
function escapeHTML(value){
    let text = String(value ?? "");
    text = text.replaceAll('&','&amp;');
    text = text.replaceAll('<','&lt;');
    text = text.replaceAll('>','&gt;');
    text = text.replaceAll('"','&quot;');
    text = text.replaceAll("'",'&#39;');

    return text;
}

function renderModal(id, name, ingredients, instructions, source,externalRecipes,recipe){

    let ingredientContainer = ``;
    let instructionsContainer = ``;
    let actionContainer = ``;

    if(Array.isArray(ingredients) && ingredients.length > 0){
        ingredients.forEach(function(i){

            if(typeof i === "string"){
                ingredientContainer += `<li>${escapeHTML(i)}</li>`;
            }
            else{
                ingredientContainer += `
                    <li>
                        <span>${escapeHTML(i.name)} ${escapeHTML(i.specification?? "")}</span>
                        <strong>${escapeHTML(i.quantity)} ${escapeHTML(i.unit)}</strong>
                    </li>
                `;
            }
        });
    }
    else{
        ingredientContainer = `<li>No ingredients available.</li>`;
    }

    if(Array.isArray(instructions) && instructions.length > 0){
        instructions.forEach(function(i){
            instructionsContainer += `<li>${escapeHTML(i)}</li>`;
        });
    }
    else{
        instructionsContainer = `<li>No instructions available.</li>`;
    }

    if(source === "cookbook"){
        actionContainer = `
            <button class="edit-recipe" data-id="${escapeHTML(id)}" data-name="${escapeHTML(name)}" type="button">
                EDIT RECIPE
            </button>

            <button class="delete-recipe" data-id="${escapeHTML(id)}" data-name="${escapeHTML(name)}" type="button">
                DELETE RECIPE
            </button>
        `;
    }
    else if(source === "dummyjson"){
        if(externalRecipes.includes(Number(id))){
            actionContainer = `
                <button class="add-recipe" data-id="${escapeHTML(id)}" type="button" disabled>
                    ON COOKBOOK
                </button>
            `;            
        }
        else{
            actionContainer = `
                <button class="add-recipe" data-id="${escapeHTML(id)}" type="button">
                    + ADD TO COOKBOOK
                </button>
            `;
        }

    }
    else if(source === "KitchenLabAI"){

        const recipeName = recipe.name.trim().toLowerCase();

        const isAdded = cookbookRecipes.has(recipeName);

        actionContainer = `
            <button type="button" class="add-ai-recipe" data-recipe='${escapeHTML(JSON.stringify(recipe))}' data-source="KitchenLabAI" ${isAdded ? "disabled" : ""}>
                ${isAdded ? "ON COOKBOOK" : "ADD TO COOKBOOK"}
            </button>
        `;

    }

    modalContainer.innerHTML = `
        <h2 class="modal-title">${escapeHTML(name)}</h2>

        <div class="recipe-content">

            <div class="ingredients">
                <h4>INGREDIENTS</h4>
                <ul>
                    ${ingredientContainer}
                </ul>
            </div>

            <div class="instructions">
                <h4>INSTRUCTIONS</h4>
                <ol>
                    ${instructionsContainer}
                </ol>
            </div>

        </div>

        <div class="modal-actions">
            ${actionContainer}
        </div>
    `;
}

function addTag(input, container, fieldName){

    const value = input.value.trim().toLowerCase();

    if(!value){
        return;
    }

    // Check if the tag already exists
    const checkboxes = container.querySelectorAll("input");

    for(const checkbox of checkboxes){

        if(checkbox.value.toLowerCase() === value){

            checkbox.checked = true;
            container.classList.add("open");
            input.value = "";
            return;

        }
    }

    // Create new HTML elements
    const label = document.createElement("label");
    const checkbox = document.createElement("input");

    // Set checkbox properties
    checkbox.type = "checkbox";
    checkbox.name = fieldName;
    checkbox.value = value;
    checkbox.checked = true;

    // Add checkbox and text inside label
    label.appendChild(checkbox);
    label.appendChild(document.createTextNode(" " + value));

    // Add label to dropdown
    container.appendChild(label);

    // Open dropdown and clear text input
    container.classList.add("open");
    input.value = "";
}

function updateCookbookBtn(){

    const cookbookBtns = document.querySelectorAll(".add-ai-recipe");

    cookbookBtns.forEach(function(btn){

        const recipe = JSON.parse(btn.dataset.recipe);

        const name = recipe.name.trim().toLowerCase();

        if(cookbookRecipes.has(name)){
            btn.textContent = "ON COOKBOOK";
            btn.disabled = true;
        }
        else{
            btn.textContent = "ADD TO COOKBOOK";
            btn.disabled = false;
        }

    });

}

if(viewRecipeBtns){
    viewRecipeBtns.forEach(function(btn){

        btn.addEventListener('click', function(){

            const id = btn.dataset.id;
            const name = btn.dataset.name;
            const source = btn.dataset.source;
            const ingredients = JSON.parse(btn.dataset.ingredients);
            const instructions = JSON.parse(btn.dataset.instructions);
            const externalRecipes = JSON.parse(btn.dataset.external_recipes || "[]");
            const recipe = JSON.parse(btn.dataset.recipe || "[]");

            renderModal(id, name, ingredients, instructions, source,externalRecipes,recipe);

            modal.classList.add("open");

        });

    });  
}

if(closeModal){
    closeModal.addEventListener('click',function(){
        modal.classList.remove("open");
    });
}
if(clearBtn){
    clearBtn.addEventListener('click',function(){
        window.location.href = "/";
    });
}


if(clearDiscover){
    clearDiscover.addEventListener('click',function(event){
        window.location.href = "/DiscoverRecipes"
    })
}
/* FLASH MESSAGES */

const flashMessages = document.querySelectorAll(".flash-message");

flashMessages.forEach((message) => {

    let duration = 4000;

    if (message.classList.contains("success")) {
        duration = 3000;

    } else if (message.classList.contains("error")) {
        duration = 6000;
    }


    setTimeout(() => {

        message.classList.add("hide");

        setTimeout(() => {
            message.remove();
        }, 500);

    }, duration);

});


const closeButtons = document.querySelectorAll(".flash-close");

closeButtons.forEach((button) => {

    button.addEventListener("click", () => {

        const message = button.parentElement;

        message.classList.add("hide");

        setTimeout(() => {
            message.remove();
        }, 500);

    });

});

pageBtns.forEach(function(btn){

    btn.addEventListener('click', function(){

        const page = btn.dataset.page;

        const params = new URLSearchParams(window.location.search);

        params.set("page", page);

        window.location.href = window.location.pathname + "?" + params.toString();

    });

});

discoverPageBtns.forEach(function(btn){
    btn.addEventListener('click',function(){
        const page = btn.dataset.page
        const params = new URLSearchParams(window.location.search);
        params.set("page",page);
        window.location.href = window.location.pathname + "?" + params.toString();

    });
});

if(aiADDcookbook.length > 0){
    updateCookbookBtn();
}
