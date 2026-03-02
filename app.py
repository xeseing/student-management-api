from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

# Initialize Flask app
app = Flask(__name__)

# Configure SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# ----------------------
# Database Model
# ----------------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    course = db.Column(db.String(100), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "course": self.course
        }

# Create database tables
with app.app_context():
    db.create_all()

# ----------------------
# Routes
# ----------------------

@app.route('/')
def home():
    return "Student Management API is running!"

# Add student
@app.route('/students', methods=['POST'])
def add_student():
    data = request.get_json()

    if not data or not all(k in data for k in ("name", "age", "course")):
        return jsonify({"error": "Invalid input"}), 400

    new_student = Student(
        name=data['name'],
        age=data['age'],
        course=data['course']
    )

    db.session.add(new_student)
    db.session.commit()

    return jsonify(new_student.to_dict()), 201


# Get all students
@app.route('/students', methods=['GET'])
def get_students():
    students = Student.query.all()
    return jsonify([student.to_dict() for student in students])


# Get student by ID
@app.route('/students/<int:id>', methods=['GET'])
def get_student(id):
    student = Student.query.get_or_404(id)
    return jsonify(student.to_dict())


# Update student
@app.route('/students/<int:id>', methods=['PUT'])
def update_student(id):
    student = Student.query.get_or_404(id)
    data = request.get_json()

    if not data:
        return jsonify({"error": "No input data provided"}), 400

    if "name" in data:
        student.name = data["name"]
    if "age" in data:
        student.age = data["age"]
    if "course" in data:
        student.course = data["course"]

    db.session.commit()

    return jsonify(student.to_dict())


# Delete student
@app.route('/students/<int:id>', methods=['DELETE'])
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()

    return jsonify({"message": "Student deleted successfully"})


if __name__ == '__main__':
    app.run(debug=True)