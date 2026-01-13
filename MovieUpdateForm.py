from flask_wtf import FlaskForm
from wtforms import FloatField, validators
from wtforms.fields.simple import StringField, SubmitField
from wtforms.validators import DataRequired, Length, URL

class MovieUpdateForm(FlaskForm):
    rating = FloatField('Your Rating (1 to 10)', [validators.DataRequired(), validators.NumberRange(min=0.01)])
    review = StringField(label='Your Review:', validators=[DataRequired(), Length(min=1, max=300)])
    submit = SubmitField('Done')