import requests

from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float, create_engine
from urllib.parse import quote

from AddMovieForm import AddMovieForm
from MovieUpdateForm import MovieUpdateForm

'''
Red underlines? Install the required packages first: 
Open the Terminal in PyCharm (bottom left). 

On Windows type:
python -m pip install -r requirements.txt

On MacOS type:
pip3 install -r requirements.txt

This will install the packages from requirements.txt for this project.
'''

app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)
movie_list = []
current_movie_id = None
current_movie_title = None
tmdb_url = 'https://api.themoviedb.org/3/'
tmbd_access_token = 'eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiI2YzNiYzU5NGVmMjc3MzI3MWE4NTk5Yzg5YWE3ODlmZSIsIm5iZiI6MTc2MzQ0MzA4NC41NTIsInN1YiI6IjY5MWMwMThjYjRmOWIyYTA4NjE3NjNkZCIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.5GpH2l6kEoGBLedwi6evA6SAYOdhEO4R_umYB1w--fU'

# CREATE DB
class Base(DeclarativeBase):
    pass

app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///my-movies-collection.db"
db = SQLAlchemy(model_class=Base)
db.init_app(app)
engine = create_engine("sqlite:///my-movies-collection.db")
Base.metadata.create_all(engine, checkfirst=True)

# CREATE TABLE
class Movie(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    year: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(String(250))
    rating: Mapped[float] = mapped_column(Float)
    ranking: Mapped[int] = mapped_column(Integer)
    review: Mapped[str] = mapped_column(String)
    img_url: Mapped[str] = mapped_column(String(250), nullable=False)
    def __repr__(self):
        return f"Movie(id={self.id!r}, title={self.title!r}, year={self.year!r}, description={self.description!r})"

# def init_movie():
#     movie = Movie(
#         title="Phone Booth",
#         year=2002,
#         description="Publicist Stuart Shepard finds himself trapped in a phone booth, pinned down by an extortionist's sniper rifle. Unable to leave or receive outside help, Stuart's negotiation with the caller leads to a jaw-dropping climax.",
#         rating=7.3,
#         ranking=10,
#         review="My favourite character was the caller.",
#         img_url="https://image.tmdb.org/t/p/w500/tjrX2oWRCM3Tvarz38zlZM7Uc10.jpg"
#     )
#     print(f'{movie}')
#     return movie

# def init_movie_2():
#     movie = Movie(
#         title="Avatar The Way of Water",
#         year=2022,
#         description="Set more than a decade after the events of the first film, learn the story of the Sully family (Jake, Neytiri, and their kids), the trouble that follows them, the lengths they go to keep each other safe, the battles they fight to stay alive, and the tragedies they endure.",
#         rating=7.3,
#         ranking=9,
#         review="I liked the water.",
#         img_url="https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg"
#     )
#     print(f'{movie}')
#     return movie

with app.app_context():
    db.create_all()

def save_movie(movie):
    with app.app_context():
        db.session.add(movie)
        try:
            db.session.commit()
        except Exception as e:
            print(f"Exception:  {e}")

def get_all_movie():
    with app.app_context():
        result = db.session.execute(db.select(Movie).order_by(Movie.title))
        return result.scalars().all()

# gemini generated
def update_movie_details(movie_id: int, new_rating: float, new_review: str):
    """Retrieves a movie, update its rating and review, commit the changes."""
    # 1. Retrieve the Movie Instance
    # Use db.select() and result.scalar_one_or_none() for efficient retrieval
    statement = db.select(Movie).filter_by(id=movie_id)
    result = db.session.execute(statement)
    movie_to_update = result.scalar_one_or_none()
    if not movie_to_update:
        print(f"Error: Movie with ID {movie_id} not found.")
        return False
    # 2. Modify the Instance's Attributes
    print(f"Updating Movie: {movie_to_update.title}")
    movie_to_update.rating = new_rating
    movie_to_update.review = new_review
    # 3. Commit the Session
    # Flask-SQLAlchemy tracks changes to the object automatically.
    # db.session.commit() executes the SQL UPDATE statement.
    try:
        db.session.commit()
        print("Update successful!")
        print(f"New Rating: {movie_to_update.rating}, New Review: {movie_to_update.review}")
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Database error during commit: {e}")
        return False

def delete_movie_by_id(movie_id: int):
    """Deletes a movie record directly by ID without loading the object first."""
    # 1. Define the Delete Statement
    # The delete() function specifies the table (Movie) and the filter (id=movie_id).
    statement = db.delete(Movie).where(Movie.id == movie_id)
    # 2. Execute the Statement
    # The statement is executed directly against the database.
    try:
        db.session.execute(statement)
        # 3. Commit the Transaction
        db.session.commit()
        print(f"Successfully deleted movie with ID: {movie_id}.")
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Error deleting movie: {e}")
        return False

@app.route("/")
def home():
    # save_movie(init_movie())
    # save_movie(init_movie_2())
    movie_list = get_all_movie()
    for movie in movie_list:
        print(f'{movie}')
    return render_template("index.html", movie_list=movie_list)

@app.route("/update", methods=['GET', 'POST'])
def update():
    global current_movie_id
    global current_movie_title
    form = MovieUpdateForm()
    if request.method == 'POST':
        rating = form.rating.data
        review = form.review.data
        update_movie_details(current_movie_id, rating, review)
        movie_list = get_all_movie()
        return render_template("index.html", movie_list=movie_list)
    elif request.method == 'GET':
        current_movie_id = request.args.get('id')
        current_movie_title = request.args.get('title')
        return render_template("edit.html", form=form, title=current_movie_title)

@app.route("/delete", methods=['GET', 'POST'])
def delete():
    global current_movie_id
    if request.method == 'POST':
        print('post')
    elif request.method == 'GET':
        print('get')
    current_movie_id = request.args.get('id')
    delete_movie_by_id(current_movie_id)
    movie_list = get_all_movie()
    return render_template("index.html", movie_list=movie_list)

def format_date(param):
    return param.split('-')[0]

@app.route("/add", methods=['GET', 'POST'])
def add():
    global movie_list
    form = AddMovieForm()
    if request.method == 'POST':
        print('is POST')
        movie_title = form.title.data
        print(f'required movie:  {movie_title}')
        movie_list = get_all_movie()
        # 1 - do the tmdb call
        params = {
            'query': quote(movie_title),
            'include_adult': 'false',
            'language': 'en-US'
        }
        headers = {
            'accept': 'application/json',
            'Authorization': f'Bearer {tmbd_access_token}'
        }
        try:
            response = requests.get(f'{tmdb_url}/search/movie', headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            print(f'data={data}')
            # 2 - get the data
            first_entry = data['results'][0]
            # 3 - format for db
            movie = Movie(
                title=first_entry['title'],
                description=first_entry['overview'],
                year=format_date(first_entry['release_date']),
                img_url=f'https://image.tmdb.org/t/p/w500/{first_entry['poster_path']}',
                rating=0,
                ranking=first_entry['vote_average'],
                review='Not reviewed'
            )
            print(f'movie:  {movie}')
            # 4 - persist
            save_movie(movie)
            # 5 - add to current list
            movie_list = get_all_movie()
        except requests.exceptions.HTTPError as http_err:
            status_code = http_err.response.status_code
            print(status_code)
            print(http_err)

        return render_template("index.html", movie_list=movie_list)
    elif request.method == 'GET':
        print('is GET')
        return render_template("add.html", form=form)

if __name__ == '__main__':
    app.run(debug=True)
