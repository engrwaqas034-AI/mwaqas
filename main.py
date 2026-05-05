from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List
# Create the FastAPI app
app = FastAPI(
title="Student Management API",
description="A fully-typed REST API to manage students",
version="1.0.0"
)

class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, description="Full Name")
age: int = Field(..., ge=5, le=100, description="Age must be between 5 and 100")
course: str = Field(..., description="The Course the student enrolled in")
email: str = Field(..., description="Student email address")
grade: Optional[float] = Field(None, ge=0.0, le=100.0, description="Grade out of 100")
# Pydantic model for updating a student (all fields optional)
class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
age: Optional[int] = Field(None, ge=5, le=100)
course: Optional[str] = None
email: Optional[str] = None
grade: Optional[float] = Field(None, ge=0.0, le=100.0)
# Full student model (includes the ID)
class Student(BaseModel):   
    id: int
name: str
age: int
course: str
email: str
grade: Optional[float] = None

students_db: dict = {}
student_id_counter: int = 1 # Auto-incrementing ID

@app.get("/students", response_model=List[Student], tags=["/students"])
def get_all_students():
    """
    Returns an empty list if no students exist.
    """
    return list(students_db.values())

@app.get("/students/{student_id}", response_model=Student, tags=["Students"])
def get_student(student_id: int):
    """
    Raises a 404 error if the student is not found.
    """
    if student_id not in students_db:
        raise HTTPException(
    status_code=404,
    detail=f"Student with ID {student_id} not found"
     )
    return students_db[student_id]

@app.post("/students", response_model=Student, status_code=201, tags=["Students"])
def crate_student(student: StudentCreate):
    """
    Return the Created student with their assigned ID.
    """
    global student_id_counter

    # Build the student object with the new ID
new_student = Student(
    id=student_id_counter,
    **Student.dict() # Unpack all fields from the request body
)
# Save to our &quot;database&quot;
students_db[student_id_counter] = new_student
student_id_counter +=1
return new_student

@app.put("students/{student_id}", response_model=Student, tags=["Students"])
def update_student(student_id: int, student_update: StudentUpdate):
    """
    Update an EXISTING student&#39;s information.
Only fields that are provided will be updated.
    """
if student_id not in students_db:
    raise HTTPException(status_code=404, detail=f"Student {student_id} not found")
# Get the existing student0
existing_student = students_db[student_id]
# Only update fields that were actually sent (not None)
update_data = student_update.dict(exclude_unset=True)
# Merge the updates with existing data
updated_student = existing_student.copy(update=update_data)
students_db[student_id] = updated_student
    return updated_student

@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int):
    """
    DELETE a student record permanently.
    Returns a confirmation message.
    """
if student_id not in students_db:
    raise HTTPException(status_code=404, detail=f"Student {student_id} not found")
deleted_student = students_db.pop(student_id)
return {
    "message": f"Student '{deleted_student.name}' deleted successfully",
"success": True
}


@app.get("/", tags=["General"])
def root():
    return {
    "message": "Student Management API is running",
    "docs": "Visit /docs for Swagger UI",
    "total_students": len(students_db)
    }
@app.get("/health", tags=["General"])
def health_check():
    return {
"status": "healthy",
    "total_students": len(students_db)
    }