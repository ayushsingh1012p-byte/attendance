from django.urls import path, include
from .views import home_view, signup_view, login_view, create_classroom_view, classroom_detail_view, add_student_view, get_csv_view

urlpatterns = [
    path('home/', home_view, name='home'),
    path('signup/', signup_view, name='signup'),
    path('login/', login_view, name='login'),
    path('create_classroom/', create_classroom_view, name='create_classroom'),
    path('classroom/<int:pk>/', classroom_detail_view, name='classroom_detail'),
    path('classroom/<int:pk>/add_student/', add_student_view, name='add_student'),
    path('classroom/<int:pk>/get_csv/', get_csv_view, name='get_csv'),

]
