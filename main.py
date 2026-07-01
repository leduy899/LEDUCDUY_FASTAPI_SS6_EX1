from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(title="Course Management API")

# 3. Dữ liệu mẫu (In-memory database)
courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

# --- HÀM HỖ TRỢ ---
def get_course_by_id(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    return None

def is_code_exists(code: str, exclude_id: int = None):
    for course in courses:
        if course["code"].lower() == code.lower() and course["id"] != exclude_id:
            return True
    return False

# --- PYDANTIC MODELS (6. Điều kiện xử lý) ---
class CourseBase(BaseModel):
    code: str = Field(..., description="Mã khóa học không được trùng")
    name: str = Field(..., min_length=1, description="Tên khóa học không được rỗng")
    duration: int = Field(..., gt=0, description="Thời lượng phải lớn hơn 0")
    fee: int = Field(..., ge=0, description="Học phí phải lớn hơn hoặc bằng 0")

class CourseResponse(CourseBase):
    id: int

# --- API ENDPOINTS (4 & 5. Yêu cầu bài toán & Tìm kiếm) ---

@app.post("/courses", response_model=CourseResponse, status_code=201)
def create_course(course: CourseBase):
    """Thêm khóa học mới"""
    if is_code_exists(course.code):
        raise HTTPException(status_code=400, detail="Code already exists.")
    
    # Tạo ID mới tự tăng
    new_id = max([c["id"] for c in courses], default=0) + 1
    new_course = course.dict()
    new_course["id"] = new_id
    courses.append(new_course)
    
    return new_course

@app.get("/courses", response_model=List[CourseResponse])
def get_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo name hoặc code"),
    min_fee: Optional[int] = Query(None, description="Học phí tối thiểu", ge=0),
    max_fee: Optional[int] = Query(None, description="Học phí tối đa", ge=0)
):
    """Lấy danh sách khóa học (hỗ trợ tìm kiếm & lọc)"""
    result = courses

    # Lọc theo keyword (tìm trong name hoặc code, không phân biệt hoa thường)
    if keyword:
        kw = keyword.lower()
        result = [
            c for c in result 
            if kw in c["name"].lower() or kw in c["code"].lower()
        ]
    
    # Lọc theo min_fee
    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]
        
    # Lọc theo max_fee
    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return result

@app.get("/courses/{course_id}", response_model=CourseResponse)
def get_course_detail(course_id: int = Path(..., description="ID của khóa học")):
    """Lấy chi tiết khóa học"""
    course = get_course_by_id(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found.")
    return course

@app.put("/courses/{course_id}", response_model=CourseResponse)
def update_course(
    course_data: CourseBase, 
    course_id: int = Path(..., description="ID của khóa học cần cập nhật")
):
    """Cập nhật khóa học"""
    course = get_course_by_id(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found.")
    
    if is_code_exists(course_data.code, exclude_id=course_id):
        raise HTTPException(status_code=400, detail="Code already exists for another course.")
    
    # Cập nhật dữ liệu
    course.update(course_data.dict())
    return course

@app.delete("/courses/{course_id}")
def delete_course(course_id: int = Path(..., description="ID của khóa học cần xóa")):
    """Xóa khóa học"""
    course = get_course_by_id(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found.")
    
    courses.remove(course)
    return {"message": "Course deleted successfully."}
