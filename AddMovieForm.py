from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired, Length


class AddMovieForm(FlaskForm):
    title = StringField(label='Movie Title', validators=[DataRequired(), Length(min=1, max=300)])
    submit = SubmitField('Add Movie')