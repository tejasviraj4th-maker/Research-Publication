from django.urls import path
from . import views
app_name='publications'
urlpatterns=[
  path('', views.home, name='home'),
  path('mine/', views.my_publications, name='my_publications'),
  path('all/', views.all_publications, name='all_publications'),
  path('add/', views.add_publication, name='add_publication'),
  path('<int:pk>/', views.view_publication, name='view_publication'),
  path('<int:pk>/edit/', views.edit_publication, name='edit_publication'),
  path('<int:pk>/delete/', views.delete_publication, name='delete_publication'),
  path('reports/export/', views.export_report, name='export_report'),
  path('attachments/<int:pk>/delete/', views.delete_attachment, name='delete_attachment'),
]
