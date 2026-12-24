const locationChart = document.querySelector("#locationChart");
const locationLabels = document.querySelector("#emp-location-labels");
const locationTotals = document.querySelector("#emp-location-totals");

const teamChart = document.querySelector("#teamChart");
const teamLabels = document.querySelector("#emp-team-labels");
const teamTotals = document.querySelector('#emp-team-totals');

const deptChart = document.querySelector("#departmentChart");
const deptLabels = document.querySelector("#emp-dept-labels");
const deptTotals = document.querySelector('#emp-dept-totals');

const groupedChart = document.querySelector("#departmentgroupedChart");
const groupedTotals = document.querySelector('#emp-openings-total');


const skillsChart = document.querySelector("#skillsChart");
const skillsLabels = document.querySelector("#emp-skill-labels");
const skillsTotals = document.querySelector('#emp-skill-totals');


const openingLocationChart = document.querySelector("#openingLocationChart");
const openingLocationLabels = document.querySelector("#opening-location-labels");
const openingLocationTotals = document.querySelector('#opening-location-totals');

const empJoiningChart = document.querySelector("#empJoiningChart");
const empJoiningLabels = document.querySelector("#emp-joining-labels");
const empJoiningTotals = document.querySelector('#emp-joining-totals');

const deptStatusChart = document.querySelector("#deptStatusChart");
const deptStatusLabels = document.querySelector("#dept-status-labels");
const deptStatusActiveTotals = document.querySelector('#dept-active-totals');
const deptStatusNonActiveTotals = document.querySelector('#dept-nonactive-totals');

const lackSkillsChart = document.querySelector("#skillsChartMin");
const lackSkillsLabels = document.querySelector("#lack-skill-labels");
const lackSkillsTotals = document.querySelector('#lack-skill-totals');

if (locationChart && locationLabels && locationTotals) {

    const empLocLabels = JSON.parse(locationLabels.textContent);
    const empLocTotal = JSON.parse(locationTotals.textContent);

    new Chart(locationChart, {
        type: "bar",
        data: {
            labels: empLocLabels,
            datasets: [
                {
                    label: "Employees",
                    data: empLocTotal,
                    backgroundColor: "#234e7d"
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

if(deptChart && deptLabels && deptTotals){
    const empDeptLabels = JSON.parse(deptLabels.textContent);
    const empDeptTotal = JSON.parse(deptTotals.textContent);

    new Chart(deptChart,{
        type: "bar",
        data: {
            labels: empDeptLabels,
            datasets:[
                {
                    label: "Employees",
                    data:empDeptTotal,
                    backgroundColor: "#234e7d"
                }
            ]
        },
        options:{
            responsive: true,
            maintainAspectRatio: false,
            scales:{
                y:{
                    beginAtZero: true
                }
            }
        }

    });
}
if(teamChart && teamLabels && teamTotals){
    const empTeamLabels = JSON.parse(teamLabels.textContent);
    const empTeamTotal = JSON.parse(teamTotals.textContent);

    new Chart(teamChart,{
        type: "bar",
        data: {
            labels: empTeamLabels,
            datasets:[
                {
                    label: "Employees",
                    data:empTeamTotal,
                    backgroundColor:  "#234e7d"
                    
                }
            ]
        },
        options:{
            responsive: true,
            maintainAspectRatio: false,
            scales:{
                y:{
                    beginAtZero: true
                }
            }            
        }

    });
}

if(groupedChart && deptLabels && deptTotals && groupedTotals){
    const empDeptLabels = JSON.parse(deptLabels.textContent);
    const empDeptTotal = JSON.parse(deptTotals.textContent);
    const empGroupedTotals = JSON.parse(groupedTotals.textContent);

    new Chart(groupedChart,{
        type: "bar",
        data: {
            labels: empDeptLabels,
            datasets:[
                {
                    label: "Employees",
                    data:empDeptTotal,
                    backgroundColor:  "#234e7d"
                    
                },
                {
                    label: "JobOpenings",
                    data:empGroupedTotals,
                    backgroundColor:  "#c0dbf8"                    
                }
            ]
        },
        options:{
            responsive: true,
            maintainAspectRatio: false,
            scales:{
                x:{
                    stacked:false
                },
                y:{
                    stacked:false,
                    beginAtZero: true
                }
            }            
        }

    }); 

}
if(skillsChart && skillsLabels && skillsTotals){
    const empSkillsLabels = JSON.parse(skillsLabels.textContent);
    const empSkillsTotal = JSON.parse(skillsTotals.textContent);
    new Chart(skillsChart,{
        type: "bar",
        data:{
            labels: empSkillsLabels,
            datasets:[
                {
                    label:"Employees",
                    data:empSkillsTotal,
                    backgroundColor: "#75aeec"

                }
            ]
        },
        options:{
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false,

            scales:{
                x:{
                    beginAtZero: true
                }
            }
        }

    });
}

if(openingLocationChart && openingLocationLabels && openingLocationTotals){
    const openingLocLabels = JSON.parse(openingLocationLabels.textContent);
    const openingLocTotal = JSON.parse(openingLocationTotals.textContent);

    new Chart(openingLocationChart,{
        type:"pie",
        data:{
            labels: openingLocLabels,
            datasets:[
                {
                    label:"openings",
                    data: openingLocTotal,
                    backgroundColor:[
                        "#790505",
                        "#e67d13",
                        "#f0e10d",
                        "#025745",
                        "#eb22c6",
                        "#29436f"
                    ]
                }
            ]
        },
        options:{
            responsive:true,
            maintainAspectRatio:false
        }

    });
}

if(empJoiningChart && empJoiningLabels && empJoiningTotals){
    const yearLabels = JSON.parse(empJoiningLabels.textContent);
    const yearTotals = JSON.parse(empJoiningTotals.textContent);

    new Chart(empJoiningChart,{
        type: "line",
        data:{
            labels: yearLabels,
            datasets:[
                {
                    label:"Employees",
                    data: yearTotals,
                    backgroundColor: "#000000"
                }
            ]
        },
        options:{
            responsive:true,
            maintainAspectRatio:false
        }

    });
}
if(deptStatusChart && deptStatusLabels && deptStatusActiveTotals && deptStatusNonActiveTotals){
    const deptLabels = JSON.parse(deptStatusLabels.textContent);
    const deptActive = JSON.parse(deptStatusActiveTotals.textContent);
    const deptNonActive = JSON.parse(deptStatusNonActiveTotals.textContent);

    new Chart(deptStatusChart,{
        type: "bar",
        data:{
            labels: deptLabels,
            datasets:[
                {
                    label:"ACTIVE-EMPLOYEES",
                    data: deptActive,
                    backgroundColor: "#0c2e77"
                },
                {
                    label:"NONACTIVE-EMPLOYEES",
                    data: deptNonActive,
                    backgroundColor: "#03612f"
                },                
            ]
        },
        options:{
            responsive:true,
            maintainAspectRatio:false,
            scales:{
                x:{
                    stacked:true
                },
                y:{
                    stacked:true,
                    beginAtZero:true
                    
                }
            }
        }

    });

}
