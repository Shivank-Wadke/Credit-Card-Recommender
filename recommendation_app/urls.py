from django.urls import path
from .views import home_view, get_recommendation, about_view, cards_view, expense_view, generate_chart, user_logout

urlpatterns = [
    path('', home_view, name='home'),
    path('about/', about_view, name='about'),
    path('cards/', cards_view, name='cards'),
    path('expense/', expense_view, name='expense'),
    path('expense/chart/', generate_chart, name='generate_chart'),
    path('get-recommendation/', get_recommendation, name='get_recommendation'),  # Ensure this exists!
    path('logout/', user_logout, name='logout')
]
