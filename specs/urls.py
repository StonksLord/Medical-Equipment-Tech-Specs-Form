from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('', RedirectView.as_view(url='/list/', permanent=False), name='home_redirect'),
    path('create/', views.spec_form_page1, name='spec_form_page1'),
    path('edit/<int:spec_id>/', views.spec_form_page1_edit, name='spec_form_page1_edit'),
    path('list/', views.spec_list, name='spec_list'),
    path('view/<int:pk>/', views.view_spec, name='view_spec'),
    path('delete/<int:pk>/', views.delete_spec, name='delete_spec'),
    path('export/<int:pk>/', views.export_spec_to_excel, name='export_spec_to_excel'),
    path('spec/<int:pk>/history/', views.spec_history, name='spec_history'),
    path('spec/<int:pk>/history/<int:history_id>/', views.view_version, name='view_version'),
    path('spec/<int:pk>/restore/<int:history_id>/', views.restore_version, name='restore_version'),
]