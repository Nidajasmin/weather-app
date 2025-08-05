# forms.py
from django import forms

class CityForm(forms.Form):
    city = forms.CharField(label='City Name', max_length=100)
    unit = forms.ChoiceField(choices=[('metric', 'Celsius'), ('imperial', 'Fahrenheit')])
