from app import create_app, db
from models import User, Review
from datetime import datetime

def add_sample_reviews():
    app = create_app()
    with app.app_context():
        # First, check if we already have reviews
        if Review.query.count() > 0:
            print("Reviews already exist in the database. Skipping sample data creation.")
            return

        # Create test users if they don't exist
        test_users = [
            {"username": "john_doe", "email": "john@example.com", "password": "test1234"},
            {"username": "jane_smith", "email": "jane@example.com", "password": "test1234"},
            {"username": "sam_wilson", "email": "sam@example.com", "password": "test1234"}
        ]

        users = []
        for user_data in test_users:
            user = User.query.filter_by(email=user_data["email"]).first()
            if not user:
                user = User(username=user_data["username"], email=user_data["email"])
                user.set_password(user_data["password"])
                db.session.add(user)
                db.session.flush()
            users.append(user)

        # Sample reviews
        reviews = [
            {
                "content": "Excellent platform for pharmacy students! The OSCE preparation materials are comprehensive and well-structured.",
                "rating": 5,
                "user_id": users[0].id,
                "is_featured": True
            },
            {
                "content": "The practice tests really helped me prepare for my exams. Highly recommended!",
                "rating": 5,
                "user_id": users[1].id,
                "is_featured": True
            },
            {
                "content": "Great resource for continuous learning. Would love to see more case studies.",
                "rating": 4,
                "user_id": users[2].id,
                "is_featured": True
            },
            {
                "content": "User-friendly interface and helpful community. Looking forward to more features!",
                "rating": 4,
                "user_id": users[0].id,
                "is_featured": False
            }
        ]

        for review_data in reviews:
            review = Review(**review_data)
            db.session.add(review)

        db.session.commit()
        print("Successfully added sample reviews!")

if __name__ == "__main__":
    add_sample_reviews()
