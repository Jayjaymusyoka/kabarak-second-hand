from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='marketplace/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('sell/', views.sell_item, name='sell_item'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('my-listings/', views.my_listings, name='my_listings'),
    path('mark-sold/<int:pk>/', views.mark_as_sold, name='mark_as_sold'),
    path('delete-product/<int:pk>/', views.delete_product, name='delete_product'),
    path('chat/<int:product_id>/<int:user_id>/', views.chat_room, name='chat_room'),
    path('inbox/', views.inbox, name='inbox'),
]