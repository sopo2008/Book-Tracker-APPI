import json
import os
from flask import Flask, jsonify, request

app = Flask(__name__)
DATA_FILE = "books.json"


# Load books
def load_books():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# Save books
def save_books(books):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=4)


# Get all books
@app.route("/books", methods=["GET"])
def get_books():
    return jsonify(load_books())


# Get book by ID
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    for book in load_books():
        if book["id"] == book_id:
            return jsonify(book)
    return jsonify({"error": "წიგნი ვერ მოიძებნა"}), 404


# Add book
@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json()
    books = load_books()
    new_id = max([b["id"] for b in books], default=0) + 1
    new_book = {
        "id": new_id,
        "title": data.get("title"),
        "author": data.get("author"),
        "genre": data.get("genre"),
        "status": data.get("status", "წასაკითხი"),
        "rating": data.get("rating")
    }
    books.append(new_book)
    save_books(books)
    return jsonify(new_book), 201


# Update book
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.get_json()
    books = load_books()
    for book in books:
        if book["id"] == book_id:
            book["title"] = data.get("title", book["title"])
            book["author"] = data.get("author", book["author"])
            book["genre"] = data.get("genre", book["genre"])
            book["status"] = data.get("status", book["status"])
            book["rating"] = data.get("rating", book["rating"])
            save_books(books)
            return jsonify(book)
    return jsonify({"error": "წიგნი ვერ მოიძებნა"}), 404


# Delete book
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    books = load_books()
    updated_books = [b for b in books if b["id"] != book_id]
    if len(books) == len(updated_books):
        return jsonify({"error": "წიგნი ვერ მოიძებნა"}), 404
    save_books(updated_books)
    return jsonify({"message": "წიგნი წაიშალა"})


# Filter books by genre
@app.route("/books/genre/<string:genre_name>", methods=["GET"])
def get_books_by_genre(genre_name):
    filtered = [b for b in load_books() if b["genre"].lower() == genre_name.lower()]
    return jsonify(filtered)


# Filter books by status
@app.route("/books/status/<string:status_name>", methods=["GET"])
def get_books_by_status(status_name):
    filtered = [b for b in load_books() if b["status"] == status_name]
    return jsonify(filtered)


# Update rating
@app.route("/books/<int:book_id>/rating", methods=["PATCH"])
def update_rating(book_id):
    data = request.get_json()
    new_rating = data.get("rating")
    if new_rating is None or not (0 <= new_rating <= 10):
        return jsonify({"error": "შეფასება უნდა იყოს 0-დან 10-მდე"}), 400

    books = load_books()
    for book in books:
        if book["id"] == book_id:
            book["rating"] = new_rating
            save_books(books)
            return jsonify(book)
    return jsonify({"error": "წიგნი ვერ მოიძებნა"}), 404


if __name__ == "__main__":
    app.run(debug=True)