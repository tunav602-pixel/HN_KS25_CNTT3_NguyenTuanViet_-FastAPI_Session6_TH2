from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class CreateStudent(BaseModel):
    code: str = Field(..., min_length=1, description="Mã sinh viên không được rỗng")
    name: str = Field(..., min_length=1, description="Tên sinh viên không được rỗng")
    email: str = Field(..., min_length=1, description="Email không được rỗng")
    age: int = Field(..., gt=0, description="Tuổi phải lớn hơn 0")

class UpdateStudent(BaseModel):
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


@app.post("/students", status_code=201)
def post_student(student: CreateStudent):
    # Kiểm tra trùng code (không phân biệt hoa thường)
    if any(s["code"].lower() == student.code.lower() for s in students):
        raise HTTPException(status_code=400, detail="Mã học viên (code) đã tồn tại")
    
    new_id = students[-1]["id"] + 1 if students else 1
    
    new_student = {
        "id": new_id,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }
    students.append(new_student)
    return {"message": "Thêm học viên thành công", "data": new_student}

@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None, description="Tìm theo name, code hoặc email"),
    min_age: Optional[int] = Query(None, gt=0),
    max_age: Optional[int] = Query(None, gt=0)
):
    filtered_students = students.copy()
    
    if keyword:
        keyword = keyword.lower()
        filtered_students = [
            s for s in filtered_students 
            if keyword in s["name"].lower() or keyword in s["code"].lower() or keyword in s["email"].lower()
        ]
        
    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]
        
    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]
        
    return {"data": filtered_students}

@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"data": student}

@app.put("/students/{student_id}")
def put_student(student_id: int, up_student: UpdateStudent):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    student["name"] = up_student.name
    student["email"] = up_student.email
    student["age"] = up_student.age
    return {"message": f"Cập nhật học viên {student_id} thành công", "data": student}

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    students.remove(student)
    return {"message": f"Đã xóa thành công học viên {student_id}"}