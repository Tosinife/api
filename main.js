const studentContainer = document.querySelector("#Students")
const form =document.querySelector("#studentForm")
const editModeButton = document.getElementById("editModeButton")
const submitButton = document.querySelector("button")
const message = document.getElementById("message")

let editingMode = false
let students = []
let editingStudentId = null

function showMessage(text) {
    message.textContent = text

    setTimeout(() => {
        message.textContent =""
    }, 3000)
}

editModeButton.addEventListener("click", () => {
    editingMode = !editingMode

    editModeButton.textContent = editingMode?
        "Done Editing":"Edit Students"
    if (!editingMode) {
        editingStudentId = null
        form.reset()
        submitButton.textContent = "Add Student"
    }

    renderStudents()
})

function displayStudent(student) {
    const studentElement = document.createElement("div")

    studentElement.textContent = `${student.name}: ${student.score}`

    if (editingMode) {
        const editButton = document.createElement("button")

        editButton.textContent = "Edit"
        editButton.dataset.id = student.id
        editButton.classList.add("edit-button")

        studentElement.appendChild(editButton)

        const deleteButton = document.createElement("button")

        deleteButton.textContent = "Delete"
        deleteButton.dataset.id = student.id
        deleteButton.classList.add("delete-button")

        studentElement.appendChild(deleteButton)
    }

    studentContainer.appendChild(studentElement)
}

studentContainer.addEventListener("click", (event) => {
    if (!event.target.dataset.id) return

    const id = Number(event.target.dataset.id)

    if (event.target.classList.contains("edit-button")) {
        editingStudentId = id

        const student = students.find(student => student.id === id)

        console.log(editingStudentId)

        document.getElementById("name").value = student.name
        document.getElementById("score").value = student.score
    
        submitButton.textContent = "Update Student"
    }

    if (event.target.classList.contains("delete-button")) {
        deleteStudent(id)
    }
})

function renderStudents () {
    studentContainer.innerHTML = ""

    students.forEach(student => {
        displayStudent(student)
    })
}

form.addEventListener("submit", async (event) => {
    event.preventDefault()

    const name = document.getElementById("name").value
    const score = Number(document.getElementById("score").value)

    // createStudent(name, score)
    if (editingStudentId === null) {
        createStudent(name, score)
    } else {
        const updatedStudent = await updateStudent(editingStudentId, {name, score})

        if (!updatedStudent) {
            return
        }

        const index = students.findIndex(student => student.id === editingStudentId)

        students[index] = updatedStudent
        renderStudents()
        message.textContent = "Student updated successfully."

        editingStudentId = null
        form.reset()
        submitButton.textContent = "Add Student"
    }
})

async function getStudents() {
    try {
        const response = await fetch("http://127.0.0.1:8000/students")

        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`)
        }

        const data = await response.json()
        students = data

        renderStudents()

    } catch(error) {
        console.error(error)
        showMessage("Unable to load students. Please try again.")
    }
}

getStudents()

async function createStudent(name, score) {
    try{
        const response = await fetch("http://127.0.0.1:8000/students/", {
        method: "POST",

        headers: {"Content-Type": "application/json"},

        body: JSON.stringify({
            name,
            score
        })
        })
        if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
        }

        const data = await response.json()

        students.push(data)
        renderStudents()
        form.reset()
        showMessage("Student added successfully.")

    } catch(error) {
        console.error(error)
        showMessage("Unable to add Student. Pls try again")
    }
}

async function updateStudent(id, changes) {
    try{
        const response = await fetch(`http://127.0.0.1:8000/students/${id}`, {
        method: "PATCH",

        headers: {"Content-Type": "application/json"},

        body: JSON.stringify(changes)
        })
        if (!response.ok) {
            throw new Error(`HTTP error: ${response.status}`)
        }
        
        const data = await response.json()
        return data
    }catch(error) {
        console.error(error)
        showMessage("Unable to update student. Please try again.")
    } 
}

async function deleteStudent(id) {
    try{
        const response = await fetch(`http://127.0.0.1:8000/students/${id}`, {
        method: "DELETE",
        })

        if (!response.ok) {
        throw new Error(`HTTP error ${response.status}`)
    }

    const data = await response.json()

    const index = students.findIndex(student => student.id === id)
    students.splice(index, 1)

    renderStudents()
    showMessage("Student deleted successfully.")

    }catch(error) {
        console.error(error)
        showMessage("Unable to delete student. Please try again.")
    }
}

// deleteStudent(8)


// async function getStudent(id) {
//     try {
//         const response = await fetch(`http://127.0.0.1:8000/students/${id}`)

//         if (!response.ok) {
//             throw new Error(`HTTP error: ${response.status}`)
//         }

//         const data = await response.json()

//         console.log(data) 
//     } catch(error) {
//         console.error(error)
//     }
// }

// // getStudent()