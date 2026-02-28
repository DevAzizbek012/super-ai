from django.urls import path
from . import views

app_name = 'math_ai'

urlpatterns = [
    path('', views.index, name='index'),
    path('solve/', views.solve, name='solve'),
    path('history/', views.get_history, name='history'),
    path('history/delete/<int:item_id>/', views.delete_history_item, name='delete_history'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('subscribe/', views.subscribe, name='subscribe'),
]
