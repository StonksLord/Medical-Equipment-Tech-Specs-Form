from django.urls import path
from . import views

urlpatterns = [
    path('', views.spec_form_page1, name='spec_form_page1'),
    path('edit/<int:spec_id>/', views.spec_form_page1_edit, name='spec_form_page1_edit'),
    path('page2/<int:spec_id>/', views.spec_form_page2, name='spec_form_page2'),
    path('list/', views.spec_list, name='spec_list'),
    path('view/<int:pk>/', views.view_spec, name='view_spec'),
    path('delete/<int:pk>/', views.delete_spec, name='delete_spec'),
]