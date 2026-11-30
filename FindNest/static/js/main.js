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



const loadMoreButton = document.querySelector("#load-more-posts");
const postsContainer = document.querySelector("#posts-container");
const searchInput = document.querySelector("#post-search");
const typeFilter = document.querySelector("#item_type-filter");
const statusFilter = document.querySelector("#status-filter");
const locationFilter = document.querySelector("#location-filter");
const applyFiltersButton = document.querySelector("#apply-filters");
const clearFiltersButton = document.querySelector("#clear-filters");



let currentPostPage = 1;
let isLoading = false;

let activeFilters = {
    search: "",
    type: "",
    status: "",
    location: ""
};



function createElement(tag, className = "", text = "") {

    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== "") {
        element.textContent = text;
    }

    return element;

}




function displayPost(post) {


    const article = createElement("article", "post");



    const titleDiv = createElement("div", "title");

    const title = createElement(
        "h3",
        "",
        `${post.item_type} - ${post.title}`
    );

    titleDiv.append(title);


    // IMAGES

    const imagesDiv = createElement("div", "img");

    if (Array.isArray(post.image_url)) {

        post.image_url.forEach((url) => {

            const image = document.createElement("img");

            image.src = `/static/${url}`;
            image.alt = `Picture of ${post.title}`;

            imagesDiv.append(image);

        });

    }



    const infoDiv = createElement("div", "info");

    const location = createElement(
        "p",
        "",
        `Location : ${post.location_name}`
    );

    const category = createElement(
        "p",
        "",
        `Category : ${post.category_name}`
    );

    infoDiv.append(location, category);

    if (post.item_type === "LOST") {

        const owner = createElement(
            "p",
            "",
            `OWNER : ${post.reporter_name}`
        );

        const lostDate = createElement(
            "p",
            "",
            `Lost Date : ${post.lost_date}`
        );

        infoDiv.append(owner, lostDate);

    } else {

        const reporter = createElement(
            "p",
            "",
            `REPORTED BY : ${post.reporter_name}`
        );

        const foundDate = createElement(
            "p",
            "",
            `Found Date : ${post.found_date}`
        );

        infoDiv.append(reporter, foundDate);

    }


    // STATUS

    const status = createElement(
        "p",
        "",
        `Status : ${post.status}`
    );

    infoDiv.append(status);


    // DESCRIPTION

    const descriptionDiv = createElement("div");

    const description = createElement(
        "p",
        "description",
        post.description ?? ""
    );

    descriptionDiv.append(description);


    // COMBINE ALL ELEMENTS

    article.append(
        titleDiv,
        imagesDiv,
        infoDiv,
        descriptionDiv
    );


    // ADD POST TO CONTAINER

    postsContainer.append(article);

}



function getFilters() {

    return {
        search: searchInput.value.trim(),
        type: typeFilter.value,
        status: statusFilter.value,
        location: locationFilter.value
    };

}




function buildPostsUrl(page, filters) {

    const params = new URLSearchParams({

        page: String(page),
        search: filters.search,
        type: filters.type,
        status: filters.status,
        location: filters.location

    });

    return `/api/posts?${params.toString()}`;

}




async function fetchPosts(page, filters) {

    const url = buildPostsUrl(page, filters);

    const response = await fetch(url);

    if (!response.ok) {

        throw new Error(
            `Could not fetch posts: ${response.status}`
        );

    }

    const posts = await response.json();

    if (!Array.isArray(posts)) {
        throw new Error("Invalid posts response");
    }

    return posts;

}



function setLoading(value) {

    isLoading = value;

    loadMoreButton.disabled = value;
    applyFiltersButton.disabled = value;
    clearFiltersButton.disabled = value;

}



async function loadMorePosts() {

    if (isLoading) {
        return;
    }

    setLoading(true);

    try {

        const nextPage = currentPostPage + 1;

        const posts = await fetchPosts(
            nextPage,
            activeFilters
        );


        // NO MORE POSTS

        if (posts.length === 0) {

            loadMoreButton.style.display = "none";

            return;

        }


        // DISPLAY RETURNED POSTS

        posts.forEach((post) => {

            displayPost(post);

        });


        // UPDATE PAGE ONLY AFTER SUCCESS

        currentPostPage = nextPage;

    } catch (error) {

        console.error("Could not load more posts:", error);

    } finally {

        setLoading(false);

    }

}



async function applyFilters() {

    if (isLoading) {
        return;
    }

    setLoading(true);

    try {

        const filters = getFilters();

        const posts = await fetchPosts(1, filters);


        // REMOVE CURRENTLY DISPLAYED POSTS

        postsContainer.replaceChildren();


        // DISPLAY FILTERED POSTS

        posts.forEach((post) => {

            displayPost(post);

        });


        // NO RESULTS

        if (posts.length === 0) {

            const message = createElement(
                "p",
                "no-posts",
                "No matching posts found."
            );

            postsContainer.append(message);

        }


        // UPDATE PAGINATION AND FILTER STATE

        currentPostPage = 1;
        activeFilters = filters;


        // LOAD MORE BUTTON

        loadMoreButton.style.display =
            posts.length === 0 ? "none" : "block";

    } catch (error) {

        console.error("Could not filter posts:", error);

    } finally {

        setLoading(false);

    }

}


function clearFilters() {

    searchInput.value = "";
    typeFilter.value = "";
    statusFilter.value = "";
    locationFilter.value = "";

    applyFilters();

}


// ======================================================
// EVENT LISTENERS
// ======================================================

if (loadMoreButton) {

    loadMoreButton.addEventListener(
        "click",
        loadMorePosts
    );

}


if (applyFiltersButton) {

    applyFiltersButton.addEventListener(
        "click",
        applyFilters
    );

}


if (clearFiltersButton) {

    clearFiltersButton.addEventListener(
        "click",
        clearFilters
    );

}

if (searchInput) {

    searchInput.addEventListener("keydown", (event) => {

        if (event.key === "Enter") {

            event.preventDefault();

            applyFilters();

        }

    });

}
