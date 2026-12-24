/* NAV BUTTONS */
const navBtns = document.querySelectorAll('.nav-opt');

/* SECTIONS. */
const pageSections = document.querySelectorAll('.page-section');

/* MODALS */
const modalOverlay = document.querySelector("#modal-overlay");

const modalContainer = document.querySelector("#modalContainer");

const modalCloseModal = document.querySelector("#closeModal");
const modal = document.querySelector(".modal");

const skillsDropdownBtn = document.querySelector("#skills-btn");
const skillsContainer = document.querySelector('#skills-container');


/*. EVENT DELEGATION */
document.addEventListener("click", function(event) {

    if (event.target.classList.contains("view-profile")) {

        const empID = Number(event.target.dataset.id);

        load_emp(empID);

    }

    else if (event.target.classList.contains("view-desc")) {

        const jobID = Number(event.target.dataset.id);

        jobOpeningDetails(jobID);

    }

    else if (event.target.classList.contains("edit-profile")) {

        const empID = Number(event.target.dataset.id);

        window.location.href = `/employees/${empID}/edit/`;

    }

    else if (event.target.classList.contains("delete-profile")) {

        const empID = Number(event.target.dataset.id);

        window.location.href = `/employees/${empID}/delete/`;

    }
    else if (event.target.classList.contains("edit-jobOpening")) {

        const jobID = Number(event.target.dataset.id);

        window.location.href = `/openPositions/${jobID}/edit/`;

    }

    else if (event.target.classList.contains("delete-opening")) {

        const jobID = Number(event.target.dataset.id);

        window.location.href = `/openPositions/${jobID}/delete/`;

    }
    else if (event.target.classList.contains("add-emp")) {

        window.location.href = `/employees/add/`;

    }

    else if (event.target.classList.contains("add-jobpost")) {
        window.location.href = `/openPositions/add/`;

    } 
    else if (event.target.classList.contains("job-application-link")){
        const id = Number(event.target.dataset.id);
        const status = event.target.dataset.status;
        if(status === "open"){
            window.location.href = `/jobs/${id}/apply/`;
        }


    }   
});

if (skillsDropdownBtn && skillsContainer) {

    skillsDropdownBtn.addEventListener("click", function() {

        skillsContainer.classList.toggle("active");

    });

}

async function load_emp(empID) {

    try {

        const response = await fetch(`/api/emp/${empID}/`);

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || `HTTP ERROR ${response.status}`
            );
        }

        renderEmployeesModal(data);

    } catch (error) {

        console.log(error);

    }
}

async function jobOpeningDetails(jobID) {
    try{
        const response = await fetch(`/api/jobOpening/${jobID}/`);
        const data = await response.json();
        if (!response.ok) {
            throw new Error(
                data.detail || `HTTP ERROR ${response.status}`
            );
        }

        renderJobOpeningModal(data);

    } catch (error) {

        console.log(error);

    }
    
}
function openModal() {

    modalOverlay.classList.add("open");

    modal.scrollTop = 0;

}
function renderEmployeesModal(data) {

    const manager = data.manager?.name ?? "SELF";

    const today = new Date();

    const empDate = new Date(data.joining_date);

    const diff = today - empDate;

    const years = Number(
        (diff / (1000 * 60 * 60 * 24 * 365.25)).toFixed(1)
    );

    const status = data.is_active ? "ACTIVE" : "NOT ACTIVE";

    const statusClass = data.is_active
        ? "status-active"
        : "status-inactive";   

    const skills = data.skills.map(function(skill) {
        return `<span> ${skill.name} </span>`;
    }).join(",");

    const skillsContainer = `
        <div class="skills">
            ${skills || "<span>No skills assigned</span>"}
        </div>
    `;

    modalContainer.innerHTML = `

        <div class="employee-card">

            <p>NAME: ${data.name}</p>

            <p>EMPLOYEE CODE: ${data.employee_code}</p>

            <p>JOB TITLE: ${data.designation.name}</p>

            <p>DEPARTMENT: ${data.department.name}</p>

            <p>TEAM: ${data.team?.name ?? "No Team"}</p>

            <p>LOCATION: ${data.location.city},
                         ${data.location.country}</p>

            <p>EMAIL: ${data.email}</p>

            <p>MANAGER: ${manager}</p>

            <p>EMPLOYEE STATUS: <span class="${statusClass}">${status}</span></p>

            <p>JOINING DATE: ${empDate.toLocaleDateString("en-IN")}</p>

            <p>YEARS AT NORTHWIND: ${years} years</p>
            <p>TECHNICAL SKILLS : </p>

            ${skillsContainer}

            <button class="edit-profile"
                    type="button"
                    data-id="${data.id}">
                EDIT
            </button>

            <button class="delete-profile"
                    type="button"
                    data-id="${data.id}">
                DELETE
            </button>

        </div>
    `;

    openModal();
}

