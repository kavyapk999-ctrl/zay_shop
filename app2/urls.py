from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-product/', views.add_product, name='add_product'),
    path('edit-product/<int:pid>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:pid>/', views.delete_product, name='delete_product'),
    path('admin_login/',views.login,name='admin_login'),
    path('admin_logout/',views.admin_logout,name='admin_logout'),
]