function renderJobOpeningModal(data){
    $postedDate = data.posted_date ? new Date(data.posted_date).toLocaleDateString("en-IN") : "NA"
    $closingDate = data.closing_date ? new Date(data.closing_date).toLocaleDateString("en-IN") : "NA"

    const skills = data.skills.map(function(skill){
        return `<span>${skill.name}</span>`;
    }).join(",");

    const skillsContainer = `
        <div class="skills">
            ${skills || "<span>NO SPECIFIC SKILLS MENTIONED</span>"}
        </div>
    `;
    const skillsPreferred = data.preferred_skills.map(function(skill){
        return `<span>${skill.name}</span>`;
    }).join(",");

    const skillsPreferredContainer = `
        <div class="skills">
            ${skillsPreferred || "<span>NO SPECIFIC SKILLS MENTIONED</span>"}
        </div>
    `
    let statusClass= "";
    let applicationbtn;

    if(data.status === "open"){
        statusClass  = "status-active";
        applicationbtn = `
            <div>
                <button class="job-application-link" data-id=${data.id} data-status =${data.status}>APPLY TO JOB</button>
            </div>
        ` ;
    }
    else if(data.status === "closed" || data.status === "on_hold"){
        statusClass  = "status-inactive";
        applicationbtn= ``;
    }

     
    modalContainer.innerHTML = `

        <div class="employee-card">
            <p>STATUS: <span class="${statusClass}">${data.status}</span></p>
            <p>JOB ID: ${data.id}</p>
            <p>NO OF POSITIONS: ${data.positions}</p>

            <p>TITLE: ${data.title}</p>

            <p>JOB ROLE: ${data.job_role?.name ?? "NA"}</p>

            <p>DEPARTMENT: ${data.department.name}</p>

            <p>TEAM: ${data.team?.name ?? "No Team"}</p>

            <p>EMPLOYMENT TYPE: ${data.employment_type ?? "NIL" } </p>

            <p>WORK MODE: ${data.work_mode ?? "NIL" } </p>

            <p>LOCATION: ${data.location.city},${data.location.country}</p>

            <p>SUMMARY: ${data.summary}</p> 

            <p>DESCRIPTION: ${data.description}</p>

            <p>RESPONSIBILITIES: ${data.responsibilities ?? "NIL" } </p>

            <p>BASIC QUALIFICATIONS: ${data.basic_qualifications}</p>           

            <p>PREFERRED QUALIFICATIONS: ${data.preferred_qualifications }</p>

            <p>YEARS OF EXPERIENCE REQUIRED: ${data.min_experience_years ?? "NIL"} -  ${data.max_experience_years ?? "NIL"}</p>
            <p>TECHNICAL SKILLS : </p>

            ${skillsContainer}

            <p>TECHNICAL SKILLS PREFERRED : </p>

            ${skillsPreferredContainer}

            ${applicationbtn}

            <button class="edit-jobOpening"
                    type="button"
                    data-id="${data.id}">
                EDIT
            </button>

            <button class="delete-opening"
                    type="button"
                    data-id="${data.id}">
                DELETE
            </button>

        </div>
    `;
    openModal();    

}

if (modalCloseModal && modalOverlay){
    modalCloseModal.addEventListener('click',function(){
        modalOverlay.classList.remove("open");
    })
}


